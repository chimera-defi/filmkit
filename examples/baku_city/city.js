const OUT_DIR = typeof params !== "undefined" && params.out_dir ? params.out_dir : "frames";

await ba.session.reset({width: 854, height: 480, fps: 24});

const scene = C.scene;
const FRAME_START = 1;
const FRAME_END = 150;
const FPS = 24;

scene.frame_start = FRAME_START;
scene.frame_end = FRAME_END;
scene.render.fps = FPS;
scene.render.fps_base = 1;
scene.render.resolution_x = 854;
scene.render.resolution_y = 480;
scene.render.resolution_percentage = 100;
scene.render.image_settings.file_format = "PNG";
scene.render.image_settings.color_mode = "RGB";
scene.render.engine = "CYCLES";
scene.cycles.device = "CPU";
scene.cycles.samples = 8;
scene.cycles.use_adaptive_sampling = true;
scene.cycles.adaptive_threshold = 0.08;
scene.cycles.use_denoising = true;
scene.cycles.max_bounces = 4;
scene.cycles.diffuse_bounces = 2;
scene.cycles.glossy_bounces = 2;
scene.cycles.transmission_bounces = 2;
scene.render.use_persistent_data = true;
scene.view_settings.view_transform = "Standard";

for (const ob of Array.from(D.objects)) D.objects.remove(ob);

function hsv(h, s, v) {
  h = ((h % 1) + 1) % 1;
  const i = Math.floor(h * 6);
  const f = h * 6 - i;
  const p = v * (1 - s);
  const q = v * (1 - f * s);
  const t = v * (1 - (1 - f) * s);
  switch (i % 6) {
    case 0: return [v, t, p, 1];
    case 1: return [q, v, p, 1];
    case 2: return [p, v, t, 1];
    case 3: return [p, q, v, 1];
    case 4: return [t, p, v, 1];
    default: return [v, p, q, 1];
  }
}

function keySocket(sock, keys) {
  for (const [frame, value] of keys) {
    sock.default_value = value;
    sock.keyframe_insert("default_value", {frame});
  }
}

const mat = D.materials.new("CityMorph");
mat.use_nodes = true;
const nt = mat.node_tree;
nt.nodes.clear();

const matOut = nt.nodes.new("ShaderNodeOutputMaterial");
const bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled");
nt.links.new(bsdf.outputs.get("BSDF"), matOut.inputs.get("Surface"));

const emitRgb = nt.nodes.new("ShaderNodeRGB");
const hueShift = nt.nodes.new("ShaderNodeHueSaturation");
hueShift.inputs.get("Saturation").default_value = 1.2;
hueShift.inputs.get("Value").default_value = 1.5;
const objInfo = nt.nodes.new("ShaderNodeObjectInfo");
const hueMul = nt.nodes.new("ShaderNodeMath");
hueMul.operation = "MULTIPLY";
hueMul.inputs[1].default_value = 0.35;
nt.links.new(objInfo.outputs.get("Random"), hueMul.inputs[0]);
nt.links.new(hueMul.outputs[0], hueShift.inputs.get("Hue"));
nt.links.new(emitRgb.outputs.get("Color"), hueShift.inputs.get("Color"));
nt.links.new(hueShift.outputs.get("Color"), bsdf.inputs.get("Emission Color"));

const wire = nt.nodes.new("ShaderNodeWireframe");
wire.inputs.get("Size").default_value = 0.02;
const wireAmt = nt.nodes.new("ShaderNodeValue");
wireAmt.name = "WireAmount";
const emitStrength = nt.nodes.new("ShaderNodeValue");
emitStrength.name = "EmitStrength";

const wireMul = nt.nodes.new("ShaderNodeMath");
wireMul.operation = "MULTIPLY";
nt.links.new(wire.outputs.get("Fac"), wireMul.inputs[0]);
nt.links.new(wireAmt.outputs[0], wireMul.inputs[1]);

const wireInv = nt.nodes.new("ShaderNodeMath");
wireInv.operation = "SUBTRACT";
wireInv.inputs[0].default_value = 1;
nt.links.new(wireAmt.outputs[0], wireInv.inputs[1]);

const wireAdd = nt.nodes.new("ShaderNodeMath");
wireAdd.operation = "ADD";
nt.links.new(wireInv.outputs[0], wireAdd.inputs[0]);
nt.links.new(wireMul.outputs[0], wireAdd.inputs[1]);

const strengthMul = nt.nodes.new("ShaderNodeMath");
strengthMul.operation = "MULTIPLY";
nt.links.new(emitStrength.outputs[0], strengthMul.inputs[0]);
nt.links.new(wireAdd.outputs[0], strengthMul.inputs[1]);
nt.links.new(strengthMul.outputs[0], bsdf.inputs.get("Emission Strength"));

keySocket(bsdf.inputs.get("Base Color"), [
  [1, [0.93, 0.9, 0.84, 1]],
  [45, [0.93, 0.9, 0.84, 1]],
  [55, [0.06, 0.01, 0.1, 1]],
  [95, [0.02, 0.0, 0.06, 1]],
  [110, [0.0, 0.0, 0.0, 1]],
  [150, [0.0, 0.0, 0.0, 1]],
]);

keySocket(emitRgb.outputs.get("Color"), [
  [1, [0, 0, 0, 1]],
  [45, [0, 0, 0, 1]],
  [50, hsv(0.86, 1, 1)],
  [60, hsv(0.0, 1, 1)],
  [70, hsv(0.12, 1, 1)],
  [80, hsv(0.3, 1, 1)],
  [90, hsv(0.5, 1, 1)],
  [100, hsv(0.68, 1, 1)],
  [110, [0.05, 1.0, 0.9, 1]],
  [125, [1.0, 0.05, 0.4, 1]],
  [140, [0.2, 1.0, 0.1, 1]],
  [150, [0.0, 1.0, 1.0, 1]],
]);

keySocket(emitStrength.outputs[0], [
  [1, 0],
  [44, 0],
  [50, 6],
  [95, 6],
  [105, 2],
  [112, 4],
  [150, 4],
]);

keySocket(wireAmt.outputs[0], [
  [1, 0],
  [95, 0],
  [110, 1],
  [150, 1],
]);

keySocket(bsdf.inputs.get("Roughness"), [
  [1, 0.8],
  [45, 0.35],
  [95, 0.2],
  [150, 0.05],
]);

keySocket(bsdf.inputs.get("Metallic"), [
  [1, 0],
  [60, 0.4],
  [150, 0.9],
]);

const world = D.worlds.new("CityWorld");
scene.world = world;
world.use_nodes = true;
const bg = world.node_tree.nodes.get("Background");
keySocket(bg.inputs.get("Color"), [
  [1, [0.02, 0.01, 0.04, 1]],
  [45, [0.03, 0.0, 0.06, 1]],
  [90, [0.08, 0.0, 0.02, 1]],
  [120, [0.0, 0.01, 0.03, 1]],
  [150, [0.0, 0.0, 0.0, 1]],
]);
keySocket(bg.inputs.get("Strength"), [
  [1, 0.4],
  [45, 0.35],
  [95, 0.2],
  [150, 0.08],
]);

function addArea(name, location, energy, size, color) {
  const light = D.lights.new(name, "AREA");
  light.energy = energy;
  light.shape = "DISK";
  light.size = size;
  light.color = color;
  const ob = D.objects.new(name, light);
  scene.collection.objects.link(ob);
  ob.location = location;
  ob.rotation_euler = Vector([0, 0, 1]).sub(Vector(location)).to_track_quat("-Z", "Y").to_euler();
  return ob;
}

addArea("Key", [0, -7, 9], 1400, 9, [1.0, 0.92, 0.85]);
addArea("Rim", [7, 5, 6], 500, 6, [0.35, 0.6, 1.0]);
addArea("Slam", [-6, 2, 3], 350, 5, [1.0, 0.25, 0.6]);

const before = new Set(Array.from(D.objects).map((o) => o.name));
bpy.ops.mesh.primitive_cube_add({size: 1});
const cubeSeed = Array.from(D.objects).find((o) => !before.has(o.name));
const cubeMesh = cubeSeed.data;
cubeMesh.materials.append(mat);

const NX = 6;
const NY = 6;
const SP = 1.15;
const maxY = ((NY - 1) / 2) * SP;

const frames = [];
for (let f = FRAME_START; f <= FRAME_END; f += 2) frames.push(f);
if (frames[frames.length - 1] !== FRAME_END) frames.push(FRAME_END);

function sampleCell(f, i, j) {
  const t = (f - 1) / FPS;
  const x = (i - (NX - 1) / 2) * SP;
  const y = (j - (NY - 1) / 2) * SP;
  const seed = i * 1.7 + j * 2.3;
  const yn = y / maxY;
  const fold = Math.sin(t * 0.85) * 1.05;
  const theta0 = fold * yn * yn + 0.3 * Math.sin(t * 1.6 + x * 0.7) * yn + 0.16 * Math.sin(t * 2.7 + seed);
  const h0 = 1.1 + 1.8 * Math.abs(Math.sin(seed * 1.3));
  const w0 = 0.4 + 0.12 * Math.abs(Math.cos(seed));
  const sz0 = 1 + 0.3 * Math.sin(t * 1.7 + seed * 1.3);
  const s0 = 1 + 0.22 * Math.sin(t * 2.2 + seed);
  const upY0 = -Math.sin(theta0);
  const upZ0 = Math.cos(theta0);
  const half0 = 0.5 * h0 * sz0;
  const cy = y * Math.cos(theta0);
  const cz = y * Math.sin(theta0);
  const loc0 = [x + 0.1 * Math.sin(t + seed), cy + upY0 * half0, cz + upZ0 * half0 + 0.3];
  const rot0 = [theta0, 0.15 * Math.sin(t * 1.1 + seed), 0.5 * Math.sin(t * 0.8 + seed * 1.4)];
  const scale0 = [w0 * s0, w0 * s0, h0 * sz0];

  const theta1 = theta0 * 1.8 + 0.35 * Math.sin(t * 2.3 + seed * 2.0);
  const h1 = h0 * 0.55;
  const sz1 = 1 + 0.4 * Math.sin(t * 2.0 + seed);
  const s1 = 1 + 0.3 * Math.sin(t * 2.6 + seed * 0.7);
  const upY1 = -Math.sin(theta1);
  const upZ1 = Math.cos(theta1);
  const topY = loc0[1] + upY0 * half0;
  const topZ = loc0[2] + upZ0 * half0;
  const half1 = 0.5 * h1 * sz1;
  const loc1 = [x - 0.08 * Math.sin(t + seed), topY + upY1 * half1, topZ + upZ1 * half1];
  const rot1 = [theta1, 0.3 * Math.sin(t * 1.5 + seed), 0.9 * Math.sin(t * 1.1 + seed)];
  const scale1 = [w0 * 0.6 * s1, w0 * 0.6 * s1, h1 * sz1];

  return [
    {loc: loc0, rot: rot0, scale: scale0},
    {loc: loc1, rot: rot1, scale: scale1},
  ];
}

function animate(ob, sample) {
  ob.animation_data_create();
  const act = D.actions.new("morph_" + ob.name);
  ob.animation_data.action = act;

  const vals = {location: [[], [], []], rotation_euler: [[], [], []], scale: [[], [], []]};
  for (const f of frames) {
    const s = sample(f);
    for (let a = 0; a < 3; a++) {
      vals.location[a].push(s.loc[a]);
      vals.rotation_euler[a].push(s.rot[a]);
      vals.scale[a].push(s.scale[a]);
    }
  }

  for (const path of ["location", "rotation_euler", "scale"]) {
    for (let idx = 0; idx < 3; idx++) {
      const fc = act.fcurve_ensure_for_datablock(ob, path, {index: idx});
      const n = frames.length;
      fc.keyframe_points.add(n);
      const co = new Float32Array(n * 2);
      for (let k = 0; k < n; k++) {
        co[2 * k] = frames[k];
        co[2 * k + 1] = vals[path][idx][k];
      }
      fc.keyframe_points.foreach_set("co", co);
      fc.update();
    }
  }
}

for (let i = 0; i < NX; i++) {
  for (let j = 0; j < NY; j++) {
    for (let tier = 0; tier < 2; tier++) {
      const ob = D.objects.new("Bldg_" + i + "_" + j + "_" + tier, cubeMesh);
      scene.collection.objects.link(ob);
      const idx = tier;
      animate(ob, (f) => sampleCell(f, i, j)[idx]);
    }
  }
}
D.objects.remove(cubeSeed);

const camData = D.cameras.new("CityCam");
const cam = D.objects.new("CityCam", camData);
scene.collection.objects.link(cam);
scene.camera = cam;
camData.lens = 24;
camData.clip_start = 0.1;
camData.clip_end = 200;

animate(cam, (f) => {
  const t = (f - 1) / FPS;
  const u = (f - 1) / (FRAME_END - 1);
  const loc = [0.9 * Math.sin(t * 0.7), -12.5 + 7.5 * u, 5.2 - 1.6 * u + 0.25 * Math.sin(t * 1.1)];
  const target = [0.6 * Math.sin(t * 0.5), 0.5, 1.5 + 0.5 * Math.sin(t * 0.8)];
  const e = Vector(target).sub(Vector(loc)).to_track_quat("-Z", "Y").to_euler();
  return {loc, rot: [e.x, e.y, e.z], scale: [1, 1, 1]};
});

scene.frame_set(FRAME_START);
await ba.render.sequence({
  out_dir: OUT_DIR,
  frame_start: FRAME_START,
  frame_end: FRAME_END,
  device: "CPU",
});
