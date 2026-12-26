import React from 'react';
import {AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {Bg, Captions, Chip, Frame, Music, Outro, Phone, Sfx, Tag, Words, type Line} from '../kit/ui';
import {C, FONT} from '../kit/theme';
import {backOut, clamp, prog} from '../kit/anim';
import {Icon} from '../kit/Icon';

export const V3_LINES: Line[] = [
  {from: 0, to: 2.8, text: '3 أخطاء تخلي العملاء يطلعون من موقعك', hide: true},
  {from: 3.0, to: 5.6, text: 'الخطأ الأول: الموقع بطيء.', hl: ['بطيء.']},
  {from: 5.8, to: 9.0, text: 'العميل ما ينتظر. إذا الصفحة تأخرت، يرجع ويدور غيرك.', hl: ['ينتظر.']},
  {from: 9.4, to: 12.0, text: 'الخطأ الثاني: الموقع ما يناسب الجوال.', hl: ['الجوال.']},
  {from: 12.2, to: 15.4, text: 'خط صغير، وأزرار متلاصقة، وصفحة تحتاج تكبير.', hl: ['تكبير.']},
  {from: 15.8, to: 18.4, text: 'الخطأ الثالث: ما فيه خطوة واضحة.', hl: ['واضحة.']},
  {from: 18.6, to: 21.8, text: 'العميل مقتنع… بس ما يدري وين يطلب أو يحجز.', hl: ['وين']},
  {from: 22.2, to: 27.2, text: 'الحل: صفحة خفيفة، مصممة للجوال أول، وزر واضح يوصله لك مباشرة.', hl: ['الحل:']},
  {from: 27.4, to: 30.4, text: 'مثل نموذج الكافيه اللي صممناه.'},
  {from: 30.6, to: 33.4, text: 'تابعنا عشان نصائح أكثر لمشروعك.', hide: true},
];
export const V3_SEC = 34;

const Num: React.FC<{n: string; label: string}> = ({n, label}) => {
  const f = useCurrentFrame();
  const p = prog(f, 0, 14, backOut);
  return (
    <div dir="rtl" style={{position: 'absolute', top: 260, left: 110, right: 110, display: 'flex', alignItems: 'center', gap: 26, fontFamily: FONT, opacity: p, translate: `${(1 - p) * 80}px 0`}}>
      <span style={{width: 120, height: 120, borderRadius: 34, background: C.red, color: C.night, display: 'grid', placeItems: 'center', fontSize: 84, fontWeight: 700}}>{n}</span>
      <span style={{fontSize: 70, fontWeight: 700, color: C.ivory}}>{label}</span>
    </div>
  );
};

const Browser: React.FC<{children: React.ReactNode}> = ({children}) => {
  const f = useCurrentFrame();
  const p = prog(f, 4, 18, backOut);
  return (
    <div style={{position: 'absolute', left: 140, right: 140, top: 470, height: 760, borderRadius: 36, background: '#f4f1f7', overflow: 'hidden', boxShadow: '0 50px 100px rgba(0,0,0,.5)', opacity: p, scale: String(0.8 + 0.2 * p)}}>
      <div style={{height: 70, background: '#e1dbe8', display: 'flex', alignItems: 'center', gap: 14, padding: '0 26px'}}>{['#ff6b6b', '#f2c66d', '#3ddc97'].map((c) => <i key={c} style={{width: 20, height: 20, borderRadius: '50%', background: c}} />)}<div style={{flex: 1, height: 34, borderRadius: 17, background: '#fff', marginInlineStart: 20}} /></div>
      {children}
    </div>
  );
};

const Slow: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sec = Math.min(9, Math.floor(f / fps) + 1);
  const bar = interpolate(f, [0, 2 * fps, 5 * fps], [0, 0.35, 0.42], clamp);
  return (
    <Browser>
      <div style={{display: 'grid', placeItems: 'center', height: 690, fontFamily: FONT, color: '#6b5a78'}}>
        <div style={{textAlign: 'center'}}>
          <div style={{width: 130, height: 130, borderRadius: '50%', border: '12px solid #ddd3e6', borderTopColor: C.violet, rotate: `${f * 12}deg`, margin: '0 auto'}} />
          <div style={{width: 520, height: 18, borderRadius: 9, background: '#ddd3e6', marginTop: 60, overflow: 'hidden'}}><div style={{width: `${bar * 100}%`, height: '100%', background: C.violet}} /></div>
          <div style={{fontSize: 46, marginTop: 40, fontWeight: 600}} dir="rtl">جاري التحميل… <span style={{color: C.red}}>{sec} ث</span></div>
        </div>
      </div>
    </Browser>
  );
};

const Tiny: React.FC = () => {
  const f = useCurrentFrame();
  const z = prog(f, 40, 30);
  return (
    <div style={{position: 'absolute', left: 290, top: 450, width: 500, height: 840, borderRadius: 64, padding: 14, background: '#1a1020', boxShadow: '0 50px 100px rgba(0,0,0,.5)', opacity: prog(f, 0, 16)}}>
      <div style={{width: '100%', height: '100%', borderRadius: 52, background: '#fff', overflow: 'hidden', position: 'relative'}}>
        <div style={{scale: String(1 + z * 0.9), transformOrigin: '30% 40%', padding: 18}} dir="rtl">
          <div style={{height: 40, background: '#cfd8e3'}} />
          {Array.from({length: 22}).map((_, i) => <div key={i} style={{height: 7, margin: '9px 0', width: `${60 + ((i * 37) % 40)}%`, background: '#b9c2cc'}} />)}
          <div style={{display: 'flex', gap: 3, marginTop: 12}}>{['اطلب', 'احجز', 'تواصل', 'المنيو', 'العروض'].map((t) => <span key={t} style={{fontSize: 11, padding: '3px 5px', background: '#5a7da6', color: '#fff'}}>{t}</span>)}</div>
        </div>
        <div style={{position: 'absolute', left: 150, top: 300, color: C.violet, opacity: prog(f, 30, 10), rotate: '-20deg'}}><Icon n="hand" s={160} w={1.4} c="#3a2550" /></div>
      </div>
    </div>
  );
};

const NoCta: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Browser>
      <div dir="rtl" style={{padding: 40, fontFamily: FONT}}>
        <div style={{height: 46, width: '60%', background: '#cbbfd6', borderRadius: 8}} />
        {Array.from({length: 13}).map((_, i) => <div key={i} style={{height: 16, margin: '18px 0', width: `${70 + ((i * 29) % 30)}%`, background: '#ddd3e6', borderRadius: 6}} />)}
      </div>
      {[[180, 260, 20], [560, 420, 40], [330, 560, 60]].map(([x, y, at], i) => {
        const p = prog(f, at, 12, backOut);
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 110, height: 110, borderRadius: '50%', background: C.red, color: C.night, display: 'grid', placeItems: 'center', fontSize: 74, fontWeight: 700, scale: String(p), fontFamily: FONT}}>؟</div>;
      })}
    </Browser>
  );
};

export const V3Mistakes: React.FC = () => {
  const {fps} = useVideoConfig();
  const s = (x: number) => Math.round(x * fps);
  const T = s(V3_SEC);
  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <Bg accent={C.red} />
      <Music n="warm" total={T} />
      <Sequence from={0} durationInFrames={s(3.0)}>
        <Words lines={['3 أخطاء', 'تخلي العملاء', 'يطلعون من موقعك']} hl={['يطلعون', '3']} hlColor={C.red} size={104} top={600} stagger={3} len={s(3.0)} />
      </Sequence>
      <Sfx at={0} n="whoosh" v={0.5} />
      <Sfx at={s(0.15)} n="pop" v={0.6} />
      <Sequence from={s(2.95)} durationInFrames={s(6.3)}>
        <Num n="1" label="الموقع بطيء" />
        <Slow />
      </Sequence>
      <Sfx at={s(2.95)} n="whoosh" v={0.45} />
      <Sfx at={s(6.6)} n="error" v={0.3} />
      <Sequence from={s(9.25)} durationInFrames={s(6.45)}>
        <Num n="2" label="ما يناسب الجوال" />
        <Tiny />
        <Tag text="مثال توضيحي" top={1300} at={10} />
      </Sequence>
      <Sfx at={s(9.25)} n="whoosh" v={0.45} />
      <Sfx at={s(11.4)} n="error" v={0.3} />
      <Sequence from={s(15.7)} durationInFrames={s(6.4)}>
        <Num n="3" label="ما فيه خطوة واضحة" />
        <NoCta />
      </Sequence>
      <Sfx at={s(15.7)} n="whoosh" v={0.45} />
      {[16.4, 17.0, 17.7].map((t) => <Sfx key={t} at={s(t)} n="pop" v={0.45} />)}
      <Sequence from={s(22.1)} durationInFrames={s(8.5)}>
        <Phone src="rec/v03-cafe.mp4" trim={0.4} w={520} y={330} tilt={-4} />
        <Chip text="خفيف وسريع" icon="bolt" at={s(0.6)} x={600} y={500} />
        <Chip text="مصمم للجوال" icon="phone" at={s(1.8)} x={70} y={800} />
        <Chip text="زر واضح" icon="cursor" at={s(3.0)} x={620} y={1080} />
        <Tag text="نموذج تصميم من elyaweb · الاسم خيالي" top={1280} at={s(0.4)} />
      </Sequence>
      <Sfx at={s(22.1)} n="whoosh" v={0.5} />
      {[22.7, 23.9, 25.1].map((t) => <Sfx key={t} at={s(t)} n="ding" v={0.28} />)}
      <Sequence from={s(30.5)}>
        <Outro line1="تابعنا عشان نصائح أكثر لمشروعك" line2="ونماذج تصاميمنا بالرابط في البايو" />
      </Sequence>
      <Sfx at={s(30.5)} n="riser" v={0.25} />
      <Captions lines={V3_LINES} />
      <Frame total={T} />
    </AbsoluteFill>
  );
};
