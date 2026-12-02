// paper-theatre style pack: a cut-paper diorama drawn in code (see docs/styles/paper-theatre/README.md).
// Pure deterministic rendering: no Math.random, Date, performance.now, or inter-frame state.
(() => {
  const FK = window.FK;
  const TAU = Math.PI * 2;

  const PAL = {
    // Cool rain field
    sky: ['#2f4257', '#40566e', '#536b82', '#698096'],
    cloud: ['#384c63', '#495f77', '#5d748b'],
    farRoof: ['#2a3b4e', '#32455a', '#243344'],
    house: ['#46596d', '#52677c', '#3d4f62', '#5b7085', '#4c6073'],
    houseRoof: ['#263444', '#2e3e50', '#1f2b38'],
    houseTrim: ['#6c8094', '#334354'],
    winGlow: ['#c8a464', '#b69052'],
    winDark: ['#2a3949', '#324457'],
    sidewalk: ['#3c4753', '#434f5c', '#36404b'],
    kerbTop: ['#525f6d', '#495563'],
    kerbFace: ['#303a45', '#29323c'],
    water: ['#3c5c6b', '#4d7282', '#5e8797', '#749dad'],
    waterFoam: ['#b8d4df', '#d7e8ef'],
    road: ['#212932', '#28323d', '#1c232b'],
    rain: ['#c2dae8', '#9ebbd0', '#dff0f8'],
    // Child's ONE warm accent (yellow)
    yellow: '#f4c424',
    yellowHi: '#fae06b',
    yellowMid: '#e2b01b',
    yellowShade: '#c69312',
    yellowDeep: '#a8790d',
    bootSole: '#222a33',
    legDark: '#2b3948',
    skin: '#ebd0b6',
    skinHi: '#f4dfca',
    skinShade: '#d3b296',
    // Boats
    boatNews: ['#ede8dc', '#dad3c3', '#c0b8a6', '#9a9488'],
    boatBlue: ['#b8d7e8', '#9bc2d8', '#7ca7c0'],
    boatYellow: ['#f6ca32', '#e1b21e', '#c49514'],
    boatWet: ['#939fa9', '#7b8792', '#64707b'],
    // Bike (rigid)
    tyre: '#1b2128',
    rim: '#c4d0da',
    rimShade: '#8c9ba8',
    spoke: '#d8e3ec',
    navy: '#1c2d45',
    navyHi: '#2a4160',
    navyDark: '#132033',
    trouser: '#2c4c3f',
    trouserShade: '#1f392f',
    shoe: '#252a31',
    // Splash (cool white-blue cut-paper layers, not plain white snow)
    splash: ['#e8f5fc', '#bce0f2', '#89bed9', '#f7fcff'],
    // Warm gold (S9)
    goldSky: ['#d9964a', '#e8b468', '#f4cf88', '#fae4b0'],
    goldWater: ['#c98c42', '#dda355', '#edc074', '#f8db9a'],
    // Card
    cardBg: '#1b2430',
  };

  // Cached deterministic 256x256 handmade paper fibre texture
  let fibreCanvas = null;
  let fibrePat = null;
  function getFibrePattern(g) {
    if (!fibreCanvas) {
      const S = 256;
      fibreCanvas = FK.mk(S, S);
      const x = fibreCanvas.getContext('2d');
      const rnd = FK.rand(9137);
      // Fine paper tooth specks
      for (let i = 0; i < 1600; i++) {
        const px = rnd() * S;
        const py = rnd() * S;
        const r = 0.6 + rnd() * 1.4;
        const light = rnd() > 0.48;
        x.fillStyle = light ? 'rgba(255,253,246,0.22)' : 'rgba(12,20,34,0.16)';
        x.fillRect(px, py, r, r);
      }
      // Short fine rag fibres (wrapped across tile edges)
      x.lineCap = 'round';
      for (let i = 0; i < 240; i++) {
        const px = rnd() * S;
        const py = rnd() * S;
        const ang = rnd() * TAU;
        const len = 5 + rnd() * 14;
        const cx = px + Math.cos(ang + 0.35) * len * 0.5;
        const cy = py + Math.sin(ang + 0.35) * len * 0.5;
        const ex = px + Math.cos(ang) * len;
        const ey = py + Math.sin(ang) * len;
        x.strokeStyle = rnd() > 0.5 ? 'rgba(255,252,244,0.20)' : 'rgba(15,24,38,0.15)';
        x.lineWidth = 0.6 + rnd() * 0.7;
        for (const ox of [-S, 0, S]) {
          for (const oy of [-S, 0, S]) {
            if (px + ox < -20 || px + ox > S + 20 || py + oy < -20 || py + oy > S + 20) continue;
            x.beginPath();
            x.moveTo(px + ox, py + oy);
            x.quadraticCurveTo(cx + ox, cy + oy, ex + ox, ey + oy);
            x.stroke();
          }
        }
      }
    }
    if (!fibrePat) fibrePat = g.createPattern(fibreCanvas, 'repeat');
    return fibrePat;
  }

  // Deterministic edge jitter (fixed per sheet via seed, never boils per frame)
  function jitter(pts, seed = 1, amp = 1.6, step = 18, closed = true) {
    if (amp <= 0.01 || pts.length < 2) return pts;
    const out = [];
    const n = closed ? pts.length : pts.length - 1;
    for (let i = 0; i < n; i++) {
      const a = pts[i];
      const b = pts[(i + 1) % pts.length];
      const dx = b[0] - a[0];
      const dy = b[1] - a[1];
      const dist = Math.hypot(dx, dy);
      if (dist < 1e-3) continue;
      const nx = -dy / dist;
      const ny = dx / dist;
      const segs = Math.max(1, Math.round(dist / step));
      for (let j = 0; j < segs; j++) {
        const f = j / segs;
        const px = a[0] + dx * f;
        const py = a[1] + dy * f;
        // Keep corners very close to true corner so folds align tightly
        const cornerW = j === 0 ? 0.25 : 1.0;
        const nVal = FK.noise(f * segs * 0.55 + i * 3.17, i * 1.93, seed);
        const off = nVal * amp * cornerW;
        out.push([px + nx * off, py + ny * off]);
      }
    }
    if (!closed) out.push(pts[pts.length - 1]);
    return out;
  }

  function polyPath(g, pts, closed = true) {
    if (!pts.length) return;
    g.beginPath();
    g.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
    if (closed) g.closePath();
  }

  function rectPoly(x, y, w, h) {
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
  }

  function arcPoly(cx, cy, rx, ry, a0, a1, steps = 20) {
    const pts = [];
    for (let i = 0; i <= steps; i++) {
      const a = FK.lerp(a0, a1, i / steps);
      pts.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]);
    }
    return pts;
  }

  // Core cut-paper sheet renderer: flat matte fill, fixed jittered edge, drop shadow, paper fibre
  function sheet(g, pts, fill, o = {}) {
    const {
      seed = 1,
      amp = 1.6,
      step = 20,
      shadow = { dx: 6, dy: 9, blur: 14, c: 'rgba(10,16,28,0.34)' },
      fibre = 0.28,
      clipFn = null,
      alpha = 1,
    } = o;
    const jpts = amp > 0.01 ? jitter(pts, seed, amp, step, true) : pts;
    const sc = FK.scale || 1;

    g.save();
    if (alpha < 1) g.globalAlpha *= alpha;
    if (shadow) {
      g.shadowColor = shadow.c || 'rgba(10,16,28,0.34)';
      g.shadowOffsetX = (shadow.dx ?? 6) * sc;
      g.shadowOffsetY = (shadow.dy ?? 9) * sc;
      g.shadowBlur = (shadow.blur ?? 14) * sc;
    }
    polyPath(g, jpts, true);
    g.fillStyle = fill;
    g.fill();

    // Disable shadow before clipped overlays (fibre texture + optional clipped details)
    g.shadowColor = 'transparent';
    g.shadowBlur = 0;
    g.shadowOffsetX = 0;
    g.shadowOffsetY = 0;

    if (fibre > 0 || clipFn) {
      g.clip();
      if (clipFn) clipFn(g);
      if (fibre > 0) {
        const pat = getFibrePattern(g);
        if (pat) {
          g.globalAlpha *= fibre;
          g.fillStyle = pat;
          // Fill bounding box of jpts
          let minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9;
          for (let i = 0; i < jpts.length; i++) {
            const p = jpts[i];
            if (p[0] < minX) minX = p[0];
            if (p[1] < minY) minY = p[1];
            if (p[0] > maxX) maxX = p[0];
            if (p[1] > maxY) maxY = p[1];
          }
          g.fillRect(minX - 4, minY - 4, maxX - minX + 8, maxY - minY + 8);
        }
      }
    }
    g.restore();
    return jpts;
  }

  // Torn-edge horizontal ridge strip (great for sky bands, clouds, water ribbons)
  function tornStrip(x0, x1, yTop, yBot, seed, amp = 14, step = 42, freq = 0.0045) {
    const pts = [];
    for (let x = x0; x <= x1; x += step) {
      const y = yTop + amp * FK.noise(x * freq, 1.3, seed) + amp * 0.35 * FK.noise(x * freq * 3.1, 4.7, seed + 2);
      pts.push([x, y]);
    }
    pts.push([x1, yBot], [x0, yBot]);
    return pts;
  }

  // Layered flat cut-paper sky + drifting torn-paper clouds
  function sky(g, t, o = {}) {
    const { x0 = -500, x1 = 1700, horizonY = 820, warm = false } = o;
    const cols = warm ? PAL.goldSky : PAL.sky;
    // Base sheet
    sheet(g, rectPoly(x0, -300, x1 - x0, horizonY + 550), cols[0], { amp: 0, shadow: null, fibre: 0.24 });
    // Layered cut-paper sky horizon bands
    const bands = [
      [horizonY - 560, cols[1], 101, 16],
      [horizonY - 340, cols[2], 102, 18],
      [horizonY - 140, cols[3], 103, 14],
    ];
    for (const [yTop, col, sd, amp] of bands) {
      sheet(g, tornStrip(x0, x1, yTop, horizonY + 260, sd, amp, 54, 0.0032), col, {
        seed: sd,
        amp: 2.2,
        step: 28,
        shadow: { dx: 0, dy: -6, blur: 14, c: 'rgba(14,22,36,0.22)' },
        fibre: 0.24,
      });
    }
    // Torn-paper rain cloud puffs drifting very slowly right
    if (!warm) {
      const clouds = [
        { bx: -140, by: 160, w: 540, h: 120, sp: 5, col: PAL.cloud[0], sd: 201 },
        { bx: 520, by: 110, w: 620, h: 135, sp: 6, col: PAL.cloud[1], sd: 202 },
        { bx: 110, by: 270, w: 580, h: 115, sp: 8, col: PAL.cloud[2], sd: 203 },
        { bx: 880, by: 240, w: 520, h: 110, sp: 7, col: PAL.cloud[1], sd: 204 },
      ];
      for (const cl of clouds) {
        const cx = cl.bx + t * cl.sp;
        const pts = [];
        const steps = 18;
        for (let i = 0; i <= steps; i++) {
          const f = i / steps;
          const x = cx + f * cl.w;
          const bump = Math.sin(f * Math.PI) * cl.h * (0.72 + 0.32 * Math.sin(f * Math.PI * 3.1 + cl.sd));
          const n = 14 * FK.noise(f * 4.5, cl.sd, cl.sd);
          pts.push([x, cl.by - bump + n]);
        }
        pts.push([cx + cl.w, cl.by + 16], [cx, cl.by + 16]);
        sheet(g, pts, cl.col, {
          seed: cl.sd,
          amp: 3.4,
          step: 22,
          shadow: { dx: 4, dy: 10, blur: 16, c: 'rgba(10,16,28,0.28)' },
          fibre: 0.25,
        });
      }
    }
  }

  // Far rooftops & chimneys (depth ~0.25)
  function rooftops(g, x0, x1, baseY, seed = 300) {
    // Two sub-layers of far silhouette gables for deep diorama feel
    for (let layer = 0; layer < 2; layer++) {
      const pts = [[x0, baseY + 260]];
      let x = x0;
      let idx = 0;
      const col = PAL.farRoof[layer];
      const yOff = layer === 0 ? -95 : -20;
      while (x < x1 + 120) {
        const h1 = FK.hash(idx, seed + layer * 40);
        const h2 = FK.hash(idx, seed + layer * 40 + 1);
        const h3 = FK.hash(idx, seed + layer * 40 + 2);
        const w = 120 + h1 * 140;
        const topY = baseY + yOff - 140 - h2 * 165;
        const style = Math.floor(h3 * 3);
        if (style === 0) {
          // Pointed gable roof
          pts.push([x, topY + 75], [x + w * 0.5, topY], [x + w, topY + 75]);
        } else if (style === 1) {
          // Stepped canal-house gable
          pts.push(
            [x, topY + 60], [x + w * 0.22, topY + 60], [x + w * 0.22, topY + 30],
            [x + w * 0.38, topY + 30], [x + w * 0.38, topY], [x + w * 0.62, topY],
            [x + w * 0.62, topY + 30], [x + w * 0.78, topY + 30], [x + w * 0.78, topY + 60],
            [x + w, topY + 60]
          );
        } else {
          // Slanted mansard + chimney
          pts.push([x, topY + 55], [x + w * 0.16, topY + 12], [x + w * 0.62, topY + 12]);
          // Chimney stack
          pts.push([x + w * 0.62, topY - 42], [x + w * 0.76, topY - 42], [x + w * 0.76, topY + 12]);
          pts.push([x + w * 0.86, topY + 12], [x + w, topY + 55]);
        }
        // Occasional tall chimney pot
        if (FK.hash(idx, seed + layer * 40 + 9) > 0.52) {
          const cx = x + w * 0.82;
          const cy = topY + 38;
          pts.push([cx - 12, cy], [cx - 12, cy - 48], [cx + 12, cy - 48], [cx + 12, cy]);
        }
        x += w - 8;
        idx++;
      }
      pts.push([x1 + 140, baseY + 260]);
      sheet(g, pts, col, {
        seed: seed + layer * 17,
        amp: 1.8,
        step: 24,
        shadow: { dx: 6, dy: 10, blur: 16, c: 'rgba(8,14,26,0.38)' },
        fibre: 0.24,
      });
    }
  }

  // Mid house fronts with pitched roofs, shutters, doors, drainpipes, warm-lit windows (depth ~0.50)
  function houses(g, x0, x1, baseY, seed = 400, o = {}) {
    const { warmWindows = true, scaleH = 1.0, litChance = 0.28 } = o;
    let x = x0;
    let idx = 0;
    while (x < x1 + 180) {
      const h1 = FK.hash(idx, seed + 1);
      const h2 = FK.hash(idx, seed + 2);
      const h3 = FK.hash(idx, seed + 3);
      const w = Math.round((220 + h1 * 115) * (0.85 + 0.15 * scaleH));
      const wallH = Math.round((430 + h2 * 185) * scaleH);
      const topY = baseY - wallH;
      const facadeCol = PAL.house[idx % PAL.house.length];
      const roofCol = PAL.houseRoof[idx % PAL.houseRoof.length];

      // Roof sheet behind/overlapping top of wall
      const roofH = Math.round((110 + h3 * 65) * scaleH);
      const roofPts = (idx % 2 === 0)
        ? [[x - 14, topY + 16], [x + w * 0.5, topY - roofH], [x + w + 14, topY + 16]]
        : [[x - 10, topY + 14], [x + 26, topY - roofH * 0.72], [x + w - 26, topY - roofH * 0.72], [x + w + 10, topY + 14]];
      sheet(g, roofPts, roofCol, {
        seed: seed + idx * 13 + 1,
        amp: 1.8,
        step: 22,
        shadow: { dx: 8, dy: 10, blur: 16, c: 'rgba(8,14,24,0.42)' },
        fibre: 0.25,
      });

      // Chimney on roof
      if (FK.hash(idx, seed + 7) > 0.35) {
        const chX = x + w * (0.22 + 0.52 * FK.hash(idx, seed + 8));
        sheet(g, rectPoly(chX, topY - roofH * 0.94, 30, 68 * scaleH), PAL.houseRoof[(idx + 1) % PAL.houseRoof.length], {
          seed: seed + idx * 13 + 2,
          amp: 1.3,
          step: 16,
          shadow: { dx: 5, dy: 6, blur: 10, c: 'rgba(8,14,24,0.35)' },
          fibre: 0.22,
        });
      }

      // Main house wall sheet
      sheet(g, rectPoly(x, topY, w, wallH + 140), facadeCol, {
        seed: seed + idx * 13 + 3,
        amp: 1.6,
        step: 26,
        shadow: { dx: 10, dy: 8, blur: 18, c: 'rgba(8,14,24,0.40)' },
        fibre: 0.28,
        clipFn: cg => {
          // Subtle horizontal cornice strip
          cg.fillStyle = PAL.houseTrim[0];
          cg.fillRect(x - 4, topY + 8, w + 8, 11);
          // Vertical rain drainpipe along right edge
          cg.fillStyle = PAL.houseTrim[1];
          cg.fillRect(x + w - 15, topY + 16, 9, wallH + 120);
        },
      });

      // Recessed windows (rows x cols): select warm-lit windows subordinate to child's yellow
      const cols = w > 250 ? 3 : 2;
      const rowStep = Math.round(145 * scaleH);
      const rows = wallH > 460 * scaleH ? 3 : 2;
      const padX = 28;
      const gapX = (w - padX * 2) / cols;
      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          const wy = topY + Math.round(54 * scaleH) + r * rowStep;
          const wh = Math.round(78 * scaleH);
          if (wy + wh > baseY - 95 * scaleH) continue;
          const ww = Math.min(48, gapX - 24);
          const wx = x + padX + c * gapX + (gapX - ww) * 0.5;
          const isLit = warmWindows && FK.hash(idx * 19 + r * 7 + c, seed + 31) > (1 - litChance);
          const winCol = isLit
            ? PAL.winGlow[(idx + r + c) % PAL.winGlow.length]
            : PAL.winDark[(idx + r) % PAL.winDark.length];

          sheet(g, rectPoly(wx, wy, ww, wh), winCol, {
            seed: seed + idx * 31 + r * 7 + c,
            amp: 0.9,
            step: 16,
            shadow: { dx: -2, dy: -2, blur: 6, c: 'rgba(10,16,28,0.42)' },
            fibre: 0.16,
            clipFn: wg => {
              wg.fillStyle = PAL.houseTrim[1];
              wg.fillRect(wx, wy + wh * 0.46, ww, 4.5);
              wg.fillRect(wx + ww * 0.47, wy, 4.5, wh);
            },
          });
          // Small paper sill below window
          sheet(g, rectPoly(wx - 5, wy + wh - 2, ww + 10, 9), PAL.houseTrim[0], {
            seed: seed + idx * 31 + r * 7 + c + 500,
            amp: 0.8,
            step: 14,
            shadow: { dx: 3, dy: 5, blur: 7, c: 'rgba(8,14,24,0.34)' },
            fibre: 0.2,
          });
        }
      }

      // Front doorway near base
      const dw = Math.round(62 * (0.85 + 0.15 * scaleH)), dh = Math.round(122 * scaleH);
      const dx = x + (idx % 2 === 0 ? 30 : w - 30 - dw);
      sheet(g, rectPoly(dx, baseY - dh, dw, dh + 40), PAL.houseRoof[0], {
        seed: seed + idx * 13 + 9,
        amp: 1.1,
        step: 18,
        shadow: { dx: -2, dy: -3, blur: 8, c: 'rgba(8,14,24,0.42)' },
        fibre: 0.22,
      });

      x += w - 4;
      idx++;
    }
  }

  // Sidewalk, wet charcoal kerb, layered flowing teal-grey gutter stream, and wet road foreground
  function kerbAndGutter(g, x0, x1, kerbY, gutterH, t, o = {}) {
    const { sidewalkH = 120, roadH = 380, flowSpeed = 165, seed = 500 } = o;

    // 1. Sidewalk strip behind kerb top
    sheet(g, rectPoly(x0, kerbY - sidewalkH, x1 - x0, sidewalkH + 14), PAL.sidewalk[0], {
      seed: seed + 1,
      amp: 1.5,
      step: 32,
      shadow: { dx: 0, dy: -8, blur: 16, c: 'rgba(8,14,24,0.32)' },
      fibre: 0.30,
      clipFn: cg => {
        // Individual cut-paper paving slabs
        const slabW = 190;
        const startI = Math.floor(x0 / slabW) - 1;
        const endI = Math.ceil(x1 / slabW) + 1;
        for (let i = startI; i <= endI; i++) {
          const sx = i * slabW;
          cg.fillStyle = PAL.sidewalk[((i % 3) + 3) % 3];
          cg.fillRect(sx + 3, kerbY - sidewalkH + 6, slabW - 6, sidewalkH - 12);
        }
      },
    });

    // 2. Kerb top lip (stone blocks)
    const kerbTopH = 26;
    const kerbFaceH = 58;
    sheet(g, rectPoly(x0, kerbY - kerbTopH * 0.5, x1 - x0, kerbTopH), PAL.kerbTop[0], {
      seed: seed + 2,
      amp: 1.4,
      step: 26,
      shadow: { dx: 0, dy: 8, blur: 12, c: 'rgba(6,10,18,0.42)' },
      fibre: 0.28,
      clipFn: cg => {
        const bw = 210;
        const s0 = Math.floor(x0 / bw) - 1;
        const s1 = Math.ceil(x1 / bw) + 1;
        for (let i = s0; i <= s1; i++) {
          if (i % 2 === 0) {
            cg.fillStyle = PAL.kerbTop[1];
            cg.fillRect(i * bw + 2, kerbY - kerbTopH * 0.5, bw - 5, kerbTopH);
          }
        }
      },
    });

    // 3. Kerb vertical face dropping down into the gutter
    const waterTop = kerbY + kerbTopH * 0.5 + kerbFaceH - 6;
    sheet(g, rectPoly(x0, kerbY + kerbTopH * 0.5 - 2, x1 - x0, kerbFaceH), PAL.kerbFace[0], {
      seed: seed + 3,
      amp: 1.5,
      step: 26,
      shadow: { dx: 0, dy: 12, blur: 18, c: 'rgba(5,10,18,0.52)' },
      fibre: 0.28,
      clipFn: cg => {
        const bw = 210;
        const s0 = Math.floor(x0 / bw) - 1;
        const s1 = Math.ceil(x1 / bw) + 1;
        for (let i = s0; i <= s1; i++) {
          cg.fillStyle = PAL.kerbFace[1];
          cg.fillRect(i * bw, kerbY + kerbTopH * 0.5, 5, kerbFaceH);
        }
      },
    });

    // 4. Layered cut-paper gutter stream flowing left-to-right
    sheet(g, rectPoly(x0, waterTop, x1 - x0, gutterH + 24), PAL.water[0], {
      seed: seed + 4,
      amp: 1.5,
      step: 28,
      shadow: null,
      fibre: 0.22,
    });

    // Animated flowing current ribbons (scroll seamlessly with time)
    const flowShift = t * flowSpeed;
    const ribbonDefs = [
      { dy: 0.14, h: 0.34, col: PAL.water[1], sp: 0.85, sd: 521, amp: 6 },
      { dy: 0.42, h: 0.36, col: PAL.water[2], sp: 1.15, sd: 522, amp: 7 },
      { dy: 0.68, h: 0.26, col: PAL.water[3], sp: 1.0, sd: 523, amp: 5 },
    ];
    g.save();
    g.beginPath();
    g.rect(x0, waterTop, x1 - x0, gutterH + 8);
    g.clip();
    for (const rb of ribbonDefs) {
      const ry = waterTop + gutterH * rb.dy;
      const rh = gutterH * rb.h;
      const pts = [];
      const phase = flowShift * rb.sp;
      for (let x = x0 - 40; x <= x1 + 40; x += 36) {
        const wy = ry + rb.amp * FK.noise((x - phase) * 0.009, 1.5, rb.sd);
        pts.push([x, wy]);
      }
      pts.push([x1 + 40, ry + rh + 24], [x0 - 40, ry + rh + 24]);
      sheet(g, pts, rb.col, {
        seed: rb.sd,
        amp: 0,
        shadow: { dx: 0, dy: 4, blur: 8, c: 'rgba(12,26,38,0.24)' },
        fibre: 0.18,
      });
    }

    // Cut-paper foam & flow streaks riding the stream
    const span = x1 - x0 + 400;
    for (let i = 0; i < 28; i++) {
      const h1 = FK.hash(i, seed + 61);
      const h2 = FK.hash(i, seed + 62);
      const h3 = FK.hash(i, seed + 63);
      const sx = x0 - 200 + (((h1 * span + flowShift * (0.85 + h2 * 0.45)) % span) + span) % span;
      const sy = waterTop + 12 + h2 * (gutterH - 24);
      const sw = 38 + h3 * 88;
      const sh = 4 + h1 * 4.5;
      const col = i % 3 === 0 ? PAL.waterFoam[1] : PAL.waterFoam[0];
      g.save();
      g.globalAlpha = 0.45 + 0.3 * h3;
      g.fillStyle = col;
      g.beginPath();
      g.moveTo(sx, sy);
      g.lineTo(sx + sw * 0.78, sy - sh * 0.3);
      g.lineTo(sx + sw, sy + sh * 0.4);
      g.lineTo(sx + sw * 0.22, sy + sh);
      g.closePath();
      g.fill();
      g.restore();
    }
    g.restore();

    // 5. Wet charcoal street surface (foreground side of gutter)
    const roadTop = waterTop + gutterH;
    sheet(g, tornStrip(x0, x1, roadTop, roadTop + roadH, seed + 70, 5, 48, 0.008), PAL.road[0], {
      seed: seed + 71,
      amp: 1.5,
      step: 28,
      shadow: { dx: 0, dy: -8, blur: 14, c: 'rgba(6,12,20,0.44)' },
      fibre: 0.28,
      clipFn: cg => {
        // Subtle flat wet puddle patches on asphalt
        for (let i = 0; i < 9; i++) {
          const px = x0 + FK.hash(i, seed + 75) * (x1 - x0);
          const py = roadTop + 26 + FK.hash(i, seed + 76) * 140;
          const pw = 140 + FK.hash(i, seed + 77) * 220;
          const ph = 18 + FK.hash(i, seed + 78) * 26;
          cg.fillStyle = PAL.road[1];
          cg.beginPath();
          cg.ellipse(px, py, pw * 0.5, ph * 0.5, 0, 0, TAU);
          cg.fill();
        }
      },
    });

    return { waterTop, waterMidY: waterTop + gutterH * 0.52, roadTop };
  }

  // Cut-paper rain slivers falling diagonally
  function rain(g, t, o = {}) {
    const {
      n = 55,
      rect = [-180, -100, 1440, 1550],
      speed = 1150,
      angle = 0.21,
      len = [32, 68],
      w = [2.2, 4.0],
      alpha = 0.48,
      seed = 600,
    } = o;
    const [rx, ry, rw, rh] = rect;
    const sinA = Math.sin(angle);
    const cosA = Math.cos(angle);
    g.save();
    for (let i = 0; i < n; i++) {
      const h1 = FK.hash(i, seed + 1);
      const h2 = FK.hash(i, seed + 2);
      const h3 = FK.hash(i, seed + 3);
      const sp = speed * (0.78 + h3 * 0.44);
      const lx = rx + ((((h1 * rw - t * sp * sinA) % rw) + rw) % rw);
      const ly = ry + ((((h2 * rh + t * sp * cosA) % rh) + rh) % rh);
      const sl = FK.lerp(len[0], len[1], h3);
      const sw = FK.lerp(w[0], w[1], h1);
      g.fillStyle = PAL.rain[i % PAL.rain.length];
      g.globalAlpha = alpha * (0.55 + 0.45 * h2);
      g.beginPath();
      g.moveTo(lx, ly);
      g.lineTo(lx + sw * 0.7, ly + sw * 0.2);
      g.lineTo(lx - sinA * sl + sw * 0.25, ly + cosA * sl);
      g.lineTo(lx - sinA * sl - sw * 0.4, ly + cosA * sl - sw * 0.15);
      g.closePath();
      g.fill();
    }
    g.restore();
  }

  // Expanding cut-paper raindrop rings on the gutter & wet road
  function rainRings(g, x0, x1, y, h, t, o = {}) {
    const { n = 14, period = 1.35, rMax = 38, seed = 650, alpha = 0.65 } = o;
    g.save();
    for (let i = 0; i < n; i++) {
      const ph = FK.hash(i, seed + 1) * period;
      const cyc = (t + ph) / period;
      const k = Math.floor(cyc);
      const q = cyc - k;
      if (q <= 0.02 || q >= 0.98) continue;
      const rx = x0 + FK.hash(i * 19 + k, seed + 2) * (x1 - x0);
      const ry = y + FK.hash(i * 23 + k, seed + 3) * h;
      const r = 6 + (rMax - 6) * FK.ease.out(q);
      const a = Math.pow(1 - q, 1.4) * alpha;
      // Flat cut-paper ring (double nested filled ellipse minus inner, or thick crisp ring)
      g.globalAlpha = a;
      g.strokeStyle = PAL.waterFoam[1];
      g.lineWidth = Math.max(1.2, 3.6 * (1 - q));
      g.beginPath();
      g.ellipse(rx, ry, r, r * 0.26, 0, 0, TAU);
      g.stroke();
    }
    g.restore();
  }

  // Foreground hanging drips (from upper eaves/awning out of frame, depth > 1)
  function kerbDrips(g, x0, x1, yTop, t, o = {}) {
    const { n = 6, seed = 680, fallH = 1280 } = o;
    g.save();
    for (let i = 0; i < n; i++) {
      const period = 1.4 + FK.hash(i, seed + 1) * 1.1;
      const ph = FK.hash(i, seed + 2) * period;
      const q = ((t + ph) % period) / period;
      const dx = x0 + (i + 0.5) * (x1 - x0) / n + (FK.hash(i, seed + 3) - 0.5) * 90;
      // Swell for first 35%, then drop ballistically
      if (q < 0.35) {
        const sw = FK.ease.inOut(q / 0.35);
        const r = 4 + 6 * sw;
        sheet(g, [
          [dx - r * 0.55, yTop],
          [dx + r * 0.55, yTop],
          [dx + r * 0.85, yTop + r * 1.8],
          [dx, yTop + r * 2.5],
          [dx - r * 0.85, yTop + r * 1.8],
        ], PAL.rain[2], { seed: seed + i, amp: 0.6, step: 10, shadow: null, fibre: 0.1, alpha: 0.78 });
      } else {
        const u = (q - 0.35) / 0.65;
        const dy = yTop + 20 + u * u * fallH;
        const r = 7;
        sheet(g, [
          [dx, dy - r * 2.6],
          [dx + r * 0.9, dy],
          [dx, dy + r * 1.1],
          [dx - r * 0.9, dy],
        ], PAL.rain[2], { seed: seed + i + 20, amp: 0.6, step: 10, shadow: null, fibre: 0.1, alpha: 0.72 });
      }
    }
    g.restore();
  }

  // Helper to blend hex colours (for wetting/greying boats & counter icons)
  function mixHex(c1, c2, t) {
    const a = FK.rgb(c1), b = FK.rgb(c2), k = FK.clamp(t);
    const r = Math.round(FK.lerp(a[0], b[0], k));
    const gr = Math.round(FK.lerp(a[1], b[1], k));
    const bl = Math.round(FK.lerp(a[2], b[2], k));
    return `rgb(${r},${gr},${bl})`;
  }

  // Folded cut-paper boat in 3 papers ('news', 'blue', 'yellow') with sinking/flattened state
  function boat(g, x, y, o = {}) {
    const {
      kind = 'news',
      s = 1,
      t = 0,
      sink = 0,
      rock = 0,
      wet = 0,
      waterlineY = null,
      seed = 700,
      showWake = true,
      shadow = { dx: 6, dy: 10, blur: 14, c: 'rgba(10,18,30,0.38)' },
    } = o;

    const sk = FK.clamp(sink);
    const wt = FK.clamp(Math.max(wet, sk * 0.85));
    const baseCols = kind === 'blue' ? PAL.boatBlue : kind === 'yellow' ? PAL.boatYellow : PAL.boatNews;
    const cLight = mixHex(baseCols[0], PAL.boatWet[0], wt);
    const cMid = mixHex(baseCols[1], PAL.boatWet[1], wt);
    const cDark = mixHex(baseCols[2], PAL.boatWet[2], wt);

    // Gentle bobbing while afloat; drops below waterline as it sinks
    const bob = (1 - sk) * Math.sin(t * 4.2 + seed) * 3.5 * s;
    const tilt = (1 - sk) * (0.045 * Math.sin(t * 3.1 + seed * 0.7)) + rock + sk * 0.34;
    const sinkDy = sk * sk * 52 * s;
    const bx = x;
    const by = y + bob + sinkDy;

    // Water wake & ripple rings underneath boat
    if (showWake && sk < 0.96) {
      g.save();
      g.globalAlpha = 0.55 * (1 - sk * 0.4);
      g.fillStyle = PAL.waterFoam[1];
      // Crisp trailing V-wake strips
      g.beginPath();
      g.moveTo(bx - 125 * s, y + 8 * s);
      g.lineTo(bx - 42 * s, y - 4 * s);
      g.lineTo(bx - 38 * s, y + 2 * s);
      g.lineTo(bx - 132 * s, y + 16 * s);
      g.closePath();
      g.fill();
      g.beginPath();
      g.moveTo(bx - 110 * s, y + 14 * s);
      g.lineTo(bx - 36 * s, y + 8 * s);
      g.lineTo(bx - 34 * s, y + 13 * s);
      g.lineTo(bx - 118 * s, y + 22 * s);
      g.closePath();
      g.fill();
      g.restore();
    }

    // Expanding distress/sink ripples when sinking
    if (sk > 0.05) {
      g.save();
      for (let i = 0; i < 3; i++) {
        const q = FK.clamp((sk * 1.25) - i * 0.22);
        if (q <= 0 || q >= 1) continue;
        const r = (45 + 115 * FK.ease.out(q)) * s;
        g.globalAlpha = (1 - q) * 0.65;
        g.strokeStyle = PAL.waterFoam[1];
        g.lineWidth = Math.max(1.5, 4 * (1 - q));
        g.beginPath();
        g.ellipse(x, y + 4 * s, r, r * 0.24, 0, 0, TAU);
        g.stroke();
      }
      g.restore();
    }

    g.save();
    if (waterlineY != null) {
      g.beginPath();
      g.rect(x - 320 * s, y - 320 * s, 640 * s, (waterlineY - (y - 320 * s)));
      g.clip();
    }

    g.translate(bx, by);
    g.rotate(tilt);
    // Flatten vertically & widen slightly as soggy paper collapses
    const flatY = 1 - sk * 0.62;
    const spreadX = 1 + sk * 0.16;
    g.scale(s * spreadX, s * flatY);

    // Clipped newspaper print-line texture helper (purely abstract thin bars, never text)
    const newsClip = kind === 'news' ? (cg => {
      cg.fillStyle = mixHex(PAL.boatNews[3], '#58626b', wt);
      cg.globalAlpha *= 0.42;
      for (let row = -82; row <= 6; row += 10) {
        for (let col = -90; col <= 65; col += 48) {
          const bw = 22 + FK.hash(row * 7 + col, seed + 5) * 18;
          cg.fillRect(col, row, bw, 3.2);
        }
      }
    }) : null;

    // 1. Rear hull wall (darkest interior fold)
    sheet(g, [[-98, -26], [98, -26], [62, 10], [-62, 10]], cDark, {
      seed: seed + 1, amp: 1.1, step: 18, shadow, fibre: 0.26, clipFn: newsClip,
    });

    // 2. Central folded triangular peak/sail (collapses sideways when sinking)
    const peakLean = sk * 54;
    const peakH = -96 + sk * 46;
    // Shaded right facet of central peak
    sheet(g, [[0 + peakLean, peakH], [48, -14], [-4, -10]], cMid, {
      seed: seed + 2, amp: 1.2, step: 16,
      shadow: { dx: 4, dy: 5, blur: 8, c: 'rgba(10,16,28,0.28)' },
      fibre: 0.26, clipFn: newsClip,
    });
    // Sunlit left facet of central peak
    sheet(g, [[0 + peakLean, peakH], [-4, -10], [-48, -14]], cLight, {
      seed: seed + 3, amp: 1.2, step: 16,
      shadow: { dx: 3, dy: 4, blur: 7, c: 'rgba(10,16,28,0.22)' },
      fibre: 0.26, clipFn: newsClip,
    });

    // 3. Front hull brim (classic crisp origami trapezoid, split into left bright & right mid fold)
    sheet(g, [[-108, -28], [2, -16], [0, 14], [-68, 12]], cLight, {
      seed: seed + 4, amp: 1.3, step: 18,
      shadow: { dx: 4, dy: 7, blur: 10, c: 'rgba(10,16,28,0.30)' },
      fibre: 0.28, clipFn: newsClip,
    });
    sheet(g, [[2, -16], [108, -28], [68, 12], [0, 14]], cMid, {
      seed: seed + 5, amp: 1.3, step: 18,
      shadow: { dx: 4, dy: 7, blur: 10, c: 'rgba(10,16,28,0.26)' },
      fibre: 0.28, clipFn: newsClip,
    });

    // 4. Lower water contact rim shadow on hull base
    g.restore();

    // Subtle dark reflection/contact shadow strip right on the waterline
    if (sk < 0.94) {
      g.save();
      g.globalAlpha = 0.32 * (1 - sk * 0.5);
      g.fillStyle = '#182b38';
      g.beginPath();
      g.ellipse(bx, (waterlineY ?? (y + 11 * s)) + 3 * s, 76 * s * spreadX, 8 * s, 0, 0, TAU);
      g.fill();
      g.restore();
    }
  }

  // Child from knees down: yellow raincoat hem + dark tights/knees + yellow rubber boots
  // Modes: 'stand' | 'walk' | 'stop' | 'stamp' | 'hop'
  function boots(g, x, y, t, o = {}) {
    const {
      s = 1,
      mode = 'stand',
      phase = 0,     // walk cycle phase (radians) or distance-driven
      actionT = 0,   // elapsed time since stamp/hop/stop cue
      showHood = false, // reveals rounded faceless yellow rain-hood when umbrella swings down in S7
      seed = 800,
    } = o;

    // Compute per-boot transforms [dx, dy, rot] for back (left) and front (right) boot, plus body bob
    let b1 = { dx: -24, dy: 0, rot: 0 };   // back boot
    let b2 = { dx: 26, dy: 0, rot: 0 };    // front boot
    let bodyDy = 0;
    let bodyTilt = 0;

    if (mode === 'stand') {
      bodyDy = Math.sin(t * 1.6) * 2;
      b1 = { dx: -24, dy: 0, rot: -0.02 };
      b2 = { dx: 28, dy: 2, rot: 0.03 };
    } else if (mode === 'walk') {
      const p1 = phase;
      const p2 = phase + Math.PI;
      const step = ph => {
        const c = Math.cos(ph);
        const sn = Math.sin(ph);
        const lift = Math.max(0, sn);
        return {
          dx: c * 52,
          dy: -lift * 26,
          rot: lift * 0.24 * (c > 0 ? -1 : 1) + (sn > 0 ? -0.1 : 0.04),
        };
      };
      b1 = step(p1);
      b2 = step(p2);
      bodyDy = -Math.abs(Math.sin(phase)) * 10;
      bodyTilt = 0.04;
    } else if (mode === 'stop') {
      // Sudden braking plant: slight recoil then frozen dead still
      const recoil = Math.exp(-Math.max(0, actionT) * 9) * Math.sin(Math.max(0, actionT) * 26);
      b1 = { dx: -30, dy: 0, rot: -0.05 };
      b2 = { dx: 34, dy: 1, rot: 0.06 };
      bodyDy = recoil * 6;
      bodyTilt = -0.045 * Math.exp(-Math.max(0, actionT) * 5);
    } else if (mode === 'stamp') {
      // Two brisk stamps driven by actionT (0..0.7s)
      const stompCurve = tau => {
        if (tau < 0 || tau > 0.26) return 0;
        const u = tau / 0.26;
        return u < 0.55 ? FK.ease.out(u / 0.55) : 1 - FK.ease.in((u - 0.55) / 0.45);
      };
      const lift1 = stompCurve(actionT);
      const lift2 = stompCurve(actionT - 0.28);
      b2 = { dx: 28, dy: -lift1 * 48, rot: -lift1 * 0.25 };
      b1 = { dx: -24, dy: -lift2 * 48, rot: -lift2 * 0.25 };
      bodyDy = -(lift1 + lift2) * 10;
    } else if (mode === 'hop') {
      // Two joyful hops driven by actionT (0..1.1s)
      const hopCurve = tau => (tau > 0 && tau < 0.42 ? Math.sin((tau / 0.42) * Math.PI) : 0);
      const h = Math.max(hopCurve(actionT), hopCurve(actionT - 0.52));
      bodyDy = -h * 66;
      b1 = { dx: -22 - h * 6, dy: -h * 58, rot: -h * 0.16 };
      b2 = { dx: 26 + h * 6, dy: -h * 64, rot: h * 0.14 };
      bodyTilt = h * 0.05;
    }

    const drawOneBoot = (b, isBack, sd) => {
      const colMain = isBack ? PAL.yellowMid : PAL.yellow;
      const colCuff = isBack ? PAL.yellowShade : PAL.yellowHi;
      g.save();
      g.translate(b.dx, b.dy);
      g.rotate(b.rot);

      // Contact shadow on wet kerb under boot
      const shScale = FK.clamp(1 + b.dy / 90, 0.35, 1);
      g.save();
      g.globalAlpha = 0.38 * shScale;
      g.fillStyle = '#101822';
      g.beginPath();
      g.ellipse(12, -b.dy + 4, 46 * shScale, 10 * shScale, 0, 0, TAU);
      g.fill();
      g.restore();

      // Knee/shin leg segment rising up under coat hem
      sheet(g, [[-15, -162], [17, -162], [14, -95], [-16, -95]], PAL.legDark, {
        seed: sd + 1, amp: 1.0, step: 18,
        shadow: { dx: 4, dy: 5, blur: 8, c: 'rgba(8,14,24,0.34)' },
        fibre: 0.22,
      });

      // Rubber boot shaft + rounded toe
      sheet(g, [
        [-22, -108], [22, -108], [24, -34], [52, -26], [58, -12], [54, -4], [-25, -4], [-24, -38],
      ], colMain, {
        seed: sd + 2, amp: 1.3, step: 16,
        shadow: { dx: 6, dy: 7, blur: 12, c: 'rgba(8,14,24,0.36)' },
        fibre: 0.24,
      });

      // Top boot cuff band
      sheet(g, [[-25, -112], [25, -112], [24, -92], [-24, -92]], colCuff, {
        seed: sd + 3, amp: 1.0, step: 14,
        shadow: { dx: 2, dy: 4, blur: 6, c: 'rgba(10,16,28,0.22)' },
        fibre: 0.22,
      });

      // Chunky dark rubber sole + heel
      sheet(g, [[-26, -12], [56, -12], [55, 2], [14, 2], [10, -2], [-2, -2], [-4, 2], [-27, 2]], PAL.bootSole, {
        seed: sd + 4, amp: 0.9, step: 14,
        shadow: null,
        fibre: 0.18,
      });

      g.restore();
    };

    g.save();
    g.translate(x, y);
    g.scale(s, s);

    // Back boot first
    drawOneBoot(b1, true, seed + 10);
    // Front boot
    drawOneBoot(b2, false, seed + 30);

    // Yellow raincoat hem & pleated A-line lower skirt (wider at hem, tapered gently under umbrella)
    g.save();
    g.translate(0, bodyDy);
    g.rotate(bodyTilt);
    const hemSway = Math.sin(t * 2.4 + seed) * 3.5;
    // Coat back inner shadow sheet
    sheet(g, [[-50, -325], [50, -325], [90 + hemSway, -138], [-88 + hemSway, -138]], PAL.yellowShade, {
      seed: seed + 50, amp: 1.8, step: 22,
      shadow: { dx: 8, dy: 12, blur: 16, c: 'rgba(8,14,24,0.38)' },
      fibre: 0.26,
    });
    // Main raincoat front panels (flared A-line cut-paper pleats)
    sheet(g, [[-48, -330], [10, -330], [20 + hemSway, -140], [-92 + hemSway, -144]], PAL.yellow, {
      seed: seed + 51, amp: 1.7, step: 22,
      shadow: { dx: 5, dy: 7, blur: 10, c: 'rgba(10,16,28,0.24)' },
      fibre: 0.26,
    });
    sheet(g, [[8, -330], [50, -330], [92 + hemSway, -144], [14 + hemSway, -140]], PAL.yellowHi, {
      seed: seed + 52, amp: 1.7, step: 22,
      shadow: { dx: 4, dy: 6, blur: 8, c: 'rgba(10,16,28,0.20)' },
      fibre: 0.25,
    });
    // Raincoat pocket flap (cut-paper detail)
    sheet(g, [[20, -218], [60, -214], [64, -174], [18, -176]], PAL.yellowMid, {
      seed: seed + 53, amp: 1.1, step: 14,
      shadow: { dx: 3, dy: 5, blur: 6, c: 'rgba(10,16,28,0.22)' },
      fibre: 0.24,
    });
    // Optional rounded faceless raincoat shoulder cape + rain-hood (tucked under umbrella when upright, revealed in S7 shield!)
    if (showHood) {
      // Sloped raincoat shoulder cape
      sheet(g, [
        [-52, -318], [-34, -342], [36, -342], [54, -318], [58, -280], [-56, -280],
      ], PAL.yellowMid, {
        seed: seed + 54, amp: 1.3, step: 16,
        shadow: { dx: 4, dy: 6, blur: 9, c: 'rgba(10,16,28,0.26)' },
        fibre: 0.25,
      });
      // Rounded yellow rain-hood silhouette (faceless cut-paper dome looking toward gutter)
      const hoodBack = [
        [-42, -334], [-48, -366], [-34, -396], [2, -408], [38, -396], [48, -364], [40, -334],
      ];
      sheet(g, hoodBack, PAL.yellow, {
        seed: seed + 55, amp: 1.3, step: 14,
        shadow: { dx: 5, dy: 7, blur: 11, c: 'rgba(8,14,24,0.34)' },
        fibre: 0.26,
      });
      // Sunlit front hood brim fold
      sheet(g, [
        [-2, -408], [38, -396], [48, -364], [40, -334], [6, -334], [12, -372],
      ], PAL.yellowHi, {
        seed: seed + 56, amp: 1.1, step: 14,
        shadow: { dx: 3, dy: 4, blur: 6, c: 'rgba(10,16,28,0.18)' },
        fibre: 0.24,
      });
    }
    g.restore();

    g.restore();
  }

  // Yellow cut-paper umbrella: open overhead, swung down as street-side shield (S7), or closed (S8)
  function umbrella(g, x, y, o = {}) {
    const {
      s = 1,
      shieldAmt = 0,     // 0 = upright open over child, 1 = swung forward/down as shield
      shieldAngle = -1.82, // negative = counter-clockwise so convex dome faces left/down-left toward splash
      closeAmt = 0,      // 0 = open, 1 = closed slim cylinder
      showHandle = false,
      tilt = 0,
      t = 0,
      seed = 850,
    } = o;

    const sh = FK.clamp(shieldAmt);
    const cl = FK.clamp(closeAmt);
    const sway = Math.sin(t * 1.9 + seed) * 0.018 * (1 - sh * 0.65);
    const rot = tilt * (1 - sh) + sway + sh * shieldAngle;

    g.save();
    g.translate(x, y);
    g.scale(s, s);
    g.rotate(rot);

    // Shaft + ferrule tip + optional J-handle (hidden behind coat when standing/walking overhead)
    const shaftTop = -238;
    const shaftBot = (showHandle || sh > 0.1 || cl > 0.1) ? 28 : -100;
    sheet(g, [[-5, shaftTop], [5, shaftTop], [4, shaftBot], [-4, shaftBot]], '#38312d', {
      seed: seed + 1, amp: 0.6, step: 24,
      shadow: { dx: 4, dy: 6, blur: 9, c: 'rgba(8,14,24,0.34)' },
      fibre: 0.16,
    });
    if (showHandle || sh > 0.1 || cl > 0.1) {
      sheet(g, [
        [-4, 24], [4, 24], [4, 48], [14, 58], [26, 54], [28, 38],
        [36, 38], [34, 60], [16, 68], [-4, 56],
      ], '#4d3b31', {
        seed: seed + 2, amp: 0.7, step: 12,
        shadow: { dx: 4, dy: 5, blur: 8, c: 'rgba(8,14,24,0.32)' },
        fibre: 0.18,
      });
    }

    // Canopy width narrows when closing
    const cw = FK.lerp(185, 28, cl);
    const ch = FK.lerp(110, 185, cl);
    const rimY = shaftTop + 26 + ch;

    // Back canopy underside (visible dark yellow crescent)
    if (cl < 0.75) {
      sheet(g, [
        [-cw * 0.96, rimY],
        [0, rimY - 22 * (1 - cl)],
        [cw * 0.96, rimY],
        [cw * 0.5, rimY + 14 * (1 - cl)],
        [-cw * 0.5, rimY + 14 * (1 - cl)],
      ], PAL.yellowDeep, {
        seed: seed + 3, amp: 1.4, step: 18,
        shadow: { dx: 6, dy: 12, blur: 18, c: 'rgba(8,14,24,0.42)' },
        fibre: 0.24,
      });
    }

    // 4 scalloped cut-paper yellow canopy panels (left to right, varied matte tones -> crisp folds, no outlines!)
    const panels = [
      { f0: -1.0, f1: -0.45, col: PAL.yellowHi, sd: 11 },
      { f0: -0.45, f1: 0.02, col: PAL.yellow, sd: 12 },
      { f0: 0.02, f1: 0.50, col: PAL.yellowMid, sd: 13 },
      { f0: 0.50, f1: 1.0, col: PAL.yellowShade, sd: 14 },
    ];
    const apexY = shaftTop + 22;
    for (const p of panels) {
      const xA = p.f0 * cw;
      const xB = p.f1 * cw;
      const xM = (xA + xB) * 0.5;
      const yA = apexY + Math.pow(Math.abs(p.f0), 1.65) * ch;
      const yB = apexY + Math.pow(Math.abs(p.f1), 1.65) * ch;
      const rimA = rimY - (1 - Math.abs(p.f0)) * 8 * (1 - cl);
      const rimB = rimY - (1 - Math.abs(p.f1)) * 8 * (1 - cl);
      const scallopY = Math.max(rimA, rimB) - 12 * (1 - cl);
      const pts = [
        [0, apexY],
        [xA * 0.55, apexY + (yA - apexY) * 0.35],
        [xA, rimA],
        [xM, scallopY],
        [xB, rimB],
        [xB * 0.55, apexY + (yB - apexY) * 0.35],
      ];
      sheet(g, pts, p.col, {
        seed: seed + p.sd,
        amp: 1.4,
        step: 16,
        shadow: { dx: 4, dy: 7, blur: 10, c: 'rgba(10,16,28,0.22)' },
        fibre: 0.26,
      });
    }

    // Ferrule tip on top
    sheet(g, [[-4, shaftTop - 8], [4, shaftTop - 8], [6, apexY + 4], [-6, apexY + 4]], '#2d2622', {
      seed: seed + 19, amp: 0.5, step: 10, shadow: null, fibre: 0.12,
    });

    g.restore();
  }

  // Rigid bicycle: spoked wheels turning by distance, mudguards, dark navy frame, crank/pedal, green trouser leg
  function bike(g, xFront, groundY, o = {}) {
    const {
      r = 350,
      wheelbase = 960,
      dist = 0,       // distance travelled in px -> drives spoke & crank rotation rigidly
      seed = 900,
    } = o;

    const hubY = groundY - r;
    const xRear = xFront - wheelbase;
    const wheelAng = dist / r;
    const crankX = xRear + wheelbase * 0.44;
    const crankY = hubY + r * 0.14;
    const crankAng = dist / (r * 0.62);

    const drawWheel = (cx, cy, sd) => {
      g.save();
      g.translate(cx, cy);

      // 1. Turning silver spokes (18 rigid straight spokes + cross flange)
      g.save();
      g.rotate(wheelAng);
      g.fillStyle = PAL.spoke;
      const nSpokes = 18;
      for (let i = 0; i < nSpokes; i++) {
        const a = (i / nSpokes) * TAU;
        g.save();
        g.rotate(a);
        g.fillRect(-2.2, 16, 4.4, r - 48);
        g.restore();
      }
      g.restore();

      // 2. Outer dark tyre & silver rim as crisp flat concentric rings (cut-paper bevel, no morphing)
      const sc = FK.scale || 1;
      g.save();
      g.shadowColor = 'rgba(6,12,22,0.44)';
      g.shadowOffsetX = 10 * sc;
      g.shadowOffsetY = 12 * sc;
      g.shadowBlur = 18 * sc;
      // Tyre ring
      g.beginPath();
      g.arc(0, 0, r, 0, TAU, false);
      g.arc(0, 0, r - 34, 0, TAU, true);
      g.fillStyle = PAL.tyre;
      g.fill('evenodd');
      g.restore();

      // Silver rim ring
      g.beginPath();
      g.arc(0, 0, r - 33, 0, TAU, false);
      g.arc(0, 0, r - 52, 0, TAU, true);
      g.fillStyle = PAL.rim;
      g.fill('evenodd');

      // Inner rim shade
      g.beginPath();
      g.arc(0, 0, r - 51, 0, TAU, false);
      g.arc(0, 0, r - 58, 0, TAU, true);
      g.fillStyle = PAL.rimShade;
      g.fill('evenodd');

      // Central hub
      sheet(g, arcPoly(0, 0, 26, 26, 0, TAU, 16), PAL.rimShade, {
        seed: sd + 2, amp: 0.7, step: 12,
        shadow: { dx: 4, dy: 5, blur: 8, c: 'rgba(8,14,24,0.38)' },
        fibre: 0.18,
      });
      sheet(g, arcPoly(0, 0, 11, 11, 0, TAU, 12), PAL.spoke, {
        seed: sd + 3, amp: 0.4, step: 10, shadow: null, fibre: 0.1,
      });

      // Curved dark navy mudguard hugging top-rear quadrant of wheel
      const mgR0 = r + 10;
      const mgR1 = r + 32;
      const aStart = -Math.PI * 0.94;
      const aEnd = -Math.PI * 0.22;
      const mgPts = [
        ...arcPoly(0, 0, mgR1, mgR1, aStart, aEnd, 22),
        ...arcPoly(0, 0, mgR0, mgR0, aEnd, aStart, 22),
      ];
      sheet(g, mgPts, PAL.navy, {
        seed: sd + 5, amp: 1.2, step: 20,
        shadow: { dx: 6, dy: 9, blur: 14, c: 'rgba(6,12,22,0.42)' },
        fibre: 0.24,
      });
      // Rigid silver mudguard stay rods down to hub
      g.fillStyle = PAL.rim;
      for (const sa of [-Math.PI * 0.88, -Math.PI * 0.56]) {
        g.save();
        g.rotate(sa);
        g.fillRect(0, -3.5, mgR0 + 4, 7);
        g.restore();
      }

      g.restore();
    };

    // Tube helper: draws a rigid straight cut-paper frame tube between two points
    const tube = (x1, y1, x2, y2, thick, col, sd) => {
      const dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy) || 1;
      const nx = (-dy / len) * (thick * 0.5), ny = (dx / len) * (thick * 0.5);
      sheet(g, [
        [x1 + nx, y1 + ny], [x2 + nx, y2 + ny], [x2 - nx, y2 - ny], [x1 - nx, y1 - ny],
      ], col, {
        seed: sd, amp: 0.9, step: 24,
        shadow: { dx: 7, dy: 9, blur: 13, c: 'rgba(6,12,22,0.40)' },
        fibre: 0.22,
      });
    };

    // Draw rear & front wheels
    drawWheel(xRear, hubY, seed + 10);
    drawWheel(xFront, hubY, seed + 30);

    // Rigid dark navy diamond frame + front fork + seatpost & handlebar stem
    const headTopX = xFront - 120, headTopY = hubY - r * 1.18;
    const headBotX = xFront - 85, headBotY = hubY - r * 0.82;
    const seatTopX = crankX - 118, seatTopY = hubY - r * 1.20;

    // Chainstay, seatstay, seat tube, down tube, top tube, front fork, stem & seatpost
    tube(xRear, hubY, crankX, crankY, 22, PAL.navyDark, seed + 51);
    tube(xRear, hubY, seatTopX + 20, seatTopY + 55, 20, PAL.navyDark, seed + 52);
    tube(crankX, crankY, seatTopX, seatTopY, 32, PAL.navy, seed + 53);
    tube(crankX, crankY, headBotX, headBotY, 34, PAL.navyHi, seed + 54);
    tube(seatTopX + 12, seatTopY + 32, headTopX, headTopY + 12, 28, PAL.navy, seed + 55);
    tube(headTopX, headTopY, headBotX, headBotY, 38, PAL.navyHi, seed + 56);
    tube(headBotX, headBotY, xFront, hubY, 30, PAL.navy, seed + 57);
    // Silver handlebar stem rising up + curved handlebar at top
    const stemTopX = headTopX - 34, stemTopY = headTopY - 220;
    tube(headTopX, headTopY, stemTopX, stemTopY, 20, PAL.rimShade, seed + 58);
    tube(stemTopX - 68, stemTopY + 18, stemTopX + 26, stemTopY - 6, 22, '#242b33', seed + 63);
    // Seatpost & dark bicycle saddle
    const saddleX = seatTopX - 24, saddleY = seatTopY - 82;
    tube(seatTopX, seatTopY, saddleX, saddleY + 14, 18, PAL.rimShade, seed + 59);
    sheet(g, [
      [saddleX - 78, saddleY - 12], [saddleX + 68, saddleY - 6],
      [saddleX + 58, saddleY + 18], [saddleX - 66, saddleY + 20],
    ], '#1c2026', {
      seed: seed + 62, amp: 1.0, step: 16,
      shadow: { dx: 5, dy: 7, blur: 10, c: 'rgba(6,12,22,0.40)' },
      fibre: 0.18,
    });

    // Chainring disc at bottom bracket
    sheet(g, arcPoly(crankX, crankY, 64, 64, 0, TAU, 20), PAL.rimShade, {
      seed: seed + 60, amp: 0.9, step: 16,
      shadow: { dx: 5, dy: 7, blur: 10, c: 'rgba(6,12,22,0.36)' },
      fibre: 0.20,
    });

    // Crank arm & pedal
    const crankR = 110;
    const pedX = crankX + Math.cos(crankAng) * crankR;
    const pedY = crankY + Math.sin(crankAng) * crankR;
    tube(crankX, crankY, pedX, pedY, 18, PAL.rim, seed + 61);

    // Rider's dark green trouser legs seated cleanly on saddle + dark leaning coat hem above hip
    const hipX = saddleX - 6;
    const hipY = saddleY - 18;
    const solveLeg = (px, py) => {
      const L1 = 275, L2 = 275;
      const ddx = px - hipX, ddy = py - hipY;
      const d = FK.clamp(Math.hypot(ddx, ddy), 90, L1 + L2 - 14);
      const baseA = Math.atan2(ddy, ddx);
      const cosK = FK.clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1);
      const kneeA = baseA - Math.acos(cosK); // knee bends forward (+x)
      return [hipX + Math.cos(kneeA) * L1, hipY + Math.sin(kneeA) * L1];
    };
    const drawTrouserLeg = (px, py, col, cuffCol, sd) => {
      const [kx, ky] = solveLeg(px, py);
      const ax = px - 10, ay = py - 28;
      const pts = [
        [hipX - 50, hipY - 40],
        [hipX + 54, hipY - 34],
        [kx + 46, ky - 14],
        [kx + 40, ky + 22],
        [ax + 32, ay],
        [ax - 32, ay],
        [kx - 36, ky + 6],
        [hipX - 52, hipY + 26],
      ];
      sheet(g, pts, col, {
        seed: sd, amp: 1.4, step: 22,
        shadow: { dx: 7, dy: 9, blur: 13, c: 'rgba(6,12,22,0.40)' },
        fibre: 0.26,
      });
      sheet(g, rectPoly(ax - 36, ay - 22, 72, 26), cuffCol, {
        seed: sd + 1, amp: 1.0, step: 14, shadow: null, fibre: 0.24,
      });
      sheet(g, [
        [px - 42, py - 30], [px + 18, py - 28], [px + 68, py - 10],
        [px + 64, py + 12], [px - 44, py + 12],
      ], PAL.shoe, {
        seed: sd + 2, amp: 1.1, step: 14,
        shadow: { dx: 5, dy: 7, blur: 10, c: 'rgba(6,12,22,0.40)' },
        fibre: 0.20,
      });
      sheet(g, rectPoly(px - 38, py + 8, 76, 14), '#171c22', {
        seed: sd + 3, amp: 0.6, step: 14, shadow: null, fibre: 0.1,
      });
    };

    // Back trouser leg first (opposite crank), then front trouser leg, then dark rider jacket hem above hip
    const ped2X = crankX - Math.cos(crankAng) * crankR;
    const ped2Y = crankY - Math.sin(crankAng) * crankR;
    drawTrouserLeg(ped2X, ped2Y, PAL.trouserShade, '#162b23', seed + 68);
    drawTrouserLeg(pedX, pedY, PAL.trouser, PAL.trouserShade, seed + 72);
    // Rider's dark charcoal rain-jacket torso leaning forward toward handlebars (exits top of frame)
    sheet(g, [
      [hipX - 66, hipY - 12],
      [hipX + 74, hipY - 22],
      [hipX + 185, hipY - 360],
      [hipX - 18, hipY - 360],
    ], '#222b36', {
      seed: seed + 78, amp: 1.6, step: 24,
      shadow: { dx: 8, dy: 10, blur: 14, c: 'rgba(6,12,22,0.42)' },
      fibre: 0.26,
    });
  }

  // The Splash (star of S3, S5, S7): sweeping breaking cut-paper wave sheets + ballistic spray shards.
  // dt = t - splashCue; rises from dt = -0.18, crests at dt = 0.0..0.06, collapses back into the gutter
  // and fades completely within 0.30s (nothing ever lands on the road below clipBotY).
  function splash(g, x, y, dt, o = {}) {
    const {
      s = 1,
      dur = 0.48,                // -0.18 .. +0.30s (fades cleanly into gutter within 0.30s)
      clipBotY = null,           // world-space Y cutoff (roadTop - 6): nothing renders on the road!
      shield = false,            // true in S7: splash hits canopy dome and fans off it
      shieldOffset = [55, -185], // local scaled offset from (x, y) where canopy intercepts splash
      seed = 950,
    } = o;

    const tStart = -0.18;
    const u = (dt - tStart) / dur;
    if (u <= 0 || u >= 1) return;

    const rise = u < 0.34 ? FK.ease.out3(u / 0.34) : 1;
    const fall = u > 0.42 ? FK.ease.inOut((u - 0.42) / 0.58) : 0;
    const hK = Math.max(0.02, rise * (1 - fall * 0.96));
    const fade = u > 0.66 ? Math.pow(1 - (u - 0.66) / 0.34, 1.3) : FK.clamp(u / 0.08);
    if (fade <= 0.01) return;

    g.save();
    if (clipBotY != null) {
      g.beginPath();
      g.rect(x - 1600, y - 1600, 3200, clipBotY - (y - 1600));
      g.clip();
    }
    g.translate(x, y);
    g.scale(s, s);

    if (!shield) {
      // Unshielded splash (S3, S5): sweeping breaking wave curling RIGHT over the gutter, then collapsing cleanly back into the gutter band
      const layers = [
        { col: PAL.splash[2], h: 365, reach: 285, ox: -42, dy: 4, sd: 1 },
        { col: PAL.splash[1], h: 430, reach: 350, ox: -16, dy: 0, sd: 2 },
        { col: PAL.splash[0], h: 370, reach: 385, ox: 18, dy: -4, sd: 3 },
        { col: PAL.splash[3], h: 240, reach: 300, ox: 48, dy: -6, sd: 4 },
      ];
      for (const L of layers) {
        const curH = L.h * hK;
        const curReach = L.reach * (0.42 + 0.68 * rise + 0.14 * fall);
        const rootX = L.ox + fall * 38;
        const clY = v => Math.min(v, 8);
        const pts = [
          [rootX - 40, clY(L.dy + 6)],
          [rootX - 24, clY(L.dy - curH * 0.42)],
          [rootX + curReach * 0.14, clY(L.dy - curH * 0.84)],
          [rootX + curReach * 0.34, clY(L.dy - curH * 1.06)],
          [rootX + curReach * 0.44, clY(L.dy - curH * 0.78)],
          [rootX + curReach * 0.64, clY(L.dy - curH * 1.03)],
          [rootX + curReach * 0.74, clY(L.dy - curH * 0.68)],
          [rootX + curReach * 0.98, clY(L.dy - curH * 0.82)],
          [rootX + curReach * 1.06, clY(L.dy - curH * 0.44)],
          [rootX + curReach * 0.78, clY(L.dy - curH * 0.30)],
          [rootX + curReach * 0.48, clY(L.dy - curH * 0.14)],
          [rootX + curReach * 0.22, clY(L.dy - curH * 0.05)],
          [rootX + 68 + fall * 32, clY(L.dy + 8)],
        ];
        sheet(g, pts, L.col, {
          seed: seed + L.sd * 19,
          amp: 2.6,
          step: 16,
          shadow: { dx: 8, dy: 8, blur: 12, c: 'rgba(10,24,42,0.32)' },
          fibre: 0.15,
          alpha: fade * (1 - fall * 0.35),
        });
      }
    } else {
      // Shielded splash (S7): surging cut-paper plume hits LEFT outer curve of yellow umbrella dome at shieldOffset
      // and fans dramatically UP-OVER & BACK-LEFT away from the canopy, keeping the yellow dome bold & readable!
      const [sx, sy] = shieldOffset;
      const fanK = FK.ease.out(FK.clamp((u - 0.10) / 0.44));
      const colH = Math.min(Math.abs(sy) + 25, 315 * hK);
      const clY = v => Math.min(v, 6);

      // Leaner rising impact trunk hugging the street (left) side of the dome (stays left of sx + 12)
      const trunkPts = [
        [-72, clY(4)],
        [-54, clY(-colH * 0.64)],
        [sx - 44 - fanK * 24, clY(sy + 18)],
        [sx + 2, clY(sy - 14)],
        [sx + 10, clY(sy + 42)],
        [14, clY(-colH * 0.24)],
        [34, clY(6)],
      ];
      sheet(g, trunkPts, PAL.splash[2], {
        seed: seed + 41, amp: 2.6, step: 16,
        shadow: { dx: 6, dy: 8, blur: 12, c: 'rgba(12,26,44,0.30)' },
        fibre: 0.16, alpha: fade * (1 - fall * 0.25),
      });

      // Dramatic upper crest fan shooting HIGH UP & OVER the top rim of the yellow umbrella (stays above canopy body)
      const upFan = [
        [sx - 10, clY(sy - 12)],
        [sx - 52 - fanK * 92, clY(sy - 145 - fanK * 155 + fall * 75)],
        [sx + 4 - fanK * 12, clY(sy - 210 - fanK * 195 + fall * 95)],
        [sx + 42 + fanK * 28, clY(sy - 145 - fanK * 135 + fall * 85)],
        [sx + 92 + fanK * 68, clY(sy - 185 - fanK * 145 + fall * 95)],
        [sx + 88 + fanK * 45, clY(sy - 115 - fanK * 85 + fall * 75)],
        [sx + 12, clY(sy - 34)],
      ];
      sheet(g, upFan, PAL.splash[1], {
        seed: seed + 43, amp: 2.8, step: 15,
        shadow: { dx: 6, dy: 8, blur: 12, c: 'rgba(12,26,44,0.30)' },
        fibre: 0.15, alpha: fade,
      });

      // Sharp jagged back-left rebound wing fanning cleanly LEFT off the outer dome
      const leftFan = [
        [sx - 4, clY(sy + 14)],
        [sx - 96 - fanK * 175, clY(sy - 95 - fanK * 95 + fall * 85)],
        [sx - 160 - fanK * 215, clY(sy - 22 - fanK * 32 + fall * 105)],
        [sx - 118 - fanK * 145, clY(sy + 50 + fall * 80)],
        [sx - 28, clY(sy + 52)],
      ];
      sheet(g, leftFan, PAL.splash[0], {
        seed: seed + 45, amp: 2.6, step: 14,
        shadow: { dx: 6, dy: 8, blur: 12, c: 'rgba(12,26,44,0.28)' },
        fibre: 0.14, alpha: fade,
      });

      // Crisp bright foam crest hugging the left impact curve of the dome
      const crown = [
        [sx - 16, clY(sy + 16)],
        [sx - 72 - fanK * 75, clY(sy - 62 - fanK * 65 + fall * 55)],
        [sx - 14 - fanK * 12, clY(sy - 135 - fanK * 115 + fall * 65)],
        [sx + 38 + fanK * 42, clY(sy - 118 - fanK * 85 + fall * 65)],
        [sx + 8, clY(sy - 8)],
      ];
      sheet(g, crown, PAL.splash[3], {
        seed: seed + 47, amp: 2.4, step: 14,
        shadow: { dx: 4, dy: 6, blur: 9, c: 'rgba(12,26,44,0.24)' },
        fibre: 0.12, alpha: fade,
      });
    }

    // Gutter-surface impact foam rings as wave collapses back into the gutter band
    if (fall > 0.08) {
      g.save();
      for (let i = 0; i < 4; i++) {
        const q = FK.clamp(fall * 1.15 - i * 0.15);
        if (q <= 0 || q >= 1) continue;
        const rx = (shield ? -35 : 95) + (FK.hash(i, seed + 61) - 0.5) * 210;
        const ry = -28 + FK.hash(i, seed + 62) * 24;
        const rr = 22 + 78 * FK.ease.out(q);
        g.globalAlpha = (1 - q) * fade * 0.65;
        g.strokeStyle = PAL.waterFoam[1];
        g.lineWidth = Math.max(1.4, 3.8 * (1 - q));
        g.beginPath();
        g.ellipse(rx, ry, rr, rr * 0.24, 0, 0, TAU);
        g.stroke();
      }
      g.restore();
    }

    // Ballistic cut-paper water shards & droplets: fall cleanly back into the gutter water band & vanish on landing!
    const nDrops = 32;
    const G = 1650;
    for (let i = 0; i < nDrops; i++) {
      const h1 = FK.hash(i, seed + 81);
      const h2 = FK.hash(i, seed + 82);
      const h3 = FK.hash(i, seed + 83);
      const h4 = FK.hash(i, seed + 84);
      const ang = shield
        ? -Math.PI * (0.28 + 0.68 * h1) // deflects UP, UP-LEFT, and OVER dome (never right into Boat 3)
        : -Math.PI * (0.08 + 0.72 * h1);
      const spd = 540 + 560 * h2;
      const tau = Math.max(0, dt - tStart - h3 * 0.04);
      if (tau <= 0) continue;
      const vx = Math.cos(ang) * spd + (shield ? -65 : 200);
      const vy = Math.sin(ang) * spd * 1.05 - 115;
      const startX = shield ? (shieldOffset[0] + (h4 - 0.5) * 55) : (-10 + h4 * 170);
      const startY = shield ? (shieldOffset[1] + (h3 - 0.5) * 48) : (-95 - h3 * 160);
      const px = startX + vx * tau;
      const py = startY + vy * tau + 0.5 * G * tau * tau;
      const landY = -52 + h4 * 50; // strictly inside the gutter water band (<= -2)
      if (py >= landY && (vy + G * tau) > 0) continue; // returned to gutter water -> gone!
      const sz = (10 + 18 * h3) * (1 - u * 0.25);
      const rot = Math.atan2(vy + G * tau, vx);
      g.save();
      g.translate(px, py);
      g.rotate(rot);
      sheet(g, [
        [-sz * 1.4, 0], [-sz * 0.2, -sz * 0.44], [sz * 0.95, 0], [-sz * 0.2, sz * 0.44],
      ], PAL.splash[i % PAL.splash.length], {
        seed: seed + 100 + i, amp: 0.7, step: 12,
        shadow: { dx: 4, dy: 5, blur: 7, c: 'rgba(10,20,36,0.26)' },
        fibre: 0.12, alpha: fade,
      });
      g.restore();
    }

    g.restore();
  }

  // Crisp cut-paper drops pattering off the tilted umbrella canopy rim down into the gutter (S7 aftermath)
  function canopyPatter(g, x0, y0, x1, y1, gutterY, dt, o = {}) {
    const { n = 24, dur = 0.90, clipBotY = null, seed = 970 } = o;
    if (dt <= 0.08 || dt >= dur + 0.25) return;
    const env = FK.clamp((dt - 0.08) / 0.10) * (1 - FK.clamp((dt - dur * 0.72) / (dur * 0.48)));
    if (env <= 0.01) return;

    g.save();
    if (clipBotY != null) {
      g.beginPath();
      g.rect(Math.min(x0, x1) - 240, Math.min(y0, y1) - 120, Math.abs(x1 - x0) + 480, clipBotY - (Math.min(y0, y1) - 120));
      g.clip();
    }
    const G = 1350;
    for (let i = 0; i < n; i++) {
      const h1 = FK.hash(i, seed + 1);
      const h2 = FK.hash(i, seed + 2);
      const h3 = FK.hash(i, seed + 3);
      // Staggered drops across 0.04..0.38s so a lively curtain of falling drops + landing rings reads at dt=0.40s
      const tDrop = 0.04 + h1 * 0.36;
      const tau = dt - tDrop;
      if (tau <= 0) continue;
      const f = 0.05 + 0.90 * h2;
      const sx = FK.lerp(x0, x1, f);
      const sy = FK.lerp(y0, y1, f);
      const vx = -18 + (h3 - 0.5) * 44;
      const landY = gutterY - 48 + h3 * 42; // strictly inside gutter water band
      const px = sx + vx * tau;
      const py = sy + 65 * tau + 0.5 * G * tau * tau;

      if (py < landY) {
        const r = 6.5 + 5.5 * h3;
        sheet(g, [
          [px, py - r * 2.5],
          [px + r * 0.92, py],
          [px, py + r * 1.2],
          [px - r * 0.92, py],
        ], PAL.splash[i % PAL.splash.length], {
          seed: seed + 30 + i, amp: 0.5, step: 10,
          shadow: { dx: 2, dy: 4, blur: 5, c: 'rgba(10,20,36,0.24)' },
          fibre: 0.1, alpha: env * 0.95,
        });
      } else {
        // Compute exact impact time to draw a crisp expanding gutter ring
        const dyLand = Math.max(4, landY - sy);
        const tLand = (-65 + Math.sqrt(4225 + 2 * G * dyLand)) / G;
        const since = tau - tLand;
        if (since >= 0 && since < 0.34) {
          const q = since / 0.34;
          const lx = sx + vx * tLand;
          const rr = 10 + 44 * FK.ease.out(q);
          g.save();
          g.globalAlpha = (1 - q) * env * 0.80;
          g.strokeStyle = PAL.splash[3];
          g.lineWidth = Math.max(1.6, 3.8 * (1 - q));
          g.beginPath();
          g.ellipse(lx, landY, rr, rr * 0.26, 0, 0, TAU);
          g.stroke();
          g.restore();
        }
      }
    }
    g.restore();
  }

  // Child's cut-paper hand + yellow raincoat cuff & sleeve (for close inserts S2, S4, S6)
  // Anchor (x, y) is the fingertip grip point so hands align cleanly to boats/paper.
  function hand(g, x, y, o = {}) {
    const {
      side = 'right', // 'right' enters from upper-left/left; 'left' mirrors horizontally
      s = 1,
      rot = 0,
      open = 0,       // 0 = gently pinching paper peak, 1 = relaxed open fingers after release
      seed = 880,
    } = o;
    const flip = side === 'left' ? -1 : 1;
    const op = FK.clamp(open);

    g.save();
    g.translate(x, y);
    g.rotate(rot);
    g.scale(s * flip, s);

    // 1. Back thumb peeking behind the paper peak
    const thumbRot = -0.18 - op * 0.22;
    g.save();
    g.translate(-56, -24);
    g.rotate(thumbRot);
    sheet(g, [
      [-10, -14], [48, -10], [64, 4], [52, 22], [-10, 18],
    ], PAL.skinShade, {
      seed: seed + 1, amp: 1.0, step: 14,
      shadow: { dx: 4, dy: 6, blur: 10, c: 'rgba(8,14,24,0.32)' },
      fibre: 0.22,
    });
    g.restore();

    // 2. Forearm yellow raincoat sleeve extending off-frame (upper-left)
    sheet(g, [
      [-520, -255], [-162, -118], [-192, 16], [-560, -82],
    ], PAL.yellow, {
      seed: seed + 2, amp: 1.8, step: 24,
      shadow: { dx: 8, dy: 12, blur: 18, c: 'rgba(8,14,24,0.40)' },
      fibre: 0.26,
    });
    // Bright upper facet fold on sleeve
    sheet(g, [
      [-520, -255], [-162, -118], [-178, -48], [-540, -168],
    ], PAL.yellowHi, {
      seed: seed + 3, amp: 1.5, step: 24,
      shadow: { dx: 4, dy: 6, blur: 8, c: 'rgba(10,16,28,0.18)' },
      fibre: 0.25,
    });

    // 3. Turned-back yellow cuff lip
    sheet(g, [
      [-194, -124], [-134, -102], [-164, 24], [-224, 4],
    ], PAL.yellowMid, {
      seed: seed + 4, amp: 1.3, step: 16,
      shadow: { dx: 6, dy: 9, blur: 14, c: 'rgba(8,14,24,0.36)' },
      fibre: 0.25,
    });
    sheet(g, [
      [-164, -112], [-132, -100], [-162, 22], [-192, 12],
    ], PAL.yellowHi, {
      seed: seed + 5, amp: 1.1, step: 14,
      shadow: { dx: 4, dy: 6, blur: 9, c: 'rgba(8,14,24,0.24)' },
      fibre: 0.24,
    });

    // 4. Palm + wrist emerging from cuff
    sheet(g, [
      [-156, -86], [-64, -68], [-38, -28], [-54, 20], [-152, 12],
    ], PAL.skin, {
      seed: seed + 6, amp: 1.2, step: 16,
      shadow: { dx: 6, dy: 8, blur: 13, c: 'rgba(8,14,24,0.34)' },
      fibre: 0.24,
    });

    // 5. Simple layered papercut fingers curling gently toward fingertip grip (0, 0)
    const fSpread = op * 0.24;
    // Lower/middle curled fingers
    g.save();
    g.translate(-52, -18);
    g.rotate(0.14 - fSpread * 0.6);
    sheet(g, [
      [-8, -14], [48, -12], [62, 2], [46, 18], [-10, 18],
    ], PAL.skinShade, {
      seed: seed + 7, amp: 1.0, step: 14,
      shadow: { dx: 4, dy: 6, blur: 9, c: 'rgba(8,14,24,0.28)' },
      fibre: 0.22,
    });
    g.restore();

    // Index finger reaching cleanly to (0, 0) grip point
    g.save();
    g.translate(-68, -48);
    g.rotate(0.46 - fSpread);
    sheet(g, [
      [-10, -16], [62, -10], [82, 4], [74, 22], [-6, 18],
    ], PAL.skinHi, {
      seed: seed + 8, amp: 1.0, step: 14,
      shadow: { dx: 4, dy: 7, blur: 10, c: 'rgba(8,14,24,0.28)' },
      fibre: 0.22,
    });
    g.restore();

    g.restore();
  }

  // Blurred rainy street backdrop for close inserts (S2, S4, S6) — 20-30px blur via FK.blurred
  function blurredStreetBg(g, t, o = {}) {
    const {
      blur = 24,
      kerbY = 740,
      gutterH = 260,
      seed = 420,
      shiftX = 0,
    } = o;
    // Solid slate/water backing prevents any transparent edge bleed under blur filter
    g.save();
    g.fillStyle = PAL.sky[0];
    g.fillRect(-40, -40, FK.W + 80, kerbY + 60);
    g.fillStyle = PAL.water[0];
    g.fillRect(-40, kerbY, FK.W + 80, FK.H - kerbY + 80);
    g.restore();

    FK.blurred(g, blur, bg => {
      bg.save();
      bg.translate(shiftX, 0);
      sky(bg, t, { x0: -200, x1: 1400, horizonY: kerbY - 120 });
      rooftops(bg, -200, 1400, kerbY - 150, seed + 10);
      houses(bg, -240, 1500, kerbY + 20, seed + 20, { warmWindows: true, scaleH: 0.85, litChance: 0.28 });
      kerbAndGutter(bg, -200, 1400, kerbY, gutterH, t, { sidewalkH: 130, roadH: 480, flowSpeed: 165, seed: seed + 30 });
      rain(bg, t, { n: 45, rect: [-120, -80, 1320, 1500], speed: 1120, alpha: 0.34, len: [36, 72], w: [2.6, 4.2], seed: seed + 40 });
      bg.restore();
    });
  }

  // Top-left counter icons: 3 tiny paper boats (>= 64 px wide at 1080), tipping & greying when sunk
  function counter(g, o = {}) {
    const { sunk = [0, 0, 0], alpha = 1, x = 84, y = 78, gap = 92 } = o;
    if (alpha <= 0.01) return;
    const kinds = ['news', 'blue', 'yellow'];
    g.save();
    g.globalAlpha = alpha;
    for (let i = 0; i < 3; i++) {
      const sk = FK.clamp(sunk[i] || 0);
      const cx = x + i * gap;
      const cy = y + sk * 8;
      // Scale 0.34 => hull width ~216 * 0.34 = 73 px (>= 56 px requirement!)
      g.save();
      g.translate(cx, cy);
      g.rotate(sk * 0.52);
      boat(g, 0, 0, {
        kind: kinds[i],
        s: 0.34,
        t: 0,
        sink: 0,
        wet: sk,
        showWake: false,
        seed: 980 + i * 7,
        shadow: { dx: 4, dy: 6, blur: 10, c: 'rgba(6,12,22,0.45)' },
      });
      g.restore();
    }
    g.restore();
  }

  // Subtle papercut diorama finish grade (keeps flat matte sheets crisp; gentle vignette)
  function grade(g, o = {}) {
    const { warm = false, vig = 0.26 } = o;
    if (warm) {
      FK.grade(g, [{ mode: 'soft-light', c: '#ffd998', a: 0.14 }]);
    } else {
      FK.grade(g, [{ mode: 'multiply', c: '#d8e4f0', a: 0.08 }]);
    }
    FK.vignette(g, vig, 0.58);
  }

  // Origami folding stages for close inserts S4 (blue) & S6 (yellow): 'sheet' | 'half' | 'triangle' | 'boat'
  function foldPaper(g, x, y, o = {}) {
    const {
      kind = 'blue',
      stage = 'sheet',
      s = 1,
      settle = 0,  // brief spring settle delta (-0.08..+0.08) right after a fold snap
      rot = 0,
      seed = 760,
    } = o;
    const cols = kind === 'yellow' ? PAL.boatYellow : kind === 'news' ? PAL.boatNews : PAL.boatBlue;
    const [cLight, cMid, cDark] = cols;
    const sh = { dx: 8, dy: 14, blur: 18, c: 'rgba(10,18,30,0.38)' };
    const shSoft = { dx: 4, dy: 7, blur: 11, c: 'rgba(10,18,30,0.26)' };

    g.save();
    g.translate(x, y);
    g.rotate(rot);
    g.scale(s * (1 + settle * 0.65), s * (1 - settle * 0.55));

    if (stage === 'sheet') {
      // Crisp rectangular cut-paper sheet with gentle center crease facets
      sheet(g, [[-188, -134], [2, -134], [0, 134], [-188, 134]], cLight, {
        seed: seed + 1, amp: 1.5, step: 22, shadow: sh, fibre: 0.28,
      });
      sheet(g, [[0, -134], [188, -134], [188, 134], [-2, 134]], cMid, {
        seed: seed + 2, amp: 1.5, step: 22, shadow: shSoft, fibre: 0.28,
      });
      // Slight folded top-right dog-ear tab hint showing crisp paper thickness
      sheet(g, [[122, -134], [188, -134], [188, -72]], cDark, {
        seed: seed + 3, amp: 0.9, step: 14, shadow: null, fibre: 0.22,
      });
      sheet(g, [[122, -134], [188, -72], [126, -70]], cLight, {
        seed: seed + 4, amp: 1.0, step: 14,
        shadow: { dx: -4, dy: 6, blur: 10, c: 'rgba(10,18,30,0.30)' },
        fibre: 0.26,
      });
    } else if (stage === 'half') {
      // Horizontally folded double-ply paper rectangle
      sheet(g, [[-194, -68], [194, -68], [198, 92], [-198, 92]], cDark, {
        seed: seed + 11, amp: 1.4, step: 22, shadow: sh, fibre: 0.26,
      });
      sheet(g, [[-190, -82], [2, -82], [0, 76], [-192, 76]], cLight, {
        seed: seed + 12, amp: 1.4, step: 22, shadow: shSoft, fibre: 0.28,
      });
      sheet(g, [[0, -82], [190, -82], [192, 76], [-2, 76]], cMid, {
        seed: seed + 13, amp: 1.4, step: 22, shadow: shSoft, fibre: 0.28,
      });
    } else if (stage === 'triangle') {
      // Classic origami boat triangle: tall crisp two-facet peak + slim upturned folded lower brim
      // Back brim shadow lip
      sheet(g, [[-194, 58], [194, 58], [182, 102], [-182, 102]], cDark, {
        seed: seed + 21, amp: 1.4, step: 20, shadow: sh, fibre: 0.26,
      });
      // Left sunlit triangle facet (tall, sharp origami peak)
      sheet(g, [[0, -188], [2, 62], [-164, 62]], cLight, {
        seed: seed + 22, amp: 1.5, step: 20, shadow: sh, fibre: 0.28,
      });
      // Right mid-tone triangle facet
      sheet(g, [[0, -188], [164, 62], [-2, 62]], cMid, {
        seed: seed + 23, amp: 1.5, step: 20, shadow: shSoft, fibre: 0.28,
      });
      // Subtle folded-corner inner crease triangle hint at base center
      sheet(g, [[0, -42], [44, 58], [-44, 58]], cDark, {
        seed: seed + 26, amp: 0.8, step: 14, shadow: null, fibre: 0.20, alpha: 0.22,
      });
      // Slim upturned front brim folded up over the triangle base
      sheet(g, [[-190, 52], [2, 58], [0, 96], [-182, 92]], cLight, {
        seed: seed + 24, amp: 1.3, step: 18,
        shadow: { dx: 0, dy: -6, blur: 12, c: 'rgba(10,18,30,0.32)' },
        fibre: 0.28,
      });
      sheet(g, [[0, 58], [190, 52], [182, 92], [-2, 96]], cMid, {
        seed: seed + 25, amp: 1.3, step: 18,
        shadow: { dx: 0, dy: -6, blur: 12, c: 'rgba(10,18,30,0.28)' },
        fibre: 0.28,
      });
    } else {
      // Finished origami paper boat — exact match to P.boat() used across the film
      boat(g, 0, 38, {
        kind,
        s: 1.82,
        t: 0,
        sink: 0,
        wet: 0,
        showWake: false,
        seed,
        shadow: sh,
      });
    }

    g.restore();
  }

  // Far-off cut-paper gull silhouette (S9 warm gold canal): always keeps graceful arched-M gull wings
  function gull(g, x, y, t, o = {}) {
    const {
      s = 1,
      wingPhase = 0,
      bank = -0.08,
      col = '#7a5232',
      colHi = '#9c6e46',
      alpha = 0.92,
      seed = 990,
    } = o;
    const flap = Math.sin(t * 2.2 + wingPhase);
    const midY = -20 + flap * 5;
    const tipY = -12 + flap * 11;

    g.save();
    g.globalAlpha *= alpha;
    g.translate(x, y);
    g.rotate(bank + flap * 0.03);
    g.scale(s, s);

    // Rear swept-arch wing
    sheet(g, [
      [-4, 2], [-28, midY - 4], [-70, tipY + 6], [-34, midY + 9], [4, 7],
    ], col, {
      seed: seed + 1, amp: 0.8, step: 14,
      shadow: { dx: 3, dy: 5, blur: 8, c: 'rgba(65,38,18,0.22)' },
      fibre: 0.16,
    });
    // Sleek body wedge
    sheet(g, [
      [-22, 4], [-2, -3], [20, 0], [30, 5], [6, 10], [-16, 9],
    ], col, {
      seed: seed + 2, amp: 0.6, step: 12,
      shadow: null,
      fibre: 0.14,
    });
    // Near sunlit swept-arch wing
    sheet(g, [
      [-2, 3], [28, midY - 6], [74, tipY], [36, midY + 10], [4, 8],
    ], colHi, {
      seed: seed + 3, amp: 0.8, step: 14,
      shadow: { dx: 3, dy: 6, blur: 9, c: 'rgba(65,38,18,0.24)' },
      fibre: 0.18,
    });

    g.restore();
  }

  // Layered wide cut-paper canal water (cool rain canal in S8 or calm gold canal in S9)
  function canalWater(g, x0, x1, y0, h, t, o = {}) {
    const {
      warm = false,
      flowSpeed = 24,
      seed = 580,
      sunX = null,
    } = o;
    const cols = warm ? PAL.goldWater : PAL.water;

    // Base water sheet
    sheet(g, rectPoly(x0, y0, x1 - x0, h), cols[0], {
      seed: seed + 1, amp: 0, shadow: null, fibre: 0.24,
    });

    // Horizontal cut-paper water bands with gentle depth drop shadows
    const bands = [
      { fy: 0.08, col: cols[1], sp: 0.55, amp: 6, sd: 11 },
      { fy: 0.24, col: cols[2], sp: 0.85, amp: 7, sd: 12 },
      { fy: 0.44, col: cols[1], sp: 0.70, amp: 8, sd: 13 },
      { fy: 0.66, col: cols[2], sp: 1.00, amp: 7, sd: 14 },
      { fy: 0.84, col: cols[3], sp: 0.80, amp: 6, sd: 15 },
    ];
    g.save();
    g.beginPath();
    g.rect(x0, y0, x1 - x0, h);
    g.clip();
    for (const b of bands) {
      const by = y0 + h * b.fy;
      const pts = [];
      const phase = t * flowSpeed * b.sp;
      for (let x = x0 - 40; x <= x1 + 40; x += 52) {
        const wy = by + b.amp * FK.noise((x - phase) * 0.0045, b.sd * 0.7, seed + b.sd);
        pts.push([x, wy]);
      }
      pts.push([x1 + 40, y0 + h + 40], [x0 - 40, y0 + h + 40]);
      sheet(g, pts, b.col, {
        seed: seed + b.sd,
        amp: 0,
        shadow: { dx: 0, dy: 5, blur: 12, c: warm ? 'rgba(95,55,18,0.20)' : 'rgba(10,22,34,0.22)' },
        fibre: 0.20,
      });
    }

    // Calm flat cut-paper surface sheen strips (sunlit path in S9 or soft cool glints in S8)
    const nStrips = warm ? 24 : 22;
    const span = x1 - x0 + 260;
    for (let i = 0; i < nStrips; i++) {
      const h1 = FK.hash(i, seed + 41);
      const h2 = FK.hash(i, seed + 42);
      const h3 = FK.hash(i, seed + 43);
      const sy = y0 + 22 + h2 * (h - 54);
      const depthK = FK.clamp((sy - y0) / h);
      let sx;
      if (warm && sunX != null) {
        const spread = 140 + depthK * 360;
        sx = sunX + (h1 - 0.5) * 2 * spread + Math.sin(t * 0.9 + i * 1.7) * 8;
      } else {
        sx = x0 - 130 + (((h1 * span + t * flowSpeed * (0.7 + h3 * 0.5)) % span) + span) % span;
      }
      const sw = (warm ? 55 + 145 * depthK : 48 + 92 * h3) * (0.65 + 0.5 * h3);
      const sh = 3.5 + depthK * 5.5;
      g.save();
      g.globalAlpha = warm ? (0.28 + 0.34 * h3) : (0.30 + 0.24 * h3);
      g.fillStyle = warm ? (i % 3 === 0 ? '#fff4cf' : '#fae09e') : PAL.waterFoam[i % 2];
      g.beginPath();
      g.moveTo(sx - sw * 0.5, sy);
      g.lineTo(sx + sw * 0.38, sy - sh * 0.3);
      g.lineTo(sx + sw * 0.5, sy + sh * 0.35);
      g.lineTo(sx - sw * 0.38, sy + sh);
      g.closePath();
      g.fill();
      g.restore();
    }
    g.restore();
  }

  window.PAPER = {
    PAL,
    jitter,
    polyPath,
    rectPoly,
    arcPoly,
    sheet,
    tornStrip,
    sky,
    rooftops,
    houses,
    kerbAndGutter,
    rain,
    rainRings,
    kerbDrips,
    mixHex,
    boat,
    boots,
    umbrella,
    bike,
    splash,
    canopyPatter,
    hand,
    blurredStreetBg,
    counter,
    grade,
    foldPaper,
    gull,
    canalWater,
  };
})();
