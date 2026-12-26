// Shared 3D building blocks. Everything is procedural (made in code): no downloaded models, no licence questions.
import {useMemo, useRef} from 'react';
import {Environment, Lightformer} from '@react-three/drei';
import {S, damp, mobile, clamp, ss as _ss} from './store.js';
import {THREE, useFrame} from './stage.jsx';

// Studio reflections built from light panels, so glossy materials look real without any HDR file.
export function Studio({tint = '#ffffff', warm = '#ffd9a8', cool = '#a8c8ff', intensity = 1, bg = false}) {
  return (
    <Environment resolution={mobile ? 128 : 256} background={bg} frames={1}>
      <color attach="background" args={['#050505']} />
      <Lightformer form="rect" intensity={3 * intensity} color={tint} position={[0, 5, -2]} scale={[10, 4, 1]} rotation={[Math.PI / 2, 0, 0]} />
      <Lightformer form="rect" intensity={2.2 * intensity} color={warm} position={[-5, 1, 2]} scale={[3, 8, 1]} rotation={[0, Math.PI / 2, 0]} />
      <Lightformer form="rect" intensity={2.2 * intensity} color={cool} position={[5, 1, 2]} scale={[3, 8, 1]} rotation={[0, -Math.PI / 2, 0]} />
      <Lightformer form="ring" intensity={4 * intensity} color={tint} position={[0, 2, 6]} scale={3} />
      <Lightformer form="rect" intensity={1.2 * intensity} color={tint} position={[0, -4, 0]} scale={[10, 10, 1]} rotation={[-Math.PI / 2, 0, 0]} />
    </Environment>
  );
}

// A group that leans toward the pointer (the "it reacts to me" feeling).
export function Lean({children, amt = 0.25, k = 3, ...p}) {
  const g = useRef();
  useFrame((_, dt) => { if (!g.current) return; g.current.rotation.y = damp(g.current.rotation.y, S.mx * amt, k, dt); g.current.rotation.x = damp(g.current.rotation.x, -S.my * amt * 0.6, k, dt); });
  return <group ref={g} {...p}>{children}</group>;
}

// Instanced swarm: cheap way to draw hundreds of small objects (petals, beans, sparks) in one draw call.
export function Swarm({count = 200, geometry, material, init, tick, ...p}) {
  const ref = useRef(); const o = useMemo(() => new THREE.Object3D(), []);
  const data = useMemo(() => Array.from({length: count}, (_, i) => init(i)), [count]);
  useFrame((st, dt) => {
    const m = ref.current; if (!m) return;
    for (let i = 0; i < count; i++) { tick(o, data[i], st.clock.elapsedTime, dt, i); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }
    m.instanceMatrix.needsUpdate = true;
  });
  return <instancedMesh ref={ref} args={[geometry, material, count]} frustumCulled={false} {...p} />;
}
export const rnd = (a = 1, b) => (b === undefined ? (Math.random() * 2 - 1) * a : a + Math.random() * (b - a));

// Scroll "poses": the object glides between keyframes as the story value T moves 0 → poses.length-1.
// Each pose: {p:[x,y,z], r:[x,y,z], s:scale}. `m` (optional) overrides a pose on phones.
export function usePoses(ref, poses, getT, k = 4) {
  useFrame((_, dt) => {
    const g = ref.current; if (!g) return;
    const T = clamp(getT(), 0, poses.length - 1), i = Math.min(Math.floor(T), poses.length - 2), f = _ss(0, 1, T - i);
    const A = (mobile && poses[i].m) || poses[i], B = (mobile && poses[i + 1].m) || poses[i + 1];
    const L = (a, b) => a + (b - a) * f;
    for (let j = 0; j < 3; j++) {
      g.position.setComponent(j, damp(g.position.getComponent(j), L(A.p[j], B.p[j]), k, dt));
      const ax = 'xyz'[j]; g.rotation[ax] = damp(g.rotation[ax], L(A.r?.[j] ?? 0, B.r?.[j] ?? 0), k, dt);
    }
    const s = damp(g.scale.x, L(A.s ?? 1, B.s ?? 1), k, dt); g.scale.setScalar(s);
  });
}

// Glass edge: bright where the surface turns away from the eye (fresnel). Cheap, works on every phone, no extra render pass.
export function GlassEdge({color = '#ffffff', power = 2.4, strength = 0.9, base = 0.03}) {
  const mat = useMemo(() => new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: {c: {value: new THREE.Color(color)}, pw: {value: power}, st: {value: strength}, bs: {value: base}},
    vertexShader: 'varying vec3 n;varying vec3 v;void main(){vec4 m=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-m.xyz);gl_Position=projectionMatrix*m;}',
    fragmentShader: 'uniform vec3 c;uniform float pw,st,bs;varying vec3 n;varying vec3 v;void main(){float f=pow(1.-abs(dot(normalize(n),normalize(v))),pw);gl_FragColor=vec4(c,f*st+bs);}',
  }), [color, power, strength, base]);
  return <primitive object={mat} attach="material" />;
}
