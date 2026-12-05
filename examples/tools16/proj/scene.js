import * as THREE from "./lib/three/three.module.js";

export const SHOTS = Object.freeze([
  { tool: "HyperFrames",    start: 0.00, peel: 0.00, landing: 1.30, end: 3.40, x: -4.65, y: 1.15 },
  { tool: "three.js",       start: 3.40, peel: 3.90, landing: 4.80, end: 5.90, x: -1.55, y: 1.15 },
  { tool: "Blender + MCP",  start: 5.90, peel: 6.40, landing: 7.30, end: 8.40, x:  1.55, y: 1.15 },
  { tool: "rembg",          start: 8.40, peel: 8.90, landing: 9.80, end: 10.90, x: 4.65, y: 1.15 },
  { tool: "Lottie",         start: 10.90, peel: 11.40, landing: 12.30, end: 13.40, x: -4.65, y: -1.15 },
  { tool: "Impeccable",     start: 13.40, peel: 13.90, landing: 14.80, end: 15.90, x: -1.55, y: -1.15 },
  { tool: "MengTo Skills",  start: 15.90, peel: 16.40, landing: 17.30, end: 18.40, x:  1.55, y: -1.15 },
  { tool: "FFmpeg",         start: 18.40, peel: 18.90, landing: 19.80, end: 20.90, x:  4.65, y: -1.15 },
].map(Object.freeze));

const W = 1920, H = 1080, WIDTH = 2.6, HEIGHT = 1.8, THICKNESS = .012;
const PRINT_W = 1024, PRINT_H = Math.round(PRINT_W * HEIGHT / WIDTH);
const TAU = Math.PI * 2, RAD = Math.PI / 180;
const BONE = "#efe9dc", INK = "#0e0f12", COBALT = "#1f43c9";
const PRINTS = [
  [INK, BONE, .24],
  [BONE, INK, .74],
  ["#ff5a1f", INK, .29, ["Blender", "+ MCP"]],
  ["#d9dde2", INK, .77],
  ["#c8a24a", INK, .39],
  ["#7b1e2b", BONE, .26],
  ["#1d4a38", BONE, .30, ["MengTo", "Skills"]],
  [BONE, INK, .70],
];
const clamp = (x) => Math.min(1, Math.max(0, x));
const mix = (a, b, x) => a + (b - a) * x;
const easeInOut = (u, power) => u < .5 ? (2 * u) ** power / 2 : 1 - (2 - 2 * u) ** power / 2;

function mulberry32(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let n = Math.imul(seed ^ (seed >>> 15), seed | 1);
    n ^= n + Math.imul(n ^ (n >>> 7), n | 61);
    return ((n ^ (n >>> 14)) >>> 0) / 4294967296;
  };
}

function surface(w, h) {
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  return canvas.getContext("2d");
}

function texture(ctx, srgb = false) {
  const map = new THREE.CanvasTexture(ctx.canvas);
  map.generateMipmaps = true;
  map.minFilter = THREE.LinearMipmapLinearFilter;
  map.magFilter = THREE.LinearFilter;
  if (srgb) map.colorSpace = THREE.SRGBColorSpace;
  return map;
}

function rounded(ctx, x, y, w, h, r, color) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
  ctx.fillStyle = color;
  ctx.fill();
}

// All eight glyphs are original pictograms built in the same print coordinate system.
function glyph(ctx, i, accent, field) {
  const path = (points, fill = false) => {
    ctx.beginPath();
    for (const [j, [x, y]] of points.entries()) j ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    if (fill) { ctx.closePath(); ctx.fill(); } else ctx.stroke();
  };
  const rect = (x, y, w, h) => ctx.strokeRect(x, y, w, h);
  const dot = (x, y, r) => { ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); };
  ctx.lineWidth = 12;
  ctx.lineJoin = "round";
  ctx.lineCap = "round";
  ctx.fillStyle = ctx.strokeStyle = accent;
  if (i === 0) {
    for (const x of [-1, 1]) for (const y of [-1, 1]) {
      path([[x * 56, y * 76], [x * 110, y * 76], [x * 110, y * 39]]);
    }
    path([[-25, -51], [61, 0], [-25, 51]], true);
  } else if (i === 1) {
    const a = [-84, -40], b = [0, -89], c = [84, -40], d = [84, 55],
      e = [0, 100], f = [-84, 55], g = [0, 8];
    ctx.lineWidth = 8;
    path([a, b, c, d, e, f, a]); path([a, g, c]); path([g, e]);
    ctx.strokeStyle = COBALT;
    ctx.lineWidth = 15;
    path([a, g, c]); path([g, e]);
  } else if (i === 2) {
    ctx.lineWidth = 25;
    ctx.beginPath(); ctx.ellipse(0, 0, 107, 47, -.47, 0, TAU); ctx.stroke();
    ctx.fillStyle = field; dot(0, -4, 48);
    ctx.fillStyle = accent; dot(0, -4, 31);
  } else if (i === 3) {
    ctx.setLineDash([17, 15]);
    ctx.beginPath(); ctx.roundRect(-110, -82, 220, 164, 24); ctx.stroke();
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.moveTo(-78, 51); ctx.lineTo(-72, 30); ctx.bezierCurveTo(-66, 8, -31, 16, -31, -5);
    ctx.bezierCurveTo(-45, -19, -46, -55, -17, -58); ctx.bezierCurveTo(13, -60, 19, -26, 4, -5);
    ctx.bezierCurveTo(4, 15, 41, 9, 47, 51); ctx.closePath(); ctx.fill();
    for (let x = 0; x < 3; x++) for (let y = 0; y < 3; y++) {
      if ((x + y) % 2 === 0) ctx.fillRect(44 + 17 * x, -62 + 17 * y, 17, 17);
    }
  } else if (i === 4) {
    ctx.lineWidth = 8;
    path([[-84, 55], [-23, 55]]); path([[23, -55], [84, -55]]);
    dot(-23, 55, 9); dot(23, -55, 9);
    ctx.lineWidth = 14;
    ctx.beginPath(); ctx.moveTo(-84, 55); ctx.bezierCurveTo(10, 55, -11, -55, 84, -55); ctx.stroke();
    for (const [x, y] of [[-84, 55], [84, -55]]) path([[x - 24, y], [x, y - 24], [x + 24, y], [x, y + 24]], true);
  } else if (i === 5) {
    ctx.lineWidth = 8;
    ctx.beginPath(); ctx.arc(0, 0, 72, 0, TAU); ctx.stroke();
    for (let j = 0; j < 4; j++) {
      const x = Math.cos(j * TAU / 4), y = Math.sin(j * TAU / 4);
      path([[x * 58, y * 58], [x * 94, y * 94]]);
    }
    ctx.lineWidth = 19; path([[-42, -1], [-13, 30], [49, -37]]);
  } else if (i === 6) {
    rect(-92, -15, 184, 96);
    path([[-93, -20], [-105, -54], [74, -102], [86, -68], [-93, -20]]);
    for (let j = 0; j < 3; j++) path([[-61 + 51 * j, -64 - 14 * j], [-43 + 51 * j, -36 - 14 * j]]);
    path([[-68, 23], [61, 23]]); path([[-68, 54], [16, 54]]);
  } else {
    ctx.fillStyle = ctx.strokeStyle = COBALT;
    rect(-112, -77, 224, 154);
    for (const x of [-86, -43, 0, 43, 86]) for (const y of [-56, 44]) ctx.fillRect(x - 9, y, 18, 12);
    ctx.fillStyle = accent;
    path([[-23, -31], [40, 0], [-23, 31]], true);
  }
}

function printMaps(i, anisotropy) {
  const ctx = surface(PRINT_W, PRINT_H);
  const [field, ink, , lines = [SHOTS[i].tool]] = PRINTS[i];
  // Extend the bone border through the texture corners. Geometry cuts the outline.
  ctx.fillStyle = BONE;
  ctx.fillRect(0, 0, PRINT_W, PRINT_H);
  if (i === 7) {
    rounded(ctx, 22, 22, PRINT_W - 44, PRINT_H - 44, 42, COBALT);
    rounded(ctx, 43, 43, PRINT_W - 86, PRINT_H - 86, 21, BONE);
  } else {
    rounded(ctx, 22, 22, PRINT_W - 44, PRINT_H - 44, 42, field);
  }
  ctx.save();
  ctx.translate(512, lines.length === 2 ? 181 : 232);
  glyph(ctx, i, ink, field);
  ctx.restore();
  ctx.font = '400 190px "Archivo Black", Inter, sans-serif';
  ctx.letterSpacing = "-1.5px";
  ctx.textAlign = "center";
  ctx.textBaseline = "alphabetic";
  ctx.fillStyle = ink;
  lines.forEach((line, j) => {
    ctx.save();
    ctx.translate(512, lines.length === 2 ? 415 + j * 190 : 500);
    { const k = Math.min(lines.length === 2 ? .88 : 1, (i === 7 ? 700 : 780) / ctx.measureText(line).width); ctx.scale(k, k); }
    ctx.fillText(line, 0, 0);
    ctx.restore();
  });
  const map = texture(ctx, true);
  map.anisotropy = anisotropy;
  if (i !== 0) return { map };
  // Read the single print raster. Red masks foil and clearcoat off the glyph,
  // type and border. Green varies foil thickness smoothly across the ink.
  const film = surface(PRINT_W, PRINT_H);
  const pixels = ctx.getImageData(0, 0, PRINT_W, PRINT_H);
  for (let y = 0, j = 0; y < PRINT_H; y++) for (let x = 0; x < PRINT_W; x++, j += 4) {
    pixels.data[j] = 255 * clamp((239 - pixels.data[j]) / (239 - 14));
    pixels.data[j + 1] = 128 + 127 * Math.sin(TAU * (.73 * x / PRINT_W + .38 * y / PRINT_H));
    pixels.data[j + 2] = 0;
  }
  film.putImageData(pixels, 0, 0);
  const foil = texture(film);
  foil.anisotropy = anisotropy;
  return { map, iridescenceMap: foil, iridescenceThicknessMap: foil, clearcoatMap: foil };
}

function brushMap(size, seed) {
  const ctx = surface(size, size), rnd = mulberry32(seed), pixels = ctx.createImageData(size, size);
  const knots = Math.ceil(size / 144);
  let bundle = 0;
  for (let y = 0, j = 0; y < size; y++) {
    if (y % 4 === 0) bundle = rnd() - .5;
    const line = Array.from({ length: knots }, () => rnd() - .5);
    const row = rnd() - .5;
    for (let x = 0; x < size; x++, j += 4) {
      const k = x * knots / size, a = Math.floor(k);
      const n = 137 + 62 * bundle + 64 * row + 75 * mix(line[a], line[(a + 1) % knots], k - a) + 10 * (rnd() - .5);
      pixels.data[j] = pixels.data[j + 1] = pixels.data[j + 2] = n;
      pixels.data[j + 3] = 255;
    }
  }
  ctx.putImageData(pixels, 0, 0);
  ctx.strokeStyle = "rgba(255,255,255,.03)";
  ctx.lineWidth = 1.3;
  ctx.beginPath();
  for (let i = 0; i < 140; i++) {
    const x = rnd() * size, y = rnd() * size;
    ctx.moveTo(x, y);
    ctx.lineTo(x + 24 + rnd() * 440, y + rnd() * 4 - 2);
  }
  ctx.stroke();
  return texture(ctx);
}

function shadowMap() {
  const size = 256, ctx = surface(size, size), pixels = ctx.createImageData(size, size);
  for (let y = 0, k = 3; y < size; y++) for (let x = 0; x < size; x++, k += 4) {
    const u = Math.abs((x + .5) / size - .5) * 3.06 - 1.14;
    const v = Math.abs((y + .5) / size - .5) * 2.26 - .74;
    const d = Math.hypot(Math.max(0, u), Math.max(0, v)) + Math.min(0, Math.max(u, v)) - .13;
    pixels.data[k] = 255 * Math.exp(-.5 * (Math.max(0, d + .025) / .064) ** 2);
  }
  ctx.putImageData(pixels, 0, 0);
  return texture(ctx);
}

function rigEnvironment(renderer, scene) {
  const rig = new THREE.Scene();
  rig.background = new THREE.Color(.14, .14, .14);
  const strip = (color, intensity, size, position, focus) => {
    const lamp = new THREE.Mesh(new THREE.PlaneGeometry(...size), new THREE.MeshBasicMaterial({
      color: new THREE.Color(color).multiplyScalar(intensity), side: THREE.DoubleSide, toneMapped: false,
    }));
    lamp.position.set(...position);
    lamp.lookAt(...focus);
    rig.add(lamp);
  };
  strip("#ffd9a8", 3.0, [8.6, 2.3], [-3.6, 4.1, 2.8], [0, 0, 0]);
  strip("#9cc4ff", 1.2, [10, 2.0], [1, 2.8, -4.6], [0, 0, 0]);
  strip("#ffffff", 2.1, [9.6, 2.4], [1.9, 5, -.8], [0, 0, 0]);
  strip("#ffffff", 1.45, [2.4, 7.4], [4.1, 4.6, 1.5], [0, 0, 0]);
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(rig, .06, .1, 45, { size: 256 }).texture;
  pmrem.dispose();
  for (const lamp of rig.children) { lamp.geometry.dispose(); lamp.material.dispose(); }
  // Neutral diffuse bounce leaves the warm and cool strips chiefly in the reflections.
  scene.add(new THREE.HemisphereLight("#ffffff", "#77746f", 1.25));
}

function addSlab(scene, anisotropy) {
  const brush = brushMap(2048, 0x5e21);
  brush.anisotropy = anisotropy;
  brush.wrapS = brush.wrapT = THREE.RepeatWrapping;
  // With only scene.environment, r187 ignores per-material envMapIntensity.
  const steel = new THREE.MeshPhysicalMaterial({
    color: "#17181b", metalness: 1, roughness: .78, roughnessMap: brush, anisotropy: .6,
    anisotropyRotation: 0, bumpMap: brush, bumpScale: .0018,
    envMap: scene.environment, envMapIntensity: 2.45, fog: false,
  });
  const sweep = { value: 0 };
  steel.onBeforeCompile = (shader) => {
    shader.uniforms.stripSweep = sweep;
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec2 vSteelXZ;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvSteelXZ = (modelMatrix * vec4(transformed, 1.0)).xz;");
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec2 vSteelXZ;\nuniform float stripSweep;")
      .replace("#include <opaque_fragment>", `
        // A broad finite strip rolls over the real brush. Keep the cool rim out of the steel midtones.
        float streak = texture2D(roughnessMap, vRoughnessMapUv).g;
        float acrossStrip = (vSteelXZ.y + 0.075 * vSteelXZ.x - 2.5 * sin(stripSweep)) / 1.25;
        float strip = 0.043 * exp(-0.5 * acrossStrip * acrossStrip) * (0.62 + 0.76 * streak);
        float grey = dot(outgoingLight, vec3(0.2126, 0.7152, 0.0722)) + 0.008 + 0.016 * streak + strip;
        outgoingLight = grey * vec3(1.02, 1.0, 0.97);
        #include <opaque_fragment>
      `);
  };
  const piece = (near, far, nearY, farY, material) => {
    const g = new THREE.PlaneGeometry(38, 1);
    const pos = g.getAttribute("position");
    const uv = g.getAttribute("uv");
    for (let j = 0; j < 4; j++) {
      const north = j < 2, z = north ? far : near;
      pos.setXYZ(j, pos.getX(j), north ? farY : nearY, z);
      uv.setXY(j, pos.getX(j) / 7.5, -z / 9);
    }
    g.computeVertexNormals();
    scene.add(new THREE.Mesh(g, material));
  };
  const machined = steel.clone();
  machined.roughness = .65;
  machined.envMapIntensity = 2.72;
  machined.onBeforeCompile = steel.onBeforeCompile;
  piece(25, -2.73, 0, 0, steel);
  piece(-2.73, -2.81, 0, -.045, machined);
  piece(-2.81, -24, -.045, -.045, steel);
  return (rotation) => {
    sweep.value = rotation.y;
    steel.envMapRotation.copy(rotation);
    machined.envMapRotation.copy(rotation);
  };
}

const GRID = 64;

function dieCut() {
  const mesh = new THREE.PlaneGeometry(WIDTH, HEIGHT, GRID, GRID);
  const pos = mesh.getAttribute("position"), uv = mesh.getAttribute("uv");
  const radius = WIDTH * 64 / PRINT_W, halfW = WIDTH / 2, halfH = HEIGHT / 2;
  for (let row = 0; row <= GRID; row++) {
    // Sample the corner by angle so even its nearly horizontal ends are smooth.
    const corner = Math.min(row, GRID - row);
    const a = (1 - corner / 12) * Math.PI / 2;
    const y = corner < 12 ? Math.sign(GRID / 2 - row) * (halfH - radius + radius * Math.sin(a))
      : (halfH - radius) * (1 - 2 * (row - 12) / (GRID - 24));
    const extent = corner < 12 ? halfW - radius + radius * Math.cos(a) : halfW;
    for (let col = 0; col <= GRID; col++) {
      const j = row * (GRID + 1) + col, x = extent * (2 * col / GRID - 1);
      pos.setXYZ(j, x, y, 0);
      uv.setXY(j, .5 + x / WIDTH, .5 + y / HEIGHT);
    }
  }
  return mesh;
}

// The two faces and thin cut edge share the same perimeter and deformation.
function makeSticker(scene, i, anisotropy, brass, shadow, gridBrightness) {
  const shot = SHOTS[i], [, , roughness] = PRINTS[i];
  const base = new THREE.Group();
  scene.add(base);
  base.position.set(shot.x, 0, -shot.y);
  const page = new THREE.Group();
  page.rotation.x = -Math.PI / 2;
  base.add(page);

  const mesh = dieCut();
  const backGrid = mesh.clone();
  const face = new THREE.MeshPhysicalMaterial({
    ...printMaps(i, anisotropy), roughness, clearcoat: 1, clearcoatRoughness: .12,
    iridescence: i === 0 ? 1 : 0, iridescenceIOR: 1.6,
    iridescenceThicknessMinimum: 200, iridescenceThicknessMaximum: 600,
    specularIntensity: i === 0 ? .50 : 1, flatShading: false,
    metalness: i === 4 ? .8 : 0, envMap: scene.environment,
  });
  if (i === 4) {
    face.anisotropy = .54;
    face.roughness = .72;
    face.roughnessMap = brass;
  }
  page.add(new THREE.Mesh(mesh, face));
  const paper = new THREE.MeshPhysicalMaterial({
    color: "#838381", roughness: .94, specularIntensity: .27,
    side: THREE.BackSide, flatShading: false, envMap: scene.environment,
  });
  page.add(new THREE.Mesh(backGrid, paper));

  const stride = GRID + 1, outline = [];
  for (let j = GRID; j > 0; j--) outline.push(j);
  for (let j = 0; j < GRID; j++) outline.push(j * stride);
  for (let j = 0; j < GRID; j++) outline.push(GRID * stride + j);
  for (let j = GRID; j > 0; j--) outline.push(j * stride + GRID);
  const edge = new THREE.BufferGeometry(), indices = [];
  edge.setAttribute("position", new THREE.BufferAttribute(new Float32Array(outline.length * 6), 3));
  for (let j = 0; j < outline.length; j++) {
    const a = 2 * j, b = 2 * ((j + 1) % outline.length);
    indices.push(a, a + 1, b, b, a + 1, b + 1);
  }
  edge.setIndex(indices);
  const edgeMat = new THREE.MeshPhysicalMaterial({ color: "#c5c0b7", roughness: .72, envMap: scene.environment });
  for (const material of [face, paper, edgeMat]) {
    material.onBeforeCompile = (shader) => {
      shader.uniforms.gridBrightness = gridBrightness;
      shader.fragmentShader = shader.fragmentShader
        .replace("#include <common>", "#include <common>\nuniform float gridBrightness;")
        .replace("#include <fog_fragment>", "#include <fog_fragment>\ngl_FragColor.rgb *= gridBrightness;");
    };
  }
  page.add(new THREE.Mesh(edge, edgeMat));

  const contactMat = new THREE.MeshBasicMaterial({ map: shadow, transparent: true, opacity: .55, depthWrite: false });
  const contact = new THREE.Mesh(new THREE.PlaneGeometry(3.06, 2.26), contactMat);
  contact.rotation.x = -Math.PI / 2;
  contact.position.set(shot.x + .02, .002, -shot.y);
  scene.add(contact);

  const rest = mesh.getAttribute("position").array.slice();
  const geometry = [mesh, backGrid, edge];
  for (const g of geometry) g.getAttribute("position").setUsage(THREE.DynamicDrawUsage);
  for (const g of [mesh, backGrid]) g.getAttribute("normal").setUsage(THREE.DynamicDrawUsage);
  // Envelope covers every curl and avoids a seek-dependent bounding-sphere recomputation.
  for (const g of geometry) g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 2.5);
  let cachedPeel = -1;
  function shape(p) {
    if (p === cachedPeel) return;
    cachedPeel = p;
    const axis = (.59 + .23 * p + .041 * (i % 3)) * (i === 0 || i % 2 ? 1 : -1);
    const nx = Math.cos(axis), ny = Math.sin(axis);
    const span = Math.abs(nx) * WIDTH / 2 + Math.abs(ny) * HEIGHT / 2;
    const crease = span * (1 - 1.20 * p ** .34);
    const rad = .18 * p ** .24;
    const wrap = 2.24, maxRoll = rad * wrap;
    const front = mesh.getAttribute("position"), back = backGrid.getAttribute("position");
    const rim = edge.getAttribute("position");
    function bend(x, y, j) {
      const d = x * nx + y * ny - crease;
      let dx = 0, z = 0, ss = 0, cc = 1;
      if (p > 0 && d > 0) {
        const a = Math.min(wrap, d / rad), tail = Math.max(0, d - maxRoll);
        ss = Math.sin(a); cc = Math.cos(a);
        dx = rad * ss + tail * cc - d;
        z = rad * (1 - cc) + tail * ss;
      }
      const xx = x + dx * nx, yy = y + dx * ny;
      const vx = -ss * nx, vy = -ss * ny, half = THICKNESS / 2;
      front.setXYZ(j, xx + vx * half, yy + vy * half, z + cc * half);
      back.setXYZ(j, xx - vx * half, yy - vy * half, z - cc * half);
    }
    for (let k = 0; k < rest.length; k += 3) bend(rest[k], rest[k + 1], k / 3);
    outline.forEach((v, j) => {
      rim.setXYZ(2 * j, front.getX(v), front.getY(v), front.getZ(v));
      rim.setXYZ(2 * j + 1, back.getX(v), back.getY(v), back.getZ(v));
    });
    for (const attr of [front, back, rim]) attr.needsUpdate = true;
    for (const g of geometry) g.computeVertexNormals();
  }
  return { base, page, contact, face, paper, edgeMat, contactMat, shape };
}

const gridRevealAt = (t) => easeInOut(clamp((t - 20.90) / 4), 5);

function cameraAt(camera, t) {
  const shotIndex = SHOTS.findLastIndex(({ start }) => start <= t);
  const close = (i, phase) => {
    const { x, y, end, landing } = SHOTS[i], pitch = (55 + [1, -1, 2, 0, -2, 1, -1, 2][i]) * RAD;
    const opener = i === 0 ? .10 * (1 - clamp(phase * end / landing)) ** 4 : 0;
    return [x + .35 * (phase - .5), -y + .37 - opener, pitch, 3.95 / Math.sin(pitch)];
  };
  let x, z, pitch, distance, roll = 0;
  if (t >= 20.90) {
    const last = close(7, 1), e = gridRevealAt(t);
    x = mix(last[0], 0, e);
    z = mix(last[1], 1.15, e);
    pitch = mix(last[2], Math.PI / 2, e);
    distance = mix(last[3], 14.00, e) - .02 * Math.max(0, t - 24.90);
  } else {
    const s = SHOTS[shotIndex], elapsed = t - s.start;
    const target = close(shotIndex, clamp((t - s.peel) / (s.end - s.peel)));
    [x, z, pitch, distance] = target;
    if (shotIndex && elapsed < .50) {
      const previous = close(shotIndex - 1, 1);
      const e = easeInOut(clamp(elapsed / .50), 3), arc = Math.sin(Math.PI * e);
      x = mix(previous[0], x, e);
      z = mix(previous[1], z, e) + .29 * arc;
      pitch = mix(previous[2], pitch, e);
      distance = mix(previous[3], distance, e) + .22 * arc;
      roll = (shotIndex === 4 ? -1 : 1) * 6 * RAD * arc;
    }
  }
  camera.rotation.set(-pitch, 0, roll, "YXZ");
  camera.position.set(x, distance * Math.sin(pitch), z + distance * Math.cos(pitch));
  return shotIndex;
}

const DAMPING = .55;
const DECAY = Math.PI * DAMPING / Math.sqrt(1 - DAMPING ** 2);
const PEAK = Math.atan2(Math.PI, DECAY) / Math.PI;
const BOUNCE_NORM = Math.sin(Math.PI * PEAK) * Math.exp(-DECAY * PEAK);

function stickerAt(sticker, i, t, focus, reveal) {
  const s = SHOTS[i], { base, page, contact, contactMat, face, paper, edgeMat, shape } = sticker;
  const pre = clamp((t - (s.peel - .35)) / .35), drop = (1 - pre) ** 2, fade = 1 - clamp((t - 28.50) / .50);
  base.visible = contact.visible = t >= s.peel - .35 && t < 29.05;
  if (!base.visible) return;
  const landed = t >= s.landing, age = Math.max(0, t - s.landing);
  const p = landed ? 0 : (i === 0 ? .55 : 1) * (1 - clamp((t - s.peel) / (s.landing - s.peel))) ** 4;
  const phase = clamp(age / .36);
  const bounce = phase < 1 ? .04 * Math.sin(Math.PI * phase) * Math.exp(-DECAY * phase) / BOUNCE_NORM : 0;
  const settle = phase * phase * (3 - 2 * phase);
  const float = (.02 + .015 * Math.sin(TAU * t / 3.2)) * settle;
  const scale = mix(1, 1.12, reveal);
  // Open the row gutter on the crane to fill the taller target without stretching the prints.
  base.position.z = contact.position.z = -s.y - Math.sign(s.y) * .35 * reveal;
  base.position.y = THICKNESS * scale / 2 + (landed ? bounce + float : .35 * Math.sqrt(p) + .55 * drop);
  base.scale.setScalar(scale);
  contact.scale.setScalar(scale);
  page.rotation.z = .6 * RAD * Math.sin(TAU * t / 3.2) * settle;
  contactMat.opacity = .55 * (1 - .63 * Math.sqrt(p)) * pre * fade;
  const sweepAt = (offset) => .5 + .5 * Math.cos(TAU * (t - offset) / 8);
  const sweep = mix(sweepAt(s.landing), sweepAt(20.90 + .25 * i), reveal);
  const brightness = mix(.53, 1, focus);
  face.envMapIntensity = (i === 0 ? 1.45 : i === 4 ? 1.7 : .83) * brightness * (.87 + .26 * sweep);
  paper.envMapIntensity = .35 * brightness;
  edgeMat.envMapIntensity = .55 * brightness;
  shape(p);
}

function captions() {
  const tl = window.gsap.timeline({ paused: true });
  const from = { opacity: 0, y: 14 };
  tl.to({}, { duration: 33 }, 0);
  for (const clip of document.querySelectorAll(".caption, .credit")) {
    const child = clip.firstElementChild, start = +clip.dataset.start;
    const duration = +clip.dataset.duration;
    const credit = clip.classList.contains("credit");
    if (start === 0) tl.set(child, { opacity: 1, y: 0 }, 0);
    else tl.fromTo(child, from, { opacity: 1, y: 0, duration: .25, ease: "power3.out", immediateRender: false }, start);
    if (!credit) tl.to(child, { opacity: 0, duration: .15, ease: "power2.in" }, start + duration - .15);
  }
  // The full-frame matte holds the steel at 55 % under the credits; the stickers fade out first.
  tl.fromTo("#credits-dim > span", { opacity: 0 },
    { opacity: .45, duration: .50, ease: "power3.out", immediateRender: false }, 28.50);
  tl.seek(0);
  (window.__timelines ??= {}).main = tl;
}

let draw;
window.addEventListener("hf-seek", ({ detail }) => {
  if (draw) draw(detail.time);
  else detail.waitUntil?.(ready.then(() => draw(detail.time)));
});
const ready = (async () => {
  await Promise.all([
    document.fonts.load('400 190px "Archivo Black"'),
    document.fonts.load("800 96px Inter"),
    document.fonts.load("700 60px Inter"),
    document.fonts.load("900 190px Inter"),
  ]);

  const renderer = new THREE.WebGLRenderer({
    canvas: document.getElementById("steel"), antialias: true, alpha: false, preserveDrawingBuffer: true,
  });
  renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color("#17181b");
  scene.fog = new THREE.FogExp2("#1a1b1e", .052);
  const camera = new THREE.PerspectiveCamera(1, W / H, .06, 65);
  camera.filmGauge = 36;
  camera.setFocalLength(35);
  rigEnvironment(renderer, scene);
  const anisotropy = renderer.capabilities.getMaxAnisotropy();
  const rotateSlab = addSlab(scene, anisotropy);
  const brass = brushMap(512, 0x197e2), shadow = shadowMap();
  brass.anisotropy = anisotropy;
  const gridBrightness = { value: 1 };
  const stickers = SHOTS.map((_, i) => makeSticker(scene, i, anisotropy, brass, shadow, gridBrightness));

  draw = (t) => {
    t = Math.max(0, Math.min(33, t));
    const active = cameraAt(camera, t);
    const reveal = gridRevealAt(t);
    scene.fog.density = mix(.052, .013, reveal);
    scene.environmentRotation.y = TAU * t / 8;
    rotateSlab(scene.environmentRotation);
    gridBrightness.value = mix(1, 0, 1 - (1 - clamp((t - 28.50) / .50)) ** 4);
    stickers.forEach((s, i) => {
      const d = Math.hypot(SHOTS[i].x - camera.position.x, -SHOTS[i].y - camera.position.z);
      const near = 1 - clamp((d - 3.1) / 4.2);
      for (const mat of [s.face, s.paper, s.edgeMat]) mat.envMapRotation.copy(scene.environmentRotation);
      stickerAt(s, i, t, mix(i === active ? 1 : near, 1, reveal), reveal);
    });
    renderer.render(scene, camera);
  };
  draw(0);
  captions();
})();
const hf = (window.__hf ??= {});
(hf.buildReady ??= {}).steel = ready;
