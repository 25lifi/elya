// The 3D stage: Three.js through React Three Fiber. Loaded lazily by core.jsx.
import {useRef, useState, useEffect} from 'react';
import {Canvas, useFrame, useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {S, mobile, damp} from './store.js';
// ?hq is for filming the sites for our own clips: full sharpness on a phone-sized screen. Visitors never get it.
const HQ = /[?&]hq\b/.test(location.search);
export {THREE, useFrame, useThree};

// The page only switches to its 3D layout (html.gl-on) once the GPU has really drawn something a visitor can see, and
// switches back to the still version (html.gl-off) if the GPU stops: phones drop the context when the browser is sent to
// the background or runs short of memory, and a dead or empty canvas must never be what the visitor is left looking at.
const HTML = document.documentElement;
const glOn = () => { HTML.classList.remove('gl-off'); HTML.classList.add('gl-on'); };
const glOff = () => { HTML.classList.remove('gl-on'); HTML.classList.add('gl-off'); };

// A phone browser that runs out of memory does not raise an error: it reloads the page, or leaves it blank. So the tab
// keeps a note while the 3D is starting and takes it away once the 3D has run well for a few seconds. A page that opens
// and finds the note still there knows the last start ended badly, and stays on the still version for this visit.
const NOTE = 'elya-3d';
const note = (v) => {
  try { v === null ? sessionStorage.removeItem(NOTE) : sessionStorage.setItem(NOTE, v); } catch (e) {}
  if (v === 'off') { try { localStorage.setItem('elya-3d-off', String(Date.now())); } catch (e) {} }   // this device: stills for three days (see site/fx.jsx)
};
let good = 0;                              // seconds the 3D has run well since the note was last written; -1 once the note is gone
export const glBusy = () => { note('starting'); good = 0; };   // a heavy part is about to load: watch again

// Parts drawn by code alone (no files to wait for): when one of them is on screen, the canvas must show something.
const SURE = '[data-3d="hero"],[data-3d="mark"],[data-3d="build"]';
function sureInView() {
  for (const el of document.querySelectorAll(SURE)) { const r = el.getBoundingClientRect(); if (r.width > 40 && r.height > 40 && r.bottom > 60 && r.top < innerHeight - 60) return true; }
  return false;
}
function Pulse({seen, fail}) {
  const n = useRef(0), on = useRef(false), probe = useRef(null);
  const gl = useThree((s) => s.gl);
  useFrame((_, dt) => {
    n.current++;
    if (on.current) { if (good >= 0 && (good += Math.min(dt, 0.1)) > 4) { good = -1; note(null); } return; }
    if (n.current < 3) return;
    let ok = true;
    if (sureInView()) {                    // look at what is really on the canvas, right after it was drawn
      ok = false;
      try {
        const c = probe.current || (probe.current = document.createElement('canvas')); c.width = c.height = 24;
        const x = c.getContext('2d', {willReadFrequently: true}); x.clearRect(0, 0, 24, 24); gl.render(_.scene, _.camera); x.drawImage(gl.domElement, 0, 0, 24, 24);
        const d = x.getImageData(0, 0, 24, 24).data; let lit = 0;
        for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 24 && d[i] + d[i + 1] + d[i + 2] > 36) lit++;
        ok = lit >= 6;
      } catch (e) { ok = true; }           // the check itself is not available here: do not punish the page for it
      if (!ok && n.current > 240) { fail(); return; }   // about four seconds of frames with nothing to see
    }
    if (ok) { on.current = true; seen.current = true; glOn(); }
  });
  return null;
}
export function Stage({camera, shadows, children}) {
  const [ok, setOk] = useState(true), [run, setRun] = useState(0), seen = useRef(false);
  useEffect(() => { if (!ok) { glOff(); note('off'); } }, [ok]);
  useEffect(() => {                         // nothing to see a while after the canvas started: stay on the still version
    if (!ok) return; seen.current = false;
    const t = setTimeout(() => { if (!seen.current) setOk(false); }, 9000);
    return () => clearTimeout(t);
  }, [ok, run]);
  if (!ok) return null;
  const lost = (e) => {
    if (!e.target.isConnected) return;      // our own clean-up of an old canvas
    e.preventDefault(); glOff();
    if (run >= (mobile ? 1 : 2)) { setOk(false); return; } // one fresh start on a phone, two on a computer, then the still version stays
    const again = () => {
      document.removeEventListener('visibilitychange', again);
      if (document.visibilityState === 'visible') setTimeout(() => setRun((r) => r + 1), 900); else document.addEventListener('visibilitychange', again);
    };
    again();
  };
  return (
    <Canvas key={run} camera={camera} shadows={shadows && !mobile} dpr={[1, HQ ? 3 : mobile ? 1.5 : 2]} eventSource={document.documentElement} eventPrefix="client"
      gl={{antialias: HQ || !mobile, alpha: true, powerPreference: 'high-performance'}}
      onCreated={({gl}) => {
        gl.toneMapping = THREE.ACESFilmicToneMapping; gl.domElement.addEventListener('webglcontextlost', lost);
        gl.debug.onShaderError = () => setOk(false);   // a material this GPU cannot build would draw as a hole: the still version instead
      }}
      fallback={null} onError={() => setOk(false)}>
      <Pulse seen={seen} fail={() => setOk(false)} />
      {children}
    </Canvas>
  );
}

// Camera that leans toward the pointer and settles smoothly; `to` can be driven by scroll from inside a scene.
export function Rig({pos = [0, 0, 6], look = [0, 0, 0], sway = 0.35, k = 4}) {
  const v = useRef(new THREE.Vector3(...look));
  useFrame((st, dt) => {
    const c = st.camera, a = mobile ? sway * 0.4 : sway;
    c.position.x = damp(c.position.x, pos[0] + S.mx * a, k, dt);
    c.position.y = damp(c.position.y, pos[1] + S.my * a * 0.6, k, dt);
    c.position.z = damp(c.position.z, pos[2], k, dt);
    v.current.set(...look); c.lookAt(v.current);
  });
  return null;
}

// Text drawn to a canvas → texture (Arabic shaping done by the browser, so labels inside 3D stay correct).
export function textTexture(text, {font = '700 120px Amiri', color = '#fff', w = 1024, h = 512, bg = null, lines = null, lh = 1.25, align = 'center'} = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  const draw = () => {
    x.clearRect(0, 0, w, h); if (bg) { x.fillStyle = bg; x.fillRect(0, 0, w, h); }
    x.font = font; x.fillStyle = color; x.textAlign = align; x.textBaseline = 'middle'; x.direction = 'rtl';
    const L = lines || [text], size = parseFloat(font.match(/(\d+)px/)[1]);
    L.forEach((t, i) => x.fillText(t, align === 'center' ? w / 2 : align === 'right' ? w - 40 : 40, h / 2 + (i - (L.length - 1) / 2) * size * lh));
  };
  draw(); const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  document.fonts?.ready.then(() => { draw(); tex.needsUpdate = true; });
  return tex;
}

