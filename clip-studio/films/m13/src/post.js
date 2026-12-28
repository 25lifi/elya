// The lens: what is out of focus blurs into discs, bright things glow a little, then the picture is developed.
import * as THREE from 'three';
const V = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
export function lens(rd, w, h) {
  const A = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, stencilBuffer: true, depthBuffer: true }); A.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedInt248Type); A.depthTexture.format = THREE.DepthStencilFormat;
  const B = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const U = { a: { value: A.texture }, d: { value: A.depthTexture }, b: { value: B.texture }, nf: { value: new THREE.Vector2(.1, 80) }, foc: { value: 5 }, ap: { value: 0 }, px: { value: new THREE.Vector2(1 / w, 1 / h) }, mx: { value: 20 }, j: { value: 0 }, gl: { value: .04 }, vg: { value: .12 }, ex: { value: 1 }, ht: { value: h } };
  const mk = (f) => new THREE.ShaderMaterial({ uniforms: U, vertexShader: V, fragmentShader: f, depthTest: false, depthWrite: false, toneMapped: false }), sc = new THREE.Scene(), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), c = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); q.frustumCulled = false; sc.add(q);
  const m1 = mk(`varying vec2 v; uniform sampler2D a,d; uniform vec2 nf; uniform float foc,ap,mx; void main(){ float z=texture2D(d,v).r; z=nf.x*nf.y/(nf.y-z*(nf.y-nf.x)); float k=clamp(ap*(z-foc)/z,-1.,1.); gl_FragColor=vec4(min(texture2D(a,v).rgb,vec3(14.)),k*mx); }`);
  const m2 = mk(`varying vec2 v; uniform sampler2D b; uniform vec2 px; uniform float mx,j,gl,vg,ex,ap,ht; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 dev(vec3 c){ c*=ex; float s=.8-.04,x=min(c.r,min(c.g,c.b)),o=x<.08?x-6.25*x*x:.04; c-=o; float p=max(c.r,max(c.g,c.b)); if(p<s) return c; float d=1.-s,np=1.-d*d/(p+d-s); c*=np/p; float g=1.-1./(.15*(p-np)+1.); return mix(c,vec3(np),g); }
void main(){ vec4 c0=texture2D(b,v); vec3 col=c0.rgb; float s0=abs(c0.a),tot=1.; if(ap>.0005){ float a=h(gl_FragCoord.xy+j*37.)*6.2832,r=0.; const float N=9.; for(float i=0.;i<N;i++){ r=mx*sqrt((i+.35+.5*h(gl_FragCoord.yx+j*11.))/N); a+=2.39996; vec4 s=texture2D(b,v+vec2(cos(a),sin(a))*r*px); float k=abs(s.a); if(s.a>c0.a) k=min(k,s0*2.); float m=smoothstep(r-1.2,r+1.2,k); col+=mix(col/tot,s.rgb,m); tot+=1.; } } col/=tot;
 float a2=h(gl_FragCoord.xy+j*53.+7.)*6.2832; vec3 g=vec3(0.); for(float i=0.;i<3.;i++){ vec2 o=vec2(cos(a2+i*2.094),sin(a2+i*2.094)); g+=max(textureLod(b,v+o*px*ht*.012,4.).rgb-.75,0.)*.6+max(textureLod(b,v+o*px*ht*.035,5.5).rgb-.7,0.)*.4; } col+=g/3.*gl*6.;
 vec2 q=(v-.5)*vec2(.86,1.); col*=1.-vg*smoothstep(.12,.62,dot(q,q)*2.2); col=dev(col); col=mix(12.92*col,1.055*pow(max(col,1e-5),vec3(1./2.4))-.055,step(.0031308,col)); col=mix(col,col*col*(3.-2.*col),.18); col+=(h(gl_FragCoord.xy+j*91.)-.5)*.012; gl_FragColor=vec4(col,1.); }`);
  return { A, B, U, run(to = null) { q.material = m1; rd.setRenderTarget(B); rd.render(sc, c); q.material = m2; rd.setRenderTarget(to); rd.render(sc, c); } };
}
