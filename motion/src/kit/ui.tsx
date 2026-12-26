import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Audio} from '@remotion/media';
import {C, FONT, SERIF} from './theme';
import {backOut, clamp, exitP, prog} from './anim';
import {Icon} from './Icon';

/* ---------- background: deep plum, two drifting glows, dot grid ---------- */
export const Bg: React.FC<{accent?: string}> = ({accent = C.violet}) => {
  const f = useCurrentFrame();
  const a = Math.sin(f / 90), b = Math.cos(f / 110);
  return (
    <AbsoluteFill style={{background: C.night, overflow: 'hidden'}}>
      <div style={{position: 'absolute', width: 1300, height: 1300, borderRadius: '50%', left: -380 + a * 90, top: -420 + b * 70, background: `radial-gradient(closest-side, ${accent}66, transparent)`}} />
      <div style={{position: 'absolute', width: 1200, height: 1200, borderRadius: '50%', right: -460 + b * 80, bottom: -380 + a * 60, background: `radial-gradient(closest-side, ${C.violet}55, transparent)`}} />
      <AbsoluteFill style={{backgroundImage: 'radial-gradient(rgba(255,255,255,.09) 1.4px, transparent 1.6px)', backgroundSize: '36px 36px', maskImage: 'radial-gradient(ellipse at 50% 45%, black 30%, transparent 75%)'}} />
      <AbsoluteFill style={{boxShadow: 'inset 0 0 260px rgba(0,0,0,.65)'}} />
    </AbsoluteFill>
  );
};

/* ---------- kinetic headline: words pop in; `hl` words get an accent pill ---------- */
export const Words: React.FC<{lines: string[]; hl?: string[]; hlColor?: string; size?: number; at?: number; stagger?: number; top?: number; len?: number; color?: string}> = ({lines, hl = [], hlColor = C.glow, size = 96, at = 0, stagger = 4, top = 640, len = 9999, color = C.ivory}) => {
  const f = useCurrentFrame();
  const out = exitP(f, len, 8);
  let k = 0;
  return (
    <div dir="rtl" lang="ar" style={{position: 'absolute', top, left: 70, right: 70, textAlign: 'center', fontFamily: FONT, fontWeight: 700, fontSize: size, lineHeight: 1.25, color, opacity: 1 - out, scale: String(1 - out * 0.06), filter: `blur(${out * 8}px)`}}>
      {lines.map((line, li) => (
        <div key={li}>
          {line.split(' ').map((w, wi) => {
            const p = prog(f, at + k++ * stagger, 12, backOut);
            const isH = hl.some((h) => w.includes(h));
            const pill = prog(f, at + (k - 1) * stagger + 6, 12);
            return (
              <span key={wi} style={{display: 'inline-block', margin: '0 .12em', opacity: Math.min(1, p * 1.4), translate: `0 ${(1 - p) * 40}px`, scale: String(0.7 + 0.3 * p), position: 'relative', color: isH ? C.night : undefined, zIndex: 1}}>
                {isH && <span style={{position: 'absolute', inset: '0.06em -0.16em 0.02em', borderRadius: 18, background: hlColor, zIndex: -1, scale: `${pill} 1`, transformOrigin: 'right'}} />}
                {w}
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

/* ---------- synced captions (word-by-word karaoke) ---------- */
export type Line = {from: number; to: number; text: string; hl?: string[]; hide?: boolean};
export const Captions: React.FC<{lines: Line[]; top?: number}> = ({lines, top = 1345}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const cur = lines.find((l) => t >= l.from && t < l.to + 0.25);
  if (!cur || cur.hide) return null;
  const words = cur.text.split(' ');
  const per = (cur.to - cur.from) / words.length;
  const inP = interpolate(t, [cur.from, cur.from + 0.18], [0, 1], clamp);
  return (
    <div dir="rtl" lang="ar" style={{position: 'absolute', top, left: 90, right: 90, display: 'flex', justifyContent: 'center', opacity: inP, translate: `0 ${(1 - inP) * 16}px`}}>
      <div style={{background: 'rgba(20,4,28,.78)', border: '1.5px solid rgba(214,196,229,.22)', borderRadius: 30, padding: '18px 30px', fontFamily: FONT, fontWeight: 600, fontSize: 50, lineHeight: 1.45, textAlign: 'center', color: C.mute, backdropFilter: 'blur(6px)'}}>
        {words.map((w, i) => {
          const on = t >= cur.from + i * per;
          const isH = cur.hl?.some((h) => w.includes(h));
          return <span key={i} style={{color: on ? (isH ? C.gold : C.ivory) : 'rgba(185,166,201,.45)'}}>{w}{i < words.length - 1 ? ' ' : ''}</span>;
        })}
      </div>
    </div>
  );
};

/* ---------- card with icon + status badge (x → check flip) ---------- */
export const Card: React.FC<{icon: string; title: string; sub?: string; at: number; solveAt?: number; solved?: {title: string; sub?: string}; y: number; tint?: string}> = ({icon, title, sub, at, solveAt = 1e9, solved, y, tint = C.red}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, 16, backOut);
  const s = prog(f, solveAt, 14);
  const ok = s > 0.5;
  const col = ok ? C.green : tint;
  const shake = f > at + 12 && f < at + 24 && !ok ? Math.sin((f - at) * 2.2) * 7 * (1 - (f - at - 12) / 12) : 0;
  return (
    <div dir="rtl" style={{position: 'absolute', top: y, left: 110, right: 110, height: 190, borderRadius: 34, background: 'rgba(43,13,61,.92)', border: `2px solid ${col}55`, boxShadow: `0 30px 60px rgba(0,0,0,.35), 0 0 0 ${ok ? 6 : 0}px ${C.green}22`, display: 'flex', alignItems: 'center', gap: 30, padding: '0 34px', fontFamily: FONT, opacity: p, translate: `${(1 - p) * -160 + shake}px 0`, scale: String(0.9 + 0.1 * p)}}>
      <div style={{width: 112, height: 112, flex: 'none', borderRadius: 30, background: `${col}22`, display: 'grid', placeItems: 'center', color: col}}><Icon n={icon} s={62} /></div>
      <div style={{flex: 1, minWidth: 0}}>
        <div style={{fontSize: 50, fontWeight: 700, color: C.ivory, lineHeight: 1.15}}>{ok && solved ? solved.title : title}</div>
        {(ok && solved ? solved.sub : sub) && <div style={{fontSize: 32, color: C.mute, marginTop: 8}}>{ok && solved ? solved.sub : sub}</div>}
      </div>
      <div style={{width: 76, height: 76, flex: 'none', borderRadius: '50%', background: col, display: 'grid', placeItems: 'center', color: C.night, rotate: `${s * 360}deg`, scale: String(0.6 + 0.4 * prog(f, at + 8, 12, backOut))}}><Icon n={ok ? 'check' : 'x'} s={46} w={3} /></div>
    </div>
  );
};

/* ---------- phone with a real screen recording ---------- */
export const Phone: React.FC<{src: string; trim?: number; at?: number; w?: number; x?: number; y?: number; tilt?: number; rate?: number}> = ({src, trim = 0, at = 0, w = 560, x = 540, y = 380, tilt = -4, rate = 1}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = prog(f, at, 22);
  const h = Math.round((w * 2338) / 1080);
  const float = Math.sin(f / 30) * 8;
  return (
    <div style={{position: 'absolute', left: x - w / 2 - 16, top: y + float, width: w + 32, height: h + 32, borderRadius: 78, padding: 16, background: 'linear-gradient(145deg,#3d2a4a,#0e0614)', boxShadow: `0 0 0 2px #6b5577, 0 70px 120px rgba(0,0,0,.6), 0 0 160px ${C.glow}33`, opacity: p, translate: `0 ${(1 - p) * 220}px`, rotate: `${tilt * p}deg`, scale: String(0.85 + 0.15 * p)}}>
      <div style={{width: w, height: h, borderRadius: 62, overflow: 'hidden', position: 'relative', background: '#000'}}>
        <OffthreadVideo src={staticFile(src)} trimBefore={Math.round(trim * fps)} playbackRate={rate} muted style={{width: '100%', height: '100%'}} />
        <div style={{position: 'absolute', top: 18, left: '50%', width: 170, height: 48, marginLeft: -85, borderRadius: 26, background: '#000'}} />
      </div>
    </div>
  );
};

/* ---------- chip / callout ---------- */
export const Chip: React.FC<{text: string; icon?: string; at: number; x: number; y: number; color?: string; size?: number}> = ({text, icon = 'check', at, x, y, color = C.green, size = 40}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, 14, backOut);
  return (
    <div dir="rtl" style={{position: 'absolute', left: x, top: y, display: 'flex', alignItems: 'center', gap: 14, padding: '16px 26px 16px 30px', borderRadius: 999, background: C.ivory, color: C.night, fontFamily: FONT, fontWeight: 700, fontSize: size, boxShadow: '0 20px 40px rgba(0,0,0,.35)', opacity: p, scale: String(0.5 + 0.5 * p), whiteSpace: 'nowrap'}}>
      <span style={{width: size * 1.3, height: size * 1.3, borderRadius: '50%', background: color, display: 'grid', placeItems: 'center', color: C.night}}><Icon n={icon} s={size * 0.85} w={2.8} /></span>
      {text}
    </div>
  );
};

/* ---------- small tag (illustrative / demo labels) ---------- */
export const Tag: React.FC<{text: string; top: number; at?: number}> = ({text, top, at = 0}) => {
  const f = useCurrentFrame();
  return <div dir="rtl" style={{position: 'absolute', top, left: 0, right: 0, textAlign: 'center', opacity: prog(f, at, 12)}}><span style={{display: 'inline-block', fontFamily: FONT, fontSize: 28, fontWeight: 500, color: C.lav, border: `1.5px dashed ${C.lav}88`, borderRadius: 999, padding: '8px 22px', background: 'rgba(20,4,28,.6)'}}>{text}</span></div>;
};

/* ---------- top progress bar + brand mark ---------- */
export const Frame: React.FC<{total: number}> = ({total}) => {
  const f = useCurrentFrame();
  return (
    <>
      <div style={{position: 'absolute', top: 150, left: 110, right: 110, height: 6, borderRadius: 6, background: 'rgba(255,255,255,.1)'}}>
        <div style={{height: '100%', width: `${(f / total) * 100}%`, borderRadius: 6, background: `linear-gradient(90deg, ${C.glow}, ${C.lav})`, marginInlineStart: 'auto'}} />
      </div>
      <div style={{position: 'absolute', top: 178, left: 110, fontFamily: SERIF, fontSize: 40, color: C.ivory, opacity: 0.85}}>elya<span style={{color: C.lav}}>web</span></div>
    </>
  );
};

/* ---------- outro ---------- */
export const Outro: React.FC<{line1: string; line2?: string; cta?: string; at?: number}> = ({line1, line2, cta, at = 0}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, 20);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', fontFamily: FONT, color: C.ivory, textAlign: 'center'}} dir="rtl">
      <Img src={staticFile('img/logo.svg')} style={{width: 520, opacity: p, scale: String(0.8 + 0.2 * p), marginBottom: 70}} />
      <div style={{fontSize: 70, fontWeight: 700, lineHeight: 1.3, padding: '0 90px', opacity: prog(f, at + 8, 16), translate: `0 ${(1 - prog(f, at + 8, 16)) * 30}px`}}>{line1}</div>
      {line2 && <div style={{fontSize: 40, color: C.mute, marginTop: 26, opacity: prog(f, at + 16, 16)}}>{line2}</div>}
      {cta && <div style={{marginTop: 54, background: C.lav, color: C.night, borderRadius: 999, padding: '20px 48px', fontSize: 44, fontWeight: 700, opacity: prog(f, at + 22, 14, backOut), scale: String(0.7 + 0.3 * prog(f, at + 22, 14, backOut))}}>{cta}</div>}
    </AbsoluteFill>
  );
};

/* ---------- audio helpers ---------- */
export const Sfx: React.FC<{at: number; n: string; v?: number}> = ({at, n, v = 0.5}) => (
  <Sequence from={Math.max(0, Math.round(at))} durationInFrames={60} layout="none"><Audio src={staticFile(`sfx/${n}.wav`)} volume={v} /></Sequence>
);
export const Music: React.FC<{n: string; total: number; v?: number}> = ({n, total, v = 0.14}) => {
  return <Audio src={staticFile(`sfx/elyaweb-original-${n}.wav`)} loop volume={(f) => interpolate(f, [0, 15, total - 30, total], [0, v, v, 0], clamp)} />;
};
