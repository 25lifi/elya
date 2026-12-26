// Élya 3D kit — the shared engine under every Élya site.
// Lenis (smooth scroll) + GSAP ScrollTrigger (scroll choreography). The 3D stage (Three.js via React Three Fiber)
// lives in stage.jsx and is loaded right after first paint, so text shows fast and the heavy part streams in.
import {useEffect, useRef, useState, lazy, Suspense, useMemo} from 'react';
import gsap from 'gsap';
import {ScrollTrigger} from 'gsap/ScrollTrigger';
import {useGSAP} from '@gsap/react';
import Lenis from 'lenis';
import 'lenis/dist/lenis.css';
import './base.css';

gsap.registerPlugin(ScrollTrigger, useGSAP);
export {gsap, ScrollTrigger, useGSAP};

import {S, reduced} from './store.js';
export * from './store.js';

// Smooth scroll, pointer tracking and the bridge to the Élya gallery (which shows a site inside a frame and can guide its scroll).
export function useElyaScroll() {
  useEffect(() => {
    const lenis = new Lenis({lerp: 0.09, smoothWheel: !reduced, wheelMultiplier: 0.95, anchors: true});
    S.lenis = lenis;
    lenis.on('scroll', (e) => { S.p = e.progress || 0; S.v = e.velocity || 0; ScrollTrigger.update(); });
    const tick = (t) => lenis.raf(t * 1000);
    gsap.ticker.add(tick); gsap.ticker.lagSmoothing(0);
    const mv = (e) => { S.mx = (e.clientX / innerWidth) * 2 - 1; S.my = -((e.clientY / innerHeight) * 2 - 1); };
    addEventListener('pointermove', mv, {passive: true});
    const framed = window.parent !== window; let tour = null;
    const say = (d) => { try { window.parent.postMessage({elya: 1, ...d}, location.origin); } catch (e) {} };
    const stopTour = () => { if (tour) { tour.kill(); tour = null; } };
    const onMsg = (e) => {
      if (e.origin !== location.origin || e.source !== window.parent || e.data?.elya !== 1) return;
      const d = e.data;
      if (d.mx !== undefined) { S.mx = d.mx; S.my = d.my; }
      if (d.tour === 0) stopTour();
      if (d.tour) {            // slow guided scroll through the page, like someone browsing it
        stopTour(); const o = {y: lenis.scroll}, end = lenis.limit * (d.to ?? 1);
        tour = gsap.to(o, {y: end, duration: Math.max(6, (end - o.y) / (d.speed || 140)), ease: 'none', delay: d.delay ?? 0.6,
          onUpdate: () => lenis.scrollTo(o.y, {immediate: true, force: true}), onComplete: () => { tour = null; say({tourEnd: 1}); }});
      }
      if (d.p !== undefined) { stopTour(); lenis.scrollTo(d.p * lenis.limit, d.jump ? {immediate: true, force: true} : {duration: d.dur ?? 1.4, force: true}); }
    };
    if (framed) {
      document.documentElement.classList.add('framed'); addEventListener('message', onMsg);
      addEventListener('wheel', stopTour, {passive: true}); addEventListener('touchstart', stopTour, {passive: true});
    }
    const done = () => { document.documentElement.classList.add('ready'); ScrollTrigger.refresh(); if (framed) setTimeout(() => say({ready: 1}), 250); };
    (document.fonts?.ready ?? Promise.resolve()).then(() => requestAnimationFrame(done));
    return () => { stopTour(); gsap.ticker.remove(tick); removeEventListener('pointermove', mv); removeEventListener('message', onMsg); lenis.destroy(); S.lenis = null; };
  }, []);
}

export function Experience({load, children, camera = {position: [0, 0, 6], fov: 35}, front = false, shadows = false, className = ''}) {
  const Stage = useMemo(() => lazy(async () => {
    const [st, sc] = await Promise.all([import('./stage.jsx'), load()]);
    return {default: (p) => <st.Stage {...p}><sc.default /></st.Stage>};
  }), []);
  useElyaScroll();
  return (
    <div className={'exp ' + className}>
      <div className={'gl' + (front ? ' front' : '')} aria-hidden="true">
        <Suspense fallback={null}><Stage camera={camera} shadows={shadows} /></Suspense>
      </div>
      <div className="dom">{children}</div>
    </div>
  );
}

// A scroll-tracked section. Its progress (0..1) lands in S.sec[k] for the 3D scene to read.
// pin + len: the section sticks for `len` screens while the story plays.
export function Sec({k, pin = false, len = 2, start, end, as: Tag = 'section', className = '', children, onProgress, ...rest}) {
  const ref = useRef(null);
  useGSAP(() => {
    const st = ScrollTrigger.create({
      trigger: ref.current, pin, anticipatePin: pin ? 1 : 0,
      start: start || (pin ? 'top top' : 'top bottom'), end: end || (pin ? '+=' + len * 100 + '%' : 'bottom top'),
      onUpdate: (s) => { if (k) S.sec[k] = s.progress; onProgress?.(s.progress, ref.current); },
      onRefresh: (s) => { if (k) S.sec[k] = s.progress; onProgress?.(s.progress, ref.current); },
    });
    return () => st.kill();
  }, {scope: ref});
  return <Tag ref={ref} className={className} data-sec={k} {...rest}>{children}</Tag>;
}

export const go = (sel) => S.lenis?.scrollTo(sel, {offset: 0, duration: 1.4});
