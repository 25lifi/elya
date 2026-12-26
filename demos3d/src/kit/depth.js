// Élya realism kit — real photography shown in depth.
// Every photo comes with a depth map (tools/depth.py). The shader moves the camera inside the photo (parallax),
// pulls focus between near and far, and passes a soft light over the subject, so a still picture behaves like a
// filmed product shot. One full-screen quad, no 3D engine: light enough for phones.
const VS = `#version 300 es
in vec2 p; out vec2 uv; void main(){ uv = p * .5 + .5; gl_Position = vec4(p, 0., 1.); }`;
const FS = `#version 300 es
precision highp float;
in vec2 uv; out vec4 o;
uniform sampler2D tA, dA, tB, dB;
uniform vec4 rA, rB;            // photo rect on screen: centre xy, half size xy (screen units, y up)
uniform vec2 fA, fB;            // edge feather (x, y) as a share of the rect
uniform vec3 bg;
uniform vec2 tilt, light, res;
uniform float mixv, zoomA, zoomB, focus, blur, lightAmt, time, steam, expo, grain, vig, dim;
float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * noise(p); p *= 2.03; a *= .5; } return s; }
vec4 shot(sampler2D t, sampler2D d, vec4 r, vec2 fe, float z){
  vec2 q = (uv - r.xy) / (r.zw * 2. * z) + .5;              // photo coordinates, y up
  q.y = 1. - q.y;
  float dp = texture(d, q).r; vec2 off = tilt * (dp - focus);
  dp = texture(d, q - off).r; off = tilt * (dp - focus);
  dp = texture(d, q - off).r; off = tilt * (dp - focus);     // settle the parallax in three steps
  vec2 s = q - off; float ds = texture(d, s).r;
  float coc = abs(ds - focus) * blur;
  vec3 c = texture(t, s, coc).rgb;
  // light that travels over the subject: normals from the depth map
  vec2 e = vec2(1.6) / vec2(textureSize(d, 0));
  float dx = texture(d, s + vec2(e.x, 0)).r - texture(d, s - vec2(e.x, 0)).r, dy = texture(d, s + vec2(0, e.y)).r - texture(d, s - vec2(0, e.y)).r;
  vec3 n = normalize(vec3(-dx * 9., dy * 9., 1.));
  vec3 L = normalize(vec3(light - (vec2(s.x, 1. - s.y) - .5) * 2., .55));
  float df = max(dot(n, L), 0.), sp = pow(max(dot(reflect(-L, n), vec3(0, 0, 1)), 0.), 22.);
  float m = smoothstep(.12, .55, ds) * lightAmt, lum = dot(c, vec3(.299, .587, .114));
  c *= mix(1., .72 + .56 * df, m);
  c += sp * m * vec3(1., .84, .62) * (.25 + lum) * .55;
  float a = smoothstep(0., fe.x, s.x) * smoothstep(0., fe.x, 1. - s.x) * smoothstep(0., fe.y, s.y) * smoothstep(0., fe.y, 1. - s.y);
  a *= step(0., s.x) * step(s.x, 1.) * step(0., s.y) * step(s.y, 1.);
  return vec4(c, a);
}
void main(){
  vec4 A = shot(tA, dA, rA, fA, zoomA), B = shot(tB, dB, rB, fB, zoomB);
  vec3 ca = mix(bg, A.rgb, A.a), cb = mix(bg, B.rgb, B.a);
  float w = smoothstep(0., 1., clamp(mixv * 1.25 - (1. - uv.y) * .25, 0., 1.));     // the new shot arrives from the top down
  vec3 c = mix(ca, cb, w);
  if (steam > 0.) {      // warm air above the food: only inside the shot, never a cloud on the empty page
    vec2 sp = vec2(uv.x * 3.4, uv.y * 2.4 - time * .1); float f = fbm(sp + fbm(sp * 1.7 + time * .05));
    float ry = clamp((uv.y - (rB.y - rB.w)) / (rB.w * 2.), 0., 1.), rx = abs(uv.x - rB.x) / max(rB.z, .001);
    c += vec3(1., .93, .84) * smoothstep(.5, 1., f) * steam * .5 * smoothstep(.38, .7, ry) * (1. - smoothstep(.78, .98, ry)) * (1. - smoothstep(.25, .8, rx)) * mix(A.a, B.a, w); }
  c *= expo;
  vec2 v = uv - .5; c *= 1. - vig * dot(v, v) * 1.6;
  c += (hash(uv * res + fract(time) * 71.) - .5) * grain;
  o = vec4(mix(bg, c, dim), 1.);
}`;

export function createDepthStage(canvas, {bg = [0.04, 0.035, 0.03], maxDpr = 1.6} = {}) {
  const gl = canvas.getContext('webgl2', {antialias: false, alpha: false, powerPreference: 'high-performance'});
  if (!gl) return null;
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
  const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr));
  gl.useProgram(pr);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const U = {}; const u = (n) => U[n] || (U[n] = gl.getUniformLocation(pr, n));
  const aniso = gl.getExtension('EXT_texture_filter_anisotropic');
  const tex = (img, mip) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    if (mip) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 4); }
    else gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    return t; };
  const image = (src) => new Promise((ok, no) => { const i = new Image(); i.decoding = 'async'; i.onload = () => ok(i); i.onerror = no; i.src = src; });
  const shots = {};
  const st = {a: null, b: null, mix: 1, tilt: [0, 0], light: [0.4, 0.6], zoomA: 1, zoomB: 1, focus: 0.6, blur: 0, lightAmt: 0, steam: 0, expo: 1, grain: 0.035, vig: 0.9, dim: 1, time: 0,
    rA: [0.5, 0.5, 0.5, 0.5], rB: [0.5, 0.5, 0.5, 0.5], fA: [0.1, 0.1], fB: [0.1, 0.1]};
  let W = 0, H = 0;
  const api = {
    gl, st, shots,
    async load(key, photo, depth) { if (shots[key]) return shots[key]; const [p, d] = await Promise.all([image(photo), image(depth)]);
      shots[key] = {t: tex(p, true), d: tex(d, false), ar: p.naturalWidth / p.naturalHeight}; return shots[key]; },
    has: (k) => !!shots[k],
    resize() { const dpr = Math.min(maxDpr, devicePixelRatio || 1), w = Math.round(canvas.clientWidth * dpr), h = Math.round(canvas.clientHeight * dpr);
      if (w !== W || h !== H) { W = canvas.width = w; H = canvas.height = h; gl.viewport(0, 0, W, H); } return W / Math.max(1, H); },
    // where a photo sits on screen: centre (cx, cy from the top), height as a share of the screen height
    rect(key, {cx = 0.5, cy = 0.5, h = 1}) { const s = shots[key], va = W / Math.max(1, H); return [cx, 1 - cy, (h * s.ar / va) / 2, h / 2]; },
    draw() {
      const A = shots[st.a] || shots[st.b], B = shots[st.b] || A; if (!A) return;
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, A.t); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, A.d);
      gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, B.t); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, B.d);
      gl.uniform1i(u('tA'), 0); gl.uniform1i(u('dA'), 1); gl.uniform1i(u('tB'), 2); gl.uniform1i(u('dB'), 3);
      gl.uniform4fv(u('rA'), st.rA); gl.uniform4fv(u('rB'), st.rB); gl.uniform2fv(u('fA'), st.fA); gl.uniform2fv(u('fB'), st.fB);
      gl.uniform3fv(u('bg'), bg); gl.uniform2fv(u('tilt'), st.tilt); gl.uniform2fv(u('light'), st.light); gl.uniform2f(u('res'), W, H);
      for (const k of ['mixv', 'zoomA', 'zoomB', 'focus', 'blur', 'lightAmt', 'time', 'steam', 'expo', 'grain', 'vig', 'dim']) gl.uniform1f(u(k), k === 'mixv' ? st.mix : st[k]);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
  };
  return api;
}
