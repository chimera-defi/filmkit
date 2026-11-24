"""Optional: render a 3D prop (sand3d over Blender's bpy) as a flat-shaded RGBA sprite.

Not a core dependency. Needs `pip install sand3d` (pulls bpy, ~1 GB) in a Python bpy supports (3.11 for bpy 4.5).
Use it for rigid props whose perspective or turning must be right (a carriage on rails, a lantern that rotates);
paint the result with filmkit.paint (gouache, finish) so it sits in the plate.

    from filmkit import model3d
    model3d.render(build, "car.png", cam=paint_camera)       # match a filmkit.paint.cam.Camera (metres)
    model3d.turntable(build, "lantern/", n=16, size=512)      # n views around the prop

`build()` makes the objects with sand3d verbs (millimetres) and returns the root object.
Same build, same pixels (PNG bytes may differ by metadata).
"""
import math, pathlib

def _bpy():
    try:
        import bpy, sand3d
        return bpy, sand3d
    except ImportError as e:
        raise RuntimeError("filmkit.model3d needs sand3d + bpy: `pip install sand3d` in a Python 3.11 venv "
                           f"(bpy wheels track one Python version). Import error: {e}") from None

def _scene(build, w, h, light, outline):
    bpy, s3d = _bpy()
    s3d.empty_scene(); root = build()
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
    sh.light, sh.color_type = light, "MATERIAL"                     # FLAT = exact palette colours, cel look
    sh.show_object_outline, sh.object_outline_color = outline, (.12, .1, .09)
    sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    cd = bpy.data.cameras.new("fk_cam"); cam = bpy.data.objects.new("fk_cam", cd)
    sc.collection.objects.link(cam); sc.camera = cam
    return bpy, sc, root, cam, cd

def _shoot(bpy, sc, out):
    out = pathlib.Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(out); bpy.ops.render.render(write_still=True); return out

def render(build, out, cam, light="FLAT", outline=True, mm=1000.0):
    """One view through a filmkit.paint Camera (metres, +Z up): the sprite lines up with the painted plate."""
    _bpy(); bpy, sc, root, ob, cd = _scene(build, cam.w, cam.h, light, outline)
    from mathutils import Matrix                                     # ships with bpy
    r, u, f = (tuple(float(v) for v in cam.R[i]) for i in range(3))
    rot = Matrix(((r[0], u[0], -f[0]), (r[1], u[1], -f[1]), (r[2], u[2], -f[2])))   # Blender cameras look down -Z
    ob.matrix_world = Matrix.Translation([float(v) * mm for v in cam.eye]) @ rot.to_4x4()
    cd.sensor_fit, cd.angle = "HORIZONTAL", 2 * math.atan(cam.w / 2 / cam.fl)
    cd.clip_start, cd.clip_end = .05 * mm, 1e4 * mm                 # bounded range: mm units break depth at 1e7
    return _shoot(bpy, sc, out)

def turntable(build, out_dir, n=16, size=512, elev=.35, dist=1.6, light="FLAT", outline=True):
    """n views around the prop's bounding box centre; returns the PNG paths."""
    bpy, sc, root, ob, cd = _scene(build, size, size, light, outline)
    from mathutils import Vector
    pts = [o.matrix_world @ Vector(c) for o in [root, *root.children_recursive] if o.type == "MESH" for c in o.bound_box]
    if not pts: raise RuntimeError("turntable: the built prop has no MESH objects to frame")
    lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
    c, d = (lo + hi) / 2, dist * (hi - lo).length; cd.clip_start, cd.clip_end = d * .2, d * 3
    tgt = bpy.data.objects.new("fk_tgt", None); sc.collection.objects.link(tgt); tgt.location = c
    con = ob.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    outs = []
    for i in range(n):
        a = 2 * math.pi * i / n; ob.location = (c.x + d * math.cos(a), c.y + d * math.sin(a), c.z + d * elev)
        outs.append(_shoot(bpy, sc, pathlib.Path(out_dir) / f"view_{i:02d}.png"))
    return outs
