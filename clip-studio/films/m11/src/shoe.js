// The shoe: «Materials Variants Shoe», © Shopify, CC BY 4.0 (Khronos glTF-Sample-Assets). Changes: size, axis (toe = +z, centre = 0), one coat that turns into the next from toe to heel.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
export const LEN = 1.75;
export const coat = { uB: { value: null }, uK: { value: 0 }, uSA: { value: new THREE.Color() }, uSB: { value: new THREE.Color() }, uLine: { value: new THREE.Color('#fff') } };
export async function loadShoe() {
  const bin = Uint8Array.from(atob(window.SHOE), (c) => c.charCodeAt(0)).buffer, g = await new GLTFLoader().parseAsync(bin, ''), ms = await Promise.all([0, 1, 2].map((i) => g.parser.getDependency('material', i))); let mesh; g.scene.traverse((o) => { if (o.isMesh) mesh = o; });
  const geo = mesh.geometry.clone(); geo.computeBoundingBox(); const b = geo.boundingBox, s = LEN / (b.max.x - b.min.x), c = b.getCenter(new THREE.Vector3()); geo.translate(-c.x, -c.y, -c.z); geo.scale(s, s, s); geo.rotateY(-Math.PI / 2); geo.computeBoundingBox();
  const maps = ms.map((m) => { m.map.anisotropy = 16; return m.map; }), a = ms[0]; [a.normalMap, a.roughnessMap, a.aoMap].forEach((t) => t && (t.anisotropy = 16));
  const m = new THREE.MeshPhysicalMaterial({ map: maps[0], normalMap: a.normalMap, normalScale: new THREE.Vector2(1.25, 1.25), roughnessMap: a.roughnessMap, metalnessMap: a.metalnessMap, aoMap: a.aoMap, aoMapIntensity: 1, roughness: 1, metalness: 0, envMapIntensity: .75 }); coat.uB.value = maps[0];
  m.onBeforeCompile = (q) => { Object.assign(q.uniforms, coat); q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb;varying float vNy;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOb=position;vNy=normal.y;');
    q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb;varying float vNy;uniform vec3 uSA,uSB;uniform sampler2D uB;uniform float uK;uniform vec3 uLine;')
      .replace('#include <map_fragment>', `vec4 cA=texture2D(map,vMapUv),cB=texture2D(uB,vMapUv);float ed=mix(1.06,-1.06,uK)+.05*sin(vOb.y*9.+vOb.x*7.);float on=smoothstep(-.012,.012,vOb.z-ed);float ln=exp(-pow((vOb.z-ed)*22.,2.))*step(.001,uK)*step(uK,.999);vec4 cc=mix(cA,cB,on);float so=smoothstep(-.45,-.72,vNy)*step(vOb.y,-.14);cc.rgb=mix(cc.rgb,mix(uSA,uSB,on)*(.35+.65*cc.r),so);diffuseColor*=cc;`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=uLine*ln*3.;'); };
  const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; const box = geo.boundingBox;
  return { mesh: o, m, maps, HH: (box.max.y - box.min.y) / 2, W: box.max.x - box.min.x };
}
export const setCoat = (S, a, b, k) => { S.m.map = S.maps[a]; coat.uB.value = S.maps[b]; coat.uK.value = k; };
