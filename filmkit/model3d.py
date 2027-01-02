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
import math, os, pathlib, shutil, stat, tempfile
from .safeio import _dest_mode

def _bpy():
    try:
        import bpy, sand3d
        return bpy, sand3d
    except ImportError as e:
        raise RuntimeError("filmkit.model3d needs sand3d + bpy: `pip install sand3d` in a Python 3.11 venv "
                           f"(bpy wheels track one Python version). Import error: {e}") from None

def _scene(bpy, s3d, build, w, h, light, outline):
    s3d.empty_scene(); root = build()
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
    sh.light, sh.color_type = light, "MATERIAL"                     # FLAT = exact palette colours, cel look
    sh.show_object_outline, sh.object_outline_color = outline, (.12, .1, .09)
    sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    cd = bpy.data.cameras.new("fk_cam"); cam = bpy.data.objects.new("fk_cam", cd)
    sc.collection.objects.link(cam); sc.camera = cam
    return sc, root, cam, cd

def _publish(pairs):
    staged, published, backups = [], [], []
    try:
        for src, dst in pairs:
            dst = pathlib.Path(dst); dst.parent.mkdir(parents=True, exist_ok=True)
            try:
                if stat.S_ISDIR(os.lstat(dst).st_mode):
                    raise IsADirectoryError(f"model3d: output path is a directory: {dst}")
            except FileNotFoundError:
                pass
            fd, stage = tempfile.mkstemp(dir=dst.parent, prefix=".fk-", suffix=".part"); os.close(fd)
            staged.append((stage, dst)); shutil.copyfile(src, stage); os.chmod(stage, _dest_mode(dst))
        outs = []
        for stage, dst in staged:
            bak = None
            if os.path.lexists(dst):
                fd, bak = tempfile.mkstemp(dir=dst.parent, prefix=".fk-", suffix=".part"); os.close(fd)
                os.unlink(bak)
                backups.append(bak)
                try: os.link(dst, bak, follow_symlinks=False)
                except OSError:
                    shutil.copyfile(dst, bak); os.chmod(bak, _dest_mode(dst))
            os.replace(stage, dst); outs.append(dst); published.append((dst, bak))
        for bak in backups:
            try: pathlib.Path(bak).unlink(missing_ok=True)
            except OSError: pass
        return outs
    except BaseException:
        kept = set()
        for dst, bak in reversed(published):
            if bak is not None:
                try: os.replace(bak, dst)
                except OSError: kept.add(bak)
            else:
                try: dst.unlink()
                except OSError: pass
        for bak in backups:
            if bak not in kept: pathlib.Path(bak).unlink(missing_ok=True)
        for stage, _ in staged: pathlib.Path(stage).unlink(missing_ok=True)
        raise

def _shoot(bpy, sc, out):
    out = pathlib.Path(out)
    with tempfile.TemporaryDirectory(prefix="fk-render-") as td:
        tmp = pathlib.Path(td) / "frame.png"; sc.render.filepath = str(tmp)
        res = bpy.ops.render.render(write_still=True)
        if "FINISHED" not in (res or ()) or not tmp.is_file():
            raise RuntimeError(f"model3d: Blender render failed for {out} (result: {res or 'none'})")
        return _publish([(tmp, out)])[0]

def render(build, out, cam, light="FLAT", outline=True, mm=1000.0):
    """One view through a filmkit.paint Camera (metres, +Z up): the sprite lines up with the painted plate."""
    bpy, s3d = _bpy(); sc, root, ob, cd = _scene(bpy, s3d, build, cam.w, cam.h, light, outline)
    from mathutils import Matrix                                     # ships with bpy
    r, u, f = (tuple(float(v) for v in cam.R[i]) for i in range(3))
    rot = Matrix(((r[0], u[0], -f[0]), (r[1], u[1], -f[1]), (r[2], u[2], -f[2])))   # Blender cameras look down -Z
    ob.matrix_world = Matrix.Translation([float(v) * mm for v in cam.eye]) @ rot.to_4x4()
    cd.sensor_fit, cd.angle = "HORIZONTAL", 2 * math.atan(cam.w / 2 / cam.fl)
    cd.clip_start, cd.clip_end = .05 * mm, 1e4 * mm                 # bounded range: mm units break depth at 1e7
    return _shoot(bpy, sc, out)

def turntable(build, out_dir, n=16, size=512, elev=.35, dist=1.6, light="FLAT", outline=True):
    """n views around the prop's bounding box centre; returns the PNG paths."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError(f"turntable: n must be a positive integer, got {n!r}")
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError(f"turntable: size must be a positive integer, got {size!r}")
    bpy, s3d = _bpy(); sc, root, ob, cd = _scene(bpy, s3d, build, size, size, light, outline)
    from mathutils import Vector
    pts = [o.matrix_world @ Vector(c) for o in [root, *root.children_recursive] if o.type == "MESH" for c in o.bound_box]
    if not pts: raise RuntimeError("turntable: the built prop has no MESH objects to frame")
    lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
    c, d = (lo + hi) / 2, dist * (hi - lo).length; cd.clip_start, cd.clip_end = d * .2, d * 3
    tgt = bpy.data.objects.new("fk_tgt", None); sc.collection.objects.link(tgt); tgt.location = c
    con = ob.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    out_dir = pathlib.Path(out_dir); names = [f"view_{i:02d}.png" for i in range(n)]
    with tempfile.TemporaryDirectory(prefix="fk-turntable-") as td:
        tmp_dir = pathlib.Path(td)
        for i, name in enumerate(names):
            a = 2 * math.pi * i / n; ob.location = (c.x + d * math.cos(a), c.y + d * math.sin(a), c.z + d * elev)
            _shoot(bpy, sc, tmp_dir / name)
        return _publish([(tmp_dir / name, out_dir / name) for name in names])
