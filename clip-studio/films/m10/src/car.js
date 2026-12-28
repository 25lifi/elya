// The car: «Car Concept» by Eric Chadwick, © 2024 Darmstadt Graphics Group GmbH, CC BY 4.0 (Khronos glTF-Sample-Assets).
// Changes: logos and plate taken off, paint, glass, lamps and tyres set here, wheels and springs moved by the film.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
export const PAINTS = { red: ['#c4040c', '#2a0104'], pearl: ['#e9e4da', '#8c8578'], graphite: ['#2a2d33', '#0c0d10'], violet: ['#4a1fb8', '#0d0428'], gold: ['#c98a2c', '#3a2006'] };
const P2 = Object.fromEntries(Object.entries(PAINTS).map(([k, v]) => [k, v.map((c) => new THREE.Color(c))]));
// one paint, two colours: the new one runs over the body from the nose to the tail behind a bright line
export const paint = { uA: { value: P2.red[0].clone() }, uB: { value: P2.red[0].clone() }, uA2: { value: P2.red[1].clone() }, uB2: { value: P2.red[1].clone() }, uK: { value: 0 }, uGlow: { value: 1 }, uInv: { value: new THREE.Matrix4() } };
export const setPaint = (a, b, k) => { paint.uA.value.copy(P2[a][0]); paint.uA2.value.copy(P2[a][1]); paint.uB.value.copy(P2[b][0]); paint.uB2.value.copy(P2[b][1]); paint.uK.value = k; };
const painted = (o) => { const m = new THREE.MeshPhysicalMaterial({ metalness: .72, roughness: .34, clearcoat: 1, clearcoatRoughness: .025, side: 2, ...o });
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, paint);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vCar;uniform mat4 uInv;').replace('#include <project_vertex>', '#include <project_vertex>\nvCar=(uInv*modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vCar;uniform vec3 uA,uB,uA2,uB2;uniform float uK,uGlow;float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
float edge=mix(2.9,-2.9,uK)+.22*sin(vCar.x*2.2+vCar.y*3.);float onB=smoothstep(-.03,.03,vCar.z-edge);float rim=exp(-pow((vCar.z-edge)*7.,2.))*step(.001,uK)*step(uK,.999);
float fres=pow(1.-saturate(dot(normalize(vNormal),normalize(vViewPosition))),1.6);vec3 cA=mix(uA,uA2,fres),cB=mix(uB,uB2,fres);diffuseColor.rgb=mix(cA,cB,onB);
float fl=h3(floor(vCar*150.));diffuseColor.rgb*=.86+.42*fl*fl;`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=mix(uB,vec3(1.),.55)*rim*3.2*uGlow;'); };
  return m; };
export async function loadCar() {
  const bin = Uint8Array.from(atob(window.CAR), (c) => c.charCodeAt(0)).buffer, g = await new GLTFLoader().parseAsync(bin, '');
  const root = new THREE.Group(), body = new THREE.Group(), src = g.scene; src.updateMatrixWorld(true);
  const std = (o) => new THREE.MeshStandardMaterial(o), M = {
    'Paint 1 Carmine': painted({}), 'Paint 2 Carmine': new THREE.MeshPhysicalMaterial({ color: '#0b0b0d', metalness: .5, roughness: .3, clearcoat: 1, clearcoatRoughness: .05, side: 2 }),
    Glass: new THREE.MeshPhysicalMaterial({ color: '#030406', metalness: 0, roughness: .03, transparent: true, opacity: .84, envMapIntensity: .55, side: 0, depthWrite: true }),
    Headlight: new THREE.MeshBasicMaterial({ color: '#000' }), Brakelight: new THREE.MeshBasicMaterial({ color: '#000' }), Signallight: new THREE.MeshBasicMaterial({ color: '#000' }),
    Tireside: std({ color: '#0b0b0c', roughness: .62 }), Rim2: std({ color: '#b9bcc4', metalness: 1, roughness: .16 }), Rim1: std({ color: '#0a0a0c', metalness: .6, roughness: .3 }), Mirror: std({ color: '#cfd4da', metalness: 1, roughness: .02 }) };
  const keep = {}, hide = /License|SteeringEmblem/;
  src.traverse((o) => { if (!o.isMesh) return; const n = o.material.name; if (M[n]) o.material = M[n]; else { const m = keep[n] = keep[n] || o.material; m.emissiveMap = null; if (m.emissive && n !== 'Dashboard') m.emissive.set(0); o.material = m; } o.castShadow = n !== 'Glass'; o.receiveShadow = true; o.frustumCulled = false; if (hide.test(o.name)) o.visible = false; });
  // the model's front wheels are turned by 30°: straighten them, the film steers
  const up = new THREE.Vector3(0, 0, 1), q = new THREE.Quaternion().setFromAxisAngle(up, Math.PI / 6); src.traverse((o) => { if (/^WheelFront[LR]$/.test(o.name)) o.quaternion.premultiply(q); });
  root.add(body); body.add(src); return { root, body, src, M, keep };
}
