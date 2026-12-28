// Shared shader pieces: the café's light looked up by direction (or the page's colour, for things that stand inside the page), a 3D noise.
import * as THREE from 'three';
export const N3 = (() => { const n = 64, P = 8, d = new Uint8Array(n * n * n * 4); let s = 1234567; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const layer = (per) => { const g = []; for (let i = 0; i < per ** 3; i++) { const a = R() * 6.2832, z = R() * 2 - 1, q = Math.sqrt(1 - z * z); g.push([q * Math.cos(a), q * Math.sin(a), z]); } return (x, y, z) => { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), fx = x - X, fy = y - Y, fz = z - Z, f = (t) => t * t * t * (t * (t * 6 - 15) + 10), u = f(fx), v = f(fy), w = f(fz); let o = 0; for (let k = 0; k < 8; k++) { const i = k & 1, j = (k >> 1) & 1, l = k >> 2, h = g[((X + i) % per) + ((Y + j) % per) * per + ((Z + l) % per) * per * per]; o += (i ? u : 1 - u) * (j ? v : 1 - v) * (l ? w : 1 - w) * (h[0] * (fx - i) + h[1] * (fy - j) + h[2] * (fz - l)); } return o; }; };
  for (let c = 0; c < 4; c++) { const a = layer(P), b = layer(P * 2), e = layer(P * 4); let o = c; for (let z = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, o += 4) { const k = P / n, v = a(x * k, y * k, z * k) + .5 * b(x * k * 2, y * k * 2, z * k * 2) + .25 * e(x * k * 4, y * k * 4, z * k * 4); d[o] = Math.max(0, Math.min(255, 128 + v * 150)); } }
  const t = new THREE.Data3DTexture(d, n, n, n); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 4; t.needsUpdate = true; return t; })();
export const ENV = { uEnv: { value: null }, uPA: { value: new THREE.Color() }, uPB: { value: new THREE.Color() }, uN: { value: N3 }, uJ: { value: 0 } };
export const COMMON = `precision highp sampler3D; uniform sampler2D uEnv; uniform sampler3D uN; uniform vec3 uPA,uPB; uniform float uIn,uJ; uniform vec4 uClip; varying vec3 vW;
float h1(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 envx(vec3 d,float lod){ vec3 c=textureLod(uEnv,vec2(atan(d.z,d.x)*.1591549+.5,asin(clamp(d.y,-1.,1.))*.3183099+.5),lod).rgb; if(uIn<.01) return c; float k=smoothstep(-.15,.95,-d.z+d.y*.12); vec3 g=mix(uPB*.75,uPA,k); return mix(c,g+max(c-2.2,0.)*.55,uIn); }
void clipIt(){ if(dot(vec4(vW,1.),uClip)<0.) discard; }`;
export const OUTF = `
#include <tonemapping_fragment>
#include <colorspace_fragment>`;
/* a clear or cloudy solid lit by the café: ice, thick glass, drops of water */
export const clear = (o = {}) => new THREE.ShaderMaterial({ transparent: true, depthWrite: o.depthWrite ?? true, side: o.side ?? THREE.FrontSide, uniforms: { ...ENV, uIn: { value: 0 }, uClip: { value: new THREE.Vector4(0, 0, 0, 1) }, uMilky: { value: o.milky ?? 0 }, uIor: { value: o.ior ?? 1.31 }, uA: { value: o.a ?? 1 }, uBump: { value: o.bump ?? 0 }, uTint: { value: new THREE.Color(o.tint ?? '#ffffff') } },
  vertexShader: `varying vec3 vW,vNw,vO; void main(){ mat4 M=modelMatrix;
#ifdef USE_INSTANCING
 M=M*instanceMatrix;
#endif
 vec4 w=M*vec4(position,1.); vW=w.xyz; vO=position; vNw=normalize(mat3(M)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `${COMMON} varying vec3 vNw,vO; uniform float uMilky,uIor,uA,uBump; uniform vec3 uTint;
void main(){ clipIt(); vec3 rd=normalize(vW-cameraPosition),n=normalize(vNw); if(!gl_FrontFacing) n=-n; vec3 b=texture(uN,vO*2.2).rgb-.5; n=normalize(n+b*uBump); float c=clamp(dot(-rd,n),0.,1.),F=.03+.97*pow(1.-c,5.);
 vec3 r=reflect(rd,n),q=refract(rd,n,1./uIor); q=normalize(q+(-n)*.55*(1.-c)); vec3 col=envx(q,2.2)*uTint; float w=smoothstep(.38,.75,texture(uN,vO*1.7+.3).g); col=mix(col,vec3(.93,.96,1.)*(.55+.45*n.y+envx(n,6.)*.35),uMilky*(.35+.65*w)); col=col*(1.-F)+envx(r,1.2)*F*1.15; col*=1.-.38*pow(1.-c,2.)*(1.-F);
 float a=clamp(uA+F,0.,1.); gl_FragColor=vec4(col,a);${OUTF} }` });
