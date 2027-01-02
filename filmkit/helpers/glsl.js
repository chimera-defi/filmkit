// filmkit helper (opt-in: "glsl"): FK.glsl(url) -> {draw(g, t, o)}. Runs a standalone WebGL2 fragment shader (for example
// a study copied in by `filmkit glsl add`) in an offscreen canvas and draws the result into the 2D frame.
// The shader gets uResolution (buffer px) and uTime (o.time, default the film time t), plus any extra uniform in o.u
// ({uOpen: 0.5, uLightMask: 7, uEye: [x, y, z]}). Uniforms the shader does not declare are skipped. Pure in t.
// A compile or link error throws with the GL log, so a bad shader fails the render instead of leaving a black frame.
(() => {
  const FK = window.FK;
  const VS = '#version 300 es\nvoid main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(p,0.,1.);}';
  const read = url => { // sync: shot scripts call FK.glsl at load time, after FK.wait has already been awaited
    if (typeof url !== 'string' || !url) throw new Error('glsl: shader path must be a non-empty string');
    const p = url.replace(/^\/+/, '');
    let segs; try { segs = p.split('/').map(decodeURIComponent); } catch { segs = null; }
    if (!segs || segs.some(s => s === '..' || /[\\/\x00-\x1f\x7f]/.test(s))) throw new Error(`glsl: invalid shader path: ${url}`);
    const x = new XMLHttpRequest(); x.open('GET', '/' + p, false); x.send();
    if (x.status !== 200) throw new Error(`glsl: ${url} not found (${x.status})`);
    return x.responseText;
  };
  const compile = (gl, type, src, url) => {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(s); gl.deleteShader(s);
      throw new Error(`glsl: ${url} does not compile:\n${log}`);
    }
    return s;
  };
  const set = (gl, loc, info, v) => { // value by the declared type; arrays for vectors
    const a = [].concat(v), t = info.type;
    if (t === gl.FLOAT) gl.uniform1f(loc, a[0]);
    else if (t === gl.FLOAT_VEC2) gl.uniform2fv(loc, a);
    else if (t === gl.FLOAT_VEC3) gl.uniform3fv(loc, a);
    else if (t === gl.FLOAT_VEC4) gl.uniform4fv(loc, a);
    else if (t === gl.INT || t === gl.BOOL) gl.uniform1i(loc, a[0] | 0);
    else if (t === gl.INT_VEC2) gl.uniform2iv(loc, a.map(x => x | 0));
    else if (t === gl.INT_VEC3) gl.uniform3iv(loc, a.map(x => x | 0));
    else throw new Error(`glsl: uniform type ${t} not supported`);
  };
  const num = (v, d) => typeof v === 'number' && Number.isFinite(v) ? v : d, MAX_PX = 8192;
  FK.glsl = (url, src = read(url)) => { // compiles on first draw, so an error surfaces through the render call
    let cv, gl, U;
    const build = () => {
      cv = FK.mk(1, 1); const gl = cv.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false });
      if (!gl) throw new Error('glsl: no WebGL2 in this browser');
      const pr = gl.createProgram(); let vs, fs;
      try {
        vs = compile(gl, gl.VERTEX_SHADER, VS, 'vertex');
        fs = compile(gl, gl.FRAGMENT_SHADER, src, url);
      } catch (e) {
        if (vs) gl.deleteShader(vs); if (fs) gl.deleteShader(fs); gl.deleteProgram(pr);
        throw e;
      }
      gl.attachShader(pr, vs); gl.attachShader(pr, fs); gl.linkProgram(pr);
      gl.deleteShader(vs); gl.deleteShader(fs); // the linked program keeps what it needs
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) {
        const log = gl.getProgramInfoLog(pr); gl.deleteProgram(pr);
        throw new Error(`glsl: ${url} does not link:\n${log}`);
      }
      U = Object.create(null);
      for (let i = 0, n = gl.getProgramParameter(pr, gl.ACTIVE_UNIFORMS); i < n; i++) {
        const info = gl.getActiveUniform(pr, i), name = info.name.replace(/\[0\]$/, '');
        U[name] = { info, loc: gl.getUniformLocation(pr, name) };
      }
      gl.useProgram(pr); gl.bindVertexArray(gl.createVertexArray());
      return gl; // assigned only after a clean build, so a retried draw rebuilds and throws again
    };
    return {
      // o: {x, y, w, h} in the frame's logical px (default full frame); res: shader buffer scale (0.5 = half res,
      // cheaper on a software GPU); time: uTime override; u: extra uniforms; alpha: draw opacity
      draw(g, t, o = {}) {
        o = o && typeof o === 'object' ? o : {};
        if (!gl) gl = build();
        const w = num(o.w, FK.W), h = num(o.h, FK.H), res = num(o.res, 1), k = (res > 0 ? res : 1) * (FK.scale || 1);
        const clampPx = v => Math.min(MAX_PX, Math.max(1, Math.round(v)));
        const bw = clampPx(w * k), bh = clampPx(h * k);
        if (cv.width !== bw || cv.height !== bh) { cv.width = bw; cv.height = bh; }
        gl.viewport(0, 0, bw, bh);
        const all = { uResolution: [bw, bh], uTime: num(o.time, num(t, 0)), ...(o.u && typeof o.u === 'object' ? o.u : {}) };
        for (const [name, v] of Object.entries(all)) if (U[name]) set(gl, U[name].loc, U[name].info, v);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
        g.save(); if (o.alpha != null) g.globalAlpha *= num(o.alpha, 1);
        g.drawImage(cv, num(o.x, 0), num(o.y, 0), w, h); g.restore();
      },
    };
  };
})();
