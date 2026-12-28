// «أوضح؟»: an eye test. A letter board out of focus, a lens wheel that clicks «كذا أوضح؟ ولا كذا؟», and then the picture opens, sharp.
// Every picture is a stack of real lens blurs (prep.py); depth decides which one is seen, so focus can travel from a product to a page like in a camera.
import * as THREE from 'three';
const T = window.T = { ask: .12, k1: 1.00, k2: 1.52, k3: 1.96, read: 2.42, msg: 3.02, seen: 3.95, q1: 4.95, q2: 5.72, r1: 6.36, r2: 6.62, r3: 6.84, r4: 7.02, r5: 7.17, r6: 7.30, snap: 7.62, what: 8.02, rack: 8.52, b2: 9.24, tap: 10.02, b3: 10.70, out: 12.04, logo: 12.52, end: 14.6 };
const V2 = THREE.Vector2, V3 = THREE.Vector3, V4 = THREE.Vector4, D = 6, HH = 1920 / 1080, osc = (u, f, d) => u <= 0 ? 1 : Math.exp(-d * u) * Math.cos(2 * Math.PI * f * u), g1 = (d, w) => Math.exp(-((d / w) ** 2));

const pr = window.PR || 1, W = Math.round(1080 * pr), H = Math.round(1920 * pr);
const ren = new THREE.WebGLRenderer({ canvas: $('#gl'), antialias: false, preserveDrawingBuffer: true }); ren.setPixelRatio(1); ren.setSize(W, H, false); ren.outputColorSpace = THREE.LinearSRGBColorSpace; ren.autoClear = true;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(2 * Math.atan(HH / D) * 180 / Math.PI, 1080 / 1920, .1, 60), rt = new THREE.WebGLRenderTarget(W, H, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, samples: 0 });

/* a picture with its own focus: L = blur of the lens + distance from the plane that is sharp */
const FOC = { value: D }, AP = { value: 0 }, BASE = { value: 0 }, tex = {};
const load = (u) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new THREE.Texture(i); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = i.width > 1600; t.minFilter = t.generateMipmaps ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = u; });
const FS = `precision highp float; varying vec2 vU; varying float vZ; uniform sampler2D a,b,c,d,e; uniform float foc,ap,base,add,op,gain,desat; uniform vec4 tap;
vec4 one(sampler2D s, vec2 u){ return vec4(texture2D(s, vec2(u.x*.5, u.y)).rgb, texture2D(s, vec2(u.x*.5+.5, u.y)).g); }
void main(){ vec2 u = clamp(vU, vec2(.004), vec2(.996)); float L = clamp(base + add + ap*abs(vZ - foc), 0., 4.); vec4 k;
  if (L < 1.) k = mix(one(a,u), one(b,u), smoothstep(0.,1.,L)); else if (L < 2.) k = mix(one(b,u), one(c,u), L-1.); else if (L < 3.) k = mix(one(c,u), one(d,u), L-2.); else k = mix(one(d,u), one(e,u), L-3.);
  if (tap.w > 0.){ vec2 q = (vU - tap.xy)*vec2(1., tap.z); float r = length(q); k.rgb += k.a*(vec3(1.,.93,.86)*.75*exp(-pow((r - .05 - tap.w*.34)/(.010 + tap.w*.03), 2.))*(1.-tap.w) + vec3(1.,.8,.6)*.35*exp(-r*r*260.)*(1.-tap.w)); }
  k.rgb = mix(k.rgb, vec3(dot(k.rgb, vec3(.3,.59,.11))), desat); gl_FragColor = vec4(k.rgb*gain, k.a)*op; }`;
const VS = 'varying vec2 vU; varying float vZ; void main(){ vU = uv; vec4 m = modelViewMatrix*vec4(position,1.); vZ = -m.z; gl_Position = projectionMatrix*m; }';
const pic = (n, wide) => { const I = IMG[n], s = wide / I.w, m = new THREE.Mesh(new THREE.PlaneGeometry((I.w + 2 * I.pad) * s, (I.h + 2 * I.pad) * s), new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
  uniforms: { ...Object.fromEntries('abcde'.split('').map((k, i) => [k, { value: tex[n][i] }])), foc: FOC, ap: AP, base: BASE, add: { value: 0 }, op: { value: 1 }, gain: { value: 1 }, desat: { value: 0 }, tap: { value: new V4(0, 0, 1, 0) } } })); m.h = I.h * s; m.u = m.material.uniforms; scene.add(m); return m; };
/* where a point of the picture (0..1 from its top left corner) stands on its plane */
const at = (n, m, x, y, wide) => { const I = IMG[n], s = wide / I.w; return [(x - .5) * I.w * s, (.5 - y) * I.h * s]; };

/* discs of light: the same focus that blurs the pictures opens and closes them */
const discs = (n, seed, cols, spread, zs) => { const r = rng(seed), g = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(2, 2)), p = new Float32Array(n * 4), c = new Float32Array(n * 4); for (let i = 0; i < n; i++) { p.set([(r() - .5) * 2 * spread[0], (r() - .5) * 2 * spread[1], zs[0] + r() * (zs[1] - zs[0]), .6 + r() * .8], i * 4); const k = new THREE.Color(cols[(r() * cols.length) | 0]); k.convertLinearToSRGB(); c.set([k.r, k.g, k.b, r()], i * 4); }
  g.setAttribute('p', new THREE.InstancedBufferAttribute(p, 4)); g.setAttribute('c', new THREE.InstancedBufferAttribute(c, 4)); g.instanceCount = n;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { size: { value: .2 }, op: { value: 0 }, t: { value: 0 }, push: { value: 1 } },
    vertexShader: 'attribute vec4 p,c; uniform float size,t,push; varying vec2 q; varying vec4 k; varying float s; void main(){ q = position.xy; k = c; s = max(.012, size*p.w); vec3 w = vec3(p.xy*push, p.z); w.x += .10*sin(t*.9 + c.a*40.); w.y += t*.10*(c.a - .3); gl_Position = projectionMatrix*modelViewMatrix*vec4(w + vec3(position.xy*s, 0.), 1.); }',
    fragmentShader: 'varying vec2 q; varying vec4 k; varying float s; uniform float op,t; void main(){ float r = length(q), e = .012/s + .02; float d = smoothstep(1., 1. - e*2., r); float rim = smoothstep(.72, .97, r)*d; float tw = .65 + .35*sin(t*3. + k.a*50.); gl_FragColor = vec4(k.rgb*(d*.55 + rim*.40)*op*tw*(.35 + .65*k.a), 0.); }' })); m.frustumCulled = false; scene.add(m); m.u = m.material.uniforms; return m; };

/* ── the instrument: a round window in black metal, a dial that turns, a wheel of lenses behind it ── */
const dial = () => { const c = document.createElement('canvas'); c.width = 4096; c.height = 192; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 4096, 192); const N = 24; for (let i = 0; i < N * 10; i++) { const X = (i + .5) / (N * 10) * 4096, big = i % 10 === 5, mid = i % 5 === 0; x.fillStyle = big ? '#fff' : '#9a9a9a'; x.fillRect(X - (big ? 3.5 : 2), 192 - (big ? 62 : mid ? 40 : 28), big ? 7 : 4, big ? 62 : mid ? 40 : 28); }
  x.font = '600 74px Alexandria'; x.textAlign = 'center'; x.textBaseline = 'middle'; for (let i = 0; i < N; i++) { const v = ((i - 12) * .25), X = (i + .55) / N * 4096; x.fillStyle = v === 0 ? '#ffd38a' : v < 0 ? '#ff6a5c' : '#fff'; x.fillText(Math.abs(v).toFixed(2), X, 66); } const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return t; };
const post = new THREE.ShaderMaterial({ depthTest: false, uniforms: { s: { value: rt.texture }, dl: { value: null }, C: { value: new V2(0, -.13) }, R: { value: .86 }, rot: { value: 0 }, ph: { value: 0 }, ca: { value: .01 }, gh: { value: new V2() }, bar: { value: .08 }, amb: { value: new V3(1, .9, .7) }, on: { value: 1 }, gl: { value: 0 }, fl: { value: 0 }, dim: { value: 1 } },
  vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }',
  fragmentShader: `precision highp float; varying vec2 v; uniform sampler2D s, dl; uniform vec2 C, gh; uniform float R, rot, ph, ca, bar, on, gl, fl, dim; uniform vec3 amb;
const float A = ${HH.toFixed(6)}; const float TAU = 6.2831853;
vec3 pick(vec2 p){ return texture2D(s, vec2(p.x*.5 + .5, p.y/A*.5 + .5)).rgb; }
vec3 lens(vec2 p, vec2 o){ float r = length(p - o)/R, r2 = r*r; vec2 dir = (p - o)*(bar*r2*r2 - bar*.35); vec2 q = p + dir; vec2 k = (p - o)*ca*(.25 + r2);
  vec3 c = vec3(pick(q + k).r, pick(q).g, pick(q - k).b); if (dot(gh, gh) > 1e-6) c = c*.56 + .44*vec3(pick(q + gh + k).r, pick(q + gh).g, pick(q + gh - k).b); return c; }
float hi(float a, float t, float n){ return pow(max(cos(a - t), 0.), n); }
void main(){ vec2 p = (v*2. - 1.)*vec2(1., A); if (on < .5) { vec3 c = lens(p, vec2(0.)); gl_FragColor = vec4(c*dim + fl, 1.); return; }
  vec2 d = p - C; float r = length(d)/R, a = atan(d.y, d.x), px = 1.6/(540.*R); vec3 c = vec3(0.);
  float shine = .05 + 1.0*hi(a, 2.15, 26.) + .55*hi(a, -.75, 40.) + .30*hi(a, .55, 14.) + .28*hi(a, 3.75, 20.); vec3 cool = vec3(.80,.92,1.);
  if (r < 1.004) {                                   // the window: the wheel of lenses swings behind it
    vec2 P = vec2(0., -2.55*R); vec2 best = vec2(9.); float bd = 9.; for (int i = -1; i <= 1; i++) { float w = ph + float(i)*1.02; vec2 o = P + vec2(sin(w), cos(w))*2.55*R; float q = length(d - o)/R; if (q < bd) { bd = q; best = o; } }
    float in1 = smoothstep(1.0, 1.0 - px*2., bd); vec3 g = lens(p - best*.16, C + best*.84) + fl;
    float rr = bd; g *= 1. - .62*smoothstep(.80, 1.0, rr); float aa = atan(d.y - best.y, d.x - best.x);
    float cr1 = exp(-pow((length(d - best - vec2(-.30,.34)*R)/R - .50)/.018, 2.))*hi(aa, 2.4, 5.), cr2 = exp(-pow((length(d - best - vec2(.22,-.30)*R)/R - .60)/.026, 2.))*hi(aa, -.95, 6.);
    g += (vec3(.30,.85,.62)*cr1 + vec3(.62,.38,.95)*cr2)*.22 + vec3(.8,.95,1.)*.05*smoothstep(.55, 1., rr)*hi(aa, 2.2, 6.);
    vec3 metal = vec3(.018,.022,.026) + cool*.10*exp(-pow((bd - 1.03)/.016, 2.))*(.4 + 2.*hi(aa, 2.2, 3.)) + amb*.05*exp(-(bd - 1.)*9.); c = mix(metal, g, in1); c *= 1. - .55*smoothstep(.93, 1.004, r)*(1. - .5*in1); }
  if (r > 1.0 - px) { vec3 m; float e = px*1.5;
    if (r < 1.030) { float k = (r - 1.)/.030; m = cool*(.10 + shine*1.25)*(.35 + .65*sin(k*3.1416)) + amb*.55*(1. - k)*(.35 + .65*hi(a, -1.57, 1.)); }
    else if (r < 1.125) { float k = (r - 1.03)/.095, gr = .5 + .5*sin(k*TAU*7.); m = vec3(.012,.014,.017) + cool*gr*gr*(.02 + .20*shine) + amb*.16*pow(1. - k, 2.)*gr; }
    else if (r < 1.300) { float k = (r - 1.125)/.175; vec3 t = texture2D(dl, vec2(-(a/TAU) + rot, k)).rgb; m = vec3(.026,.030,.035) + cool*.075*shine + t*(.55 + .55*shine); m += cool*.30*shine*(exp(-pow(k/.03, 2.)) + exp(-pow((1. - k)/.03, 2.))); }
    else if (r < 1.330) { float k = (r - 1.3)/.03; m = cool*(.03 + .85*shine)*pow(sin(k*3.1416), 2.) + .008; }
    else if (r < 1.470) { float k = (r - 1.33)/.14, n = 130., u = (a + rot*TAU)*n, tz = sin(u), sl = cos(u); float up = smoothstep(-.35, .35, tz); m = vec3(.010) + cool*up*(.030 + .26*shine) + cool*max(sl, 0.)*up*.10*(.3 + hi(a, 1.9, 2.)); m *= smoothstep(0., .10, k)*smoothstep(1., .90, k); }
    else { float k = r - 1.47; m = cool*.42*shine*exp(-pow((k - .012)/.010, 2.)); float sh = smoothstep(.0, .20, k); m += (vec3(.021,.025,.029) + vec3(.05,.058,.064)*exp(-pow(length(p - vec2(-.7, 1.5))/.8, 2.)) + vec3(.030,.028,.024)*exp(-pow(length(p - vec2(.9,-1.6))/.7, 2.)))*sh; m += (fract(sin(dot(floor(p*540.), vec2(12.99,78.23)))*43758.5) - .5)*.006; }
    float tri = max(abs(d.x)/R*1.9 + (d.y/R - 1.305)*1.0, -(d.y/R - 1.305)); // the pointer at the top of the dial
    float py = d.y/R; if (py > 1.292 && py < 1.345 && abs(d.x)/R < (py - 1.292)*.72) m = vec3(1.,.74,.34);
    c = mix(c, m, smoothstep(1.0 - px, 1.0 + px, r)); }
  gl_FragColor = vec4(c*dim, 1.); }` });
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), post), qs = new THREE.Scene(), qc = new THREE.Camera(); quad.frustumCulled = false; qs.add(quad);

/* ── words ── */
const CAPS = [['ask', T.ask, T.k1 + .30, ['تقدر', '<b>تقرأ؟</b>']], ['msg', T.msg, T.seen - .06, ['موقعك…', '<b>مشوّش</b>']], ['seen', T.seen + .10, T.q1 - .06, ['كذا', 'يشوفك', '<b>زبونك</b>']], ['q1', T.q1 + .02, T.q2 - .05, ['كذا', '<b>أوضح؟</b>']], ['q2', T.q2 + .02, T.snap - .16, ['ولا', '<b>كذا؟</b>']],
  ['c1', T.what, T.b2 - .06, ['وش', 'تبيع؟', '<b>واضح</b>']], ['c2', T.b2 + .20, T.b3 - .06, ['وين', 'يضغط؟', '<b>واضح</b>']], ['c3', T.b3 + .20, T.out + .02, ['ليش', 'أنت؟', '<b>واضح</b>']]];
for (const [id, , , w] of CAPS) { const e = document.createElement('div'); e.className = 'ln cap'; e.id = id; put(e, w); $('#A').appendChild(e); } put($('#end'), ['إيليا', 'توضّح', '<b>الصورة</b>']);

/* ── which lens, which picture, how blurred ── [time, picture, blur at rest, ghost x, ghost y] */
const LENS = [[-1, 'chart', 2.75, 0, 0], [T.k1, 'chart', 2.15, .060, .022], [T.k2, 'chart', 2.65, -.03, .05], [T.k3, 'chart', 1.45, .030, -.016], [T.read, 'chart', 0, 0, 0], [T.seen, 'tpl', 1.42, .040, .018], [T.q1, 'salon', 1.85, .034, .012], [T.q2, 'travel', 1.75, -.030, .014],
  [T.r1, 'tpl', 2.0, .03, 0], [T.r2, 'build', 1.6, .02, .02], [T.r3, 'salon', 1.35, -.02, .01], [T.r4, 'tpl', 1.9, .03, 0], [T.r5, 'travel', 1.2, .02, 0], [T.r6, 'salon', 1.0, .012, 0]];
const SW = (i) => i > 8 ? .10 : .15;      // how long the wheel takes
const lensAt = (t) => { let i = 0; while (i < LENS.length - 1 && t >= LENS[i + 1][0] - SW(i + 1) * .5) i++; return i; };
const wheel = (t) => { for (let i = 1; i < LENS.length; i++) { const w = SW(i), a = LENS[i][0] - w * .5; if (t >= a && t < a + w) { const k = (t - a) / w; return -1.02 * (k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2); } } const i = lensAt(t); return i ? .022 * Math.sin((t - LENS[i][0]) * 60) * Math.exp(-(t - LENS[i][0]) * 16) : 0; };
const turn = (t) => { let r = -.42 * (1 - eo5(P(t, 0, .62))); LENS.forEach(([a], i) => { if (i) r += (i % 2 ? 1 : -.62) / 24 * 1.5 * back(P(t, a - .06, .20), 2.2); }); return r; };

let P3 = {}, chart, bok1, bok2, logo, page2, burger, page3, page4;
const only = (...m) => { for (const o of scene.children) o.visible = m.includes(o); };
const build = () => { chart = pic('chart', 1.30); logo = pic('logo', 1.62); for (const n of ['tpl', 'salon', 'travel', 'build']) P3[n] = pic(n, 1.86); page2 = pic('restaurant', 2.42); page3 = pic('travel', 2); page4 = pic('build', 2); burger = pic('burger', 2.05); post.uniforms.dl.value = dial();
  bok1 = discs(16, 77, ['#ffc070', '#ff8a4a', '#ffe0a8', '#8fd8c0'], [1.5, 2.3], [-1, 1.5]); bok2 = discs(46, 4711, ['#ff7a3c', '#ffc36b', '#ff5d6e', '#5fc4d8', '#c9a2ff', '#ffe9c0', '#ff9f43'], [1.5, 2.2], [-1.5, 1.2]); };

window.render = (t) => { const u = post.uniforms, inst = t < T.snap + .52, sx = Math.sin(t * 1.3) * .010 + Math.sin(t * 2.9) * .004, sy = Math.cos(t * 1.1) * .010; AP.value = 0; BASE.value = 0; FOC.value = D; cam.position.set(sx, sy, D); cam.rotation.set(0, 0, 0);
  u.on.value = inst ? 1 : 0; u.fl.value = 0; u.dim.value = 1; u.gh.value.set(0, 0); u.bar.value = .10; u.ca.value = .012;
  if (t < T.snap - .10) { const i = lensAt(t), [a, n, b, gx, gy] = LENS[i], v = t - a, hunt = i === 0 ? 1.25 * (1 - eo(P(t, .05, .55))) : i === 4 ? .9 * osc(v, 2.6, 5.5) : .55 * osc(v, 3.4, 8), L = cl(b + Math.max(-b, hunt) * (i === 4 ? 1 : 1), 0, 4), m = n === 'chart' ? chart : P3[n]; only(m, bok1);
    BASE.value = Math.abs(L); m.u.gain.value = n === 'chart' ? .97 : n === 'salon' ? .90 : 1; m.u.desat.value = n === 'tpl' ? .25 : 0; m.rotation.set(0, 0, .0); if (n === 'chart') { m.position.set(0, -.13 - .02, 0); m.scale.setScalar(1 + .035 * cl(v / 1.2)); } else { m.scale.setScalar(1 + .05 * cl(v)); m.position.set(0, -.13 + .74 - m.h / 2 * m.scale.x + (n === 'tpl' ? .02 : n === 'travel' ? .34 : n === 'build' ? .10 : .50), 0); }
    const g = i === 4 ? 0 : 1; u.gh.value.set(gx * g, gy * g); u.ca.value = .010 + .010 * L; bok1.u.op.value = n === 'chart' ? .10 : .16; bok1.u.size.value = .05 + .07 * L; bok1.u.t.value = t; bok1.position.set(0, 0, 0);
    u.amb.value.set(...(n === 'chart' ? [1, .86, .62] : n === 'tpl' ? [.75, .78, .82] : n === 'salon' ? [1, .80, .86] : n === 'travel' ? [.62, .78, .84] : [1, .55, .25])); }
  /* the instrument itself */
  const op = eo5(P(t, 0, .62)); let R = mix(2.5, .86, op) + (t > .5 ? .010 * osc(t - .5, 5, 7) * P(t, .5, .05) : 0), go = P(t, T.snap - .02, .5); for (const [a] of LENS.slice(1)) R *= 1 - .006 * g1(t - a - .04, .04); u.C.value.set(0, -.13 * op); u.ph.value = wheel(t); u.rot.value = turn(t) + (go > 0 ? .5 * ei(go) : 0);
  if (go > 0) { R = .86 + 5.2 * Math.pow(go, 2.1); u.C.value.y = -.13 * (1 - go); } u.R.value = R;
  if (t >= T.snap - .10 && t < T.snap) { only(bok1); bok1.u.op.value = 0; u.amb.value.set(.02, .02, .02); u.dim.value = .22 * (1 - P(t, T.snap - .10, .09)) + .02; }

  if (t >= T.snap && t < T.b2) { const v = t - T.snap, land = 1 - Math.exp(-7.5 * v) * Math.cos(9 * v), rk = eio(P(t, T.rack, .30)), lv = Math.pow(P(t, T.b2 - .20, .20), 1.6); only(page2, burger, bok1); AP.value = .98; const zb = 1.15; burger.position.set(.02 + .02 * Math.sin(v * 1.4) - .52 * rk, -.33 + .012 * Math.sin(v * 2.2) - 1.02 * rk, zb); burger.scale.setScalar(mix(1.55, .80, land) * (1 + .035 * v) * (1 - .06 * rk)); burger.rotation.set(0, -.10 + .10 * v, -.05 * (1 - land)); page2.position.set(0, .12 + .10 * rk - .05 * v, -1.9); page2.rotation.set(0, 0, 0); page2.scale.setScalar(1.02 + .03 * v);
    FOC.value = mix(D - zb, D + 1.9, rk) - lv * 3.4; BASE.value = Math.max(0, .9 * (1 - P(v, 0, .16))) + 2.5 * lv; page2.u.gain.value = mix(.62, .95, rk); burger.u.gain.value = 1.04; bok1.u.op.value = .5; bok1.u.size.value = .15 + .14 * lv; bok1.u.t.value = t; cam.position.x += lv * .5; u.amb.value.set(1, .7, .4); u.fl.value = .9 * Math.exp(-v * 11); u.bar.value = .10 * Math.exp(-v * 6); u.ca.value = .004 + .02 * Math.exp(-v * 6) + .012 * lv; }

  if (t >= T.b2 && t < T.b3) { const v = t - T.b2, inn = 1 - Math.pow(1 - P(v, 0, .42), 3), lv = Math.pow(P(t, T.b3 - .20, .20), 1.6), [bx, by] = at('travel', page3, .5, 662 / 766.7, 2), pr2 = g1(t - T.tap - .05, .07); only(page3, bok1); page3.rotation.set(-.62, .24, .05); page3.scale.setScalar(1.18 - .02 * pr2); const q = new V3(bx, by, 0).multiplyScalar(page3.scale.x).applyEuler(page3.rotation); page3.position.set(-q.x, -q.y - .58, -q.z + .35); AP.value = 1.75;
    FOC.value = D - .35 + 1.6 * (1 - inn) - lv * 1.5; BASE.value = 2.4 * (1 - inn) ** 1.5 + 2.6 * lv; page3.u.tap.value.set(.5 + bx / (2 * (1080 + 300) / 1080), 1 - (150 + (662 / 766.7) * IMG.travel.h) / (IMG.travel.h + 300), (IMG.travel.h + 300) / 1380, t > T.tap ? Math.max(.001, P(t, T.tap, .62)) % 1 : 0); page3.u.gain.value = 1;
    cam.position.set(sx + .55 * (1 - inn) - .06 * v + lv * .5, sy - .10 + .10 * v, D - .28 * v / 1.4 - .10 * pr2); cam.lookAt(0, -.05, 0); bok1.u.op.value = .42; bok1.u.size.value = .15 + .15 * Math.max(1 - inn, lv); bok1.u.t.value = t; u.ca.value = .004 + .014 * Math.max(1 - inn, lv); u.bar.value = 0; }

  if (t >= T.b3 && t < T.out) { const v = t - T.b3, inn = 1 - Math.pow(1 - P(v, 0, .42), 3), lv = Math.pow(P(t, T.out - .24, .24), 1.6), sweep = eio(P(v, .20, .72)), [hx, hy] = at('build', page4, .66, 575 / 766.7, 2); only(page4, bok1); page4.rotation.set(-.16, -.74 + .30 * sweep, -.03); page4.scale.setScalar(1.42 - .12 * sweep); const q = new V3(hx, hy, 0).multiplyScalar(page4.scale.x).applyEuler(page4.rotation); page4.position.set(-q.x + .04, -q.y - .02, -q.z + .2);
    AP.value = 2.1 - 1.2 * sweep; FOC.value = mix(D - 1.15, D - .2, sweep) + 1.2 * (1 - inn) - lv * 1.8; BASE.value = 2.2 * (1 - inn) ** 1.5 + 3.4 * lv; page4.u.gain.value = 1.05; cam.position.set(sx + .45 * (1 - inn) + lv * .2, sy, D - .12 * v); cam.lookAt(0, 0, 0); bok1.u.op.value = .5; bok1.u.size.value = .15 + .16 * Math.max(1 - inn, lv); bok1.u.t.value = t; u.ca.value = .004 + .014 * Math.max(1 - inn, lv); u.bar.value = 0; }

  if (t >= T.out) { const v = t - T.out, f = t - T.logo, foc = 1 - Math.pow(1 - P(t, T.logo - .20, .52), 3), hunt = t > T.logo + .32 ? 0 : 0; only(logo, bok2); logo.position.set(0, .29, 0); logo.scale.setScalar(1 + .02 * v); BASE.value = Math.max(0, 4 * (1 - foc)) + .55 * Math.max(0, -Math.sin((f - .30) * 14)) * Math.exp(-Math.max(0, f - .30) * 7) * (f > .30 ? 1 : 0); logo.u.op.value = P(t, T.logo - .30, .22); logo.u.gain.value = 1.02 + .25 * Math.exp(-Math.max(0, f) * 5);
    bok2.u.size.value = mix(.42, .035, foc) + .02 * BASE.value; bok2.u.op.value = mix(.72, .30, foc); bok2.u.t.value = t; bok2.u.push.value = 1.0 + .16 * eo(v / .9); u.ca.value = .004 + .02 * (1 - foc); u.bar.value = 0; }

  ren.setRenderTarget(rt); ren.setClearColor(t < T.snap ? 0x0a0806 : t < T.b2 ? 0x120904 : t < T.out ? 0x05080a : 0x05070b, 1); ren.render(scene, cam); ren.setRenderTarget(null); ren.render(qs, qc);

  for (const [id, a, z] of CAPS) { const e = $('#' + id), on = t >= a - .02 && t < z + .16; show(e, on); if (!on) continue; const n = e.children.length, o = 1 - eo(P(t, z, .14)); [...e.children].forEach((c, i) => { const k = P(t, a + i * (id[0] === 'c' ? .13 : .09), .34); arrive(c, k, 0, 34, 16); }); e.style.opacity = o.toFixed(3); e.style.filter = o < 1 ? `blur(${((1 - o) * 14).toFixed(1)}px)` : 'none'; }
  $('#scrim').style.opacity = t < T.snap ? 0 : t < T.out ? (P(t, T.what - .1, .3) * .95 * (1 - P(t, T.out - .1, .2))).toFixed(3) : 0;
  const en = $('#end'); show(en, t > T.logo + .40); [...en.children].forEach((c, i) => arrive(c, P(t, T.logo + .46 + .13 * i, .40), 0, 34, 18));
};
window.count = 1; window.subs = (t) => t < .7 ? 9 : t > T.logo + .5 ? 3 : LENS.some(([a], i) => i && Math.abs(t - a) < .13) ? 12 : t > T.snap - .03 && t < T.snap + .6 ? 14 : t > T.b2 - .25 && t < T.b2 + .4 || t > T.b3 - .25 && t < T.b3 + .4 || t > T.out - .3 && t < T.logo + .4 ? 8 : 4;
(async () => { await document.fonts.load('300 40px Alexandria', 'م'); await document.fonts.load('700 40px Alexandria', 'م'); await document.fonts.load('600 40px Alexandria', '0'); await document.fonts.ready; for (const n in IMG) tex[n] = await Promise.all(IMG[n].l.map(load)); build(); await decode(); render(0); window.ready = 1; })().catch((e) => { console.error(e.stack); });
