import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';
import {Bg, Captions, Chip, Frame, Music, Outro, Phone, Sfx, Tag, Words, type Line} from '../kit/ui';
import {C, FONT} from '../kit/theme';
import {backOut, prog} from '../kit/anim';
import {Icon} from '../kit/Icon';

export const V2_LINES: Line[] = [
  {from: 0, to: 2.6, text: 'كم يكلف تصميم موقع إلكتروني؟', hide: true},
  {from: 2.8, to: 6.2, text: 'الجواب الصريح: يعتمد على أربعة أشياء.', hl: ['أربعة']},
  {from: 6.4, to: 9.2, text: 'عدد الصفحات: صفحة وحدة غير خمس صفحات.', hl: ['الصفحات:']},
  {from: 9.4, to: 12.4, text: 'المميزات: حجز، منيو، أو متجر وسلة.', hl: ['المميزات:']},
  {from: 12.6, to: 15.4, text: 'الهوية والمحتوى: شعار، صور، ونصوص.', hl: ['الهوية']},
  {from: 15.6, to: 18.2, text: 'واللغة: عربي بس، أو عربي وإنجليزي.', hl: ['واللغة:']},
  {from: 18.6, to: 23.0, text: 'وانتبه للتكاليف الجانبية: الدومين السنوي، والاستضافة، وعدد التعديلات.', hl: ['الجانبية:']},
  {from: 23.4, to: 28.2, text: 'عشان كذا في elyaweb الأسعار واضحة، والباقات تبدأ من 499 ريال.', hl: ['499', 'واضحة،']},
  {from: 28.4, to: 32.0, text: 'وتقدر تحسب تكلفة موقعك بنفسك قبل ما تراسلنا.', hl: ['تحسب']},
  {from: 32.2, to: 35.2, text: 'الحاسبة موجودة بالرابط في البايو.', hide: true},
];
export const V2_SEC = 36;

const Tile: React.FC<{icon: string; title: string; sub: string; at: number; x: number; y: number; lit: number}> = ({icon, title, sub, at, x, y, lit}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, 16, backOut);
  const l = prog(f, lit, 10);
  return (
    <div dir="rtl" style={{position: 'absolute', left: x, top: y, width: 410, height: 330, borderRadius: 40, padding: 34, background: l > 0.5 ? C.lav : 'rgba(43,13,61,.9)', color: l > 0.5 ? C.night : C.ivory, border: `2px solid ${C.lav}33`, opacity: p, scale: String((0.7 + 0.3 * p) * (1 + 0.04 * Math.sin(l * Math.PI))), boxShadow: l > 0.5 ? `0 0 80px ${C.glow}66` : 'none', fontFamily: FONT}}>
      <Icon n={icon} s={86} c={l > 0.5 ? C.violet : C.lav} />
      <div style={{fontSize: 52, fontWeight: 700, marginTop: 26}}>{title}</div>
      <div style={{fontSize: 32, opacity: 0.75, marginTop: 8, lineHeight: 1.35}}>{sub}</div>
    </div>
  );
};

const Hidden: React.FC<{icon: string; text: string; at: number; y: number}> = ({icon, text, at, y}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, 14, backOut);
  return (
    <div dir="rtl" style={{position: 'absolute', top: y, left: 150, right: 150, height: 150, borderRadius: 32, background: 'rgba(43,13,61,.92)', border: `2px dashed ${C.gold}88`, display: 'flex', alignItems: 'center', gap: 28, padding: '0 34px', fontFamily: FONT, color: C.ivory, fontSize: 48, fontWeight: 600, opacity: p, translate: `${(1 - p) * 120}px 0`}}>
      <span style={{width: 92, height: 92, borderRadius: 24, background: `${C.gold}26`, color: C.gold, display: 'grid', placeItems: 'center'}}><Icon n={icon} s={54} /></span>{text}
    </div>
  );
};

const PriceTag: React.FC = () => {
  const f = useCurrentFrame();
  const p = prog(f, 0, 18, backOut);
  const swing = Math.sin(f / 7) * 8 * (1 - prog(f, 10, 40));
  return (
    <div style={{position: 'absolute', top: 330, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
      <div style={{rotate: `${-8 + swing}deg`, scale: String(p), transformOrigin: 'top center', background: C.gold, color: C.night, borderRadius: '30px 90px 90px 30px', padding: '36px 70px 36px 90px', fontFamily: FONT, fontWeight: 700, fontSize: 120, display: 'flex', alignItems: 'center', gap: 26, boxShadow: '0 30px 70px rgba(0,0,0,.5)'}} dir="rtl">
        <span style={{width: 40, height: 40, borderRadius: '50%', background: C.night}} />؟ ر.س
      </div>
    </div>
  );
};

export const V2Cost: React.FC = () => {
  const {fps} = useVideoConfig();
  const s = (x: number) => Math.round(x * fps);
  const T = s(V2_SEC);
  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <Bg accent={C.gold} />
      <Music n="bright" total={T} />
      <Sequence from={0} durationInFrames={s(2.9)}>
        <PriceTag />
        <Words lines={['كم يكلف تصميم', 'موقع إلكتروني؟']} hl={['يكلف']} hlColor={C.gold} size={104} top={760} stagger={3} len={s(2.9)} />
      </Sequence>
      <Sfx at={0} n="whoosh" v={0.5} />
      <Sfx at={s(0.3)} n="ding" v={0.3} />
      <Sequence from={s(2.8)} durationInFrames={s(15.6)}>
        <Words lines={['يعتمد على 4 أشياء']} hl={['4']} hlColor={C.lav} size={78} top={250} stagger={3} />
        <Tile icon="layers" title="الصفحات" sub="صفحة وحدة أو موقع كامل" at={s(0.8)} lit={s(3.6)} x={550} y={430} />
        <Tile icon="puzzle" title="المميزات" sub="حجز، منيو، متجر وسلة" at={s(1.0)} lit={s(6.6)} x={120} y={430} />
        <Tile icon="palette" title="الهوية" sub="شعار، صور، ونصوص" at={s(1.2)} lit={s(9.8)} x={550} y={790} />
        <Tile icon="globe" title="اللغة" sub="عربي، أو عربي وإنجليزي" at={s(1.4)} lit={s(12.8)} x={120} y={790} />
      </Sequence>
      <Sfx at={s(2.8)} n="whoosh" v={0.45} />
      {[3.6, 3.8, 4.0, 4.2].map((t) => <Sfx key={t} at={s(t)} n="tick" v={0.4} />)}
      {[6.4, 9.4, 12.6, 15.6].map((t) => <Sfx key={t} at={s(t)} n="pop" v={0.55} />)}
      <Sequence from={s(18.4)} durationInFrames={s(5.0)}>
        <Words lines={['التكاليف الجانبية']} hl={['الجانبية']} hlColor={C.gold} size={80} top={300} stagger={3} />
        <Hidden icon="globe" text="الدومين (سنوي)" at={s(0.9)} y={500} />
        <Hidden icon="server" text="الاستضافة" at={s(1.9)} y={690} />
        <Hidden icon="repeat" text="عدد التعديلات" at={s(2.9)} y={880} />
        <Tag text="اسأل عنها قبل ما تبدأ أي مشروع" top={1090} at={s(3.2)} />
      </Sequence>
      <Sfx at={s(18.4)} n="whoosh" v={0.45} />
      {[19.3, 20.3, 21.3].map((t) => <Sfx key={t} at={s(t)} n="click" v={0.5} />)}
      <Sequence from={s(23.3)} durationInFrames={s(4.95)}>
        <Phone src="rec/v19-pricing.mp4" trim={0.6} w={520} y={360} tilt={4} />
        <Chip text="تبدأ من 499 ر.س" icon="tag" at={s(1.6)} x={70} y={560} color={C.gold} size={46} />
        <Chip text="كل شي مكتوب" at={s(2.6)} x={560} y={960} />
      </Sequence>
      <Sfx at={s(23.3)} n="whoosh" v={0.5} />
      <Sfx at={s(24.9)} n="ding" v={0.35} />
      <Sequence from={s(28.2)} durationInFrames={s(4.0)}>
        <Phone src="rec/v20-order.mp4" trim={0.8} w={520} y={360} tilt={-4} />
        <Chip text="احسبها بنفسك" icon="calc" at={s(0.8)} x={600} y={600} color={C.lav} />
      </Sequence>
      <Sfx at={s(28.2)} n="whoosh" v={0.5} />
      <Sequence from={s(32.1)}>
        <Outro line1="احسب تكلفة موقعك" line2="الحاسبة بالرابط في البايو" cta="واتساب 0558821176" />
      </Sequence>
      <Sfx at={s(32.1)} n="riser" v={0.25} />
      <Captions lines={V2_LINES} />
      <Frame total={T} />
    </AbsoluteFill>
  );
};
