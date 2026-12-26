import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';
import {Bg, Captions, Card, Chip, Frame, Music, Outro, Phone, Sfx, Tag, Words, type Line} from '../kit/ui';
import {C, FONT} from '../kit/theme';
import {backOut, prog} from '../kit/anim';
import {Icon} from '../kit/Icon';

export const V1_LINES: Line[] = [
  {from: 0, to: 2.6, text: 'ليه عملاء مطعمك ما يكملون الطلب؟', hide: true},
  {from: 2.8, to: 7.0, text: 'إذا عندك مطعم، فيه ثلاث أشياء ممكن تخلي العميل يطلع قبل ما يطلب.', hl: ['ثلاث']},
  {from: 7.2, to: 9.8, text: 'أول شي: المنيو مو واضح.', hl: ['المنيو']},
  {from: 10.0, to: 12.8, text: 'ثاني شي: العميل ما يلقى الأسعار بسهولة.', hl: ['الأسعار']},
  {from: 13.0, to: 15.8, text: 'وثالث شي: طريقة التواصل معقدة.', hl: ['التواصل']},
  {from: 16.2, to: 19.6, text: 'تخيّل لو كل هالأشياء موجودة بموقع واحد…', hl: ['واحد…']},
  {from: 19.8, to: 24.5, text: 'مرتب، سهل الاستخدام، ويعكس هوية مطعمك.', hl: ['هوية']},
  {from: 24.8, to: 28.0, text: 'مثل هالنموذج اللي صممناه في إيليا.', hl: ['إيليا.']},
  {from: 28.3, to: 31.0, text: 'شوف نماذج تصاميمنا من الرابط بالبايو.', hide: true},
];
export const V1_SEC = 32;

/* an intentionally messy menu — illustrative only */
const MessyMenu: React.FC = () => {
  const f = useCurrentFrame();
  const p = prog(f, 0, 18, backOut);
  const items = ['مشويات مشكل', 'كبسة', 'سلطة', 'شوربة اليوم', 'عصير', 'مندي', 'حلى', 'برياني', 'فطاير', 'شاي'];
  return (
    <div style={{position: 'absolute', left: 190, top: 430, width: 700, height: 820, rotate: `${-5 + (1 - p) * 10}deg`, opacity: p, scale: String(0.7 + 0.3 * p), background: '#efe7d6', borderRadius: 10, boxShadow: '0 40px 80px rgba(0,0,0,.5)', padding: 34, fontFamily: 'serif', color: '#5b4a3a', overflow: 'hidden'}} dir="rtl">
      <div style={{fontSize: 46, fontWeight: 700, color: '#a0522d', textAlign: 'center', letterSpacing: 0}}>~ قائمة الطعام ~</div>
      <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '10px 14px', marginTop: 20}}>
        {items.map((t, i) => (
          <div key={i} style={{fontSize: [22, 15, 19, 13, 24, 16, 14, 21, 17, 12][i], color: ['#5b4a3a', '#c0392b', '#2e7d32', '#6d4c41', '#1565c0'][i % 5], rotate: `${(i % 3) - 1}deg`, lineHeight: 1.1}}>{t} {i % 3 === 0 ? '…' : ''}<br /><span style={{fontSize: 11, opacity: 0.7}}>{i % 4 === 0 ? '٤٥' : ''} اسأل الكاشير</span></div>
        ))}
      </div>
      <div style={{marginTop: 24, height: 210, borderRadius: 8, background: 'linear-gradient(135deg,#bba98a,#8d7a5b)', filter: 'blur(3px)'}} />
      <div style={{marginTop: 18, fontSize: 14, lineHeight: 1.3}}>للطلب: تواصل معنا على الرقم المكتوب خلف المنيو أو زورونا بالفرع أو راسلونا على الحساب… الأسعار قابلة للتغيير. الإضافات بسعر إضافي. *يطبق الشروط</div>
      <div style={{position: 'absolute', bottom: 30, left: 34, fontSize: 12, opacity: 0.6}}>٠٥٠٠٠٠٠٠٠٠ / ٠١١٠٠٠٠٠٠</div>
    </div>
  );
};

const BigThree: React.FC = () => {
  const f = useCurrentFrame();
  const p = prog(f, 0, 14, backOut);
  return <div style={{position: 'absolute', right: 120, top: 330, width: 230, height: 230, borderRadius: '50%', background: C.red, color: C.night, display: 'grid', placeItems: 'center', fontFamily: FONT, fontWeight: 700, fontSize: 150, scale: String(p), rotate: `${(1 - p) * -40}deg`, boxShadow: `0 0 0 16px ${C.red}33`}}>3</div>;
};

export const V1Restaurant: React.FC = () => {
  const {fps} = useVideoConfig();
  const s = (x: number) => Math.round(x * fps);
  const T = s(V1_SEC);
  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <Bg accent="#e2683c" />
      <Music n="warm" total={T} />
      {/* A — hook */}
      <Sequence from={0} durationInFrames={s(2.9)}>
        <div style={{position: 'absolute', top: 400, left: 0, right: 0, display: 'flex', justifyContent: 'center', color: C.red}}><HookIcon /></div>
        <Words lines={['ليه عملاء مطعمك', 'ما يكملون الطلب؟']} hl={['يكملون']} hlColor={C.red} size={104} top={720} stagger={3} len={s(2.9)} />
      </Sequence>
      <Sfx at={0} n="whoosh" v={0.5} />
      <Sfx at={s(0.5)} n="error" v={0.25} />
      {/* B — messy menu + 3 */}
      <Sequence from={s(2.8)} durationInFrames={s(4.4)}>
        <MessyMenu />
        <Tag text="مثال توضيحي لمنيو غير مرتب" top={1270} at={8} />
        <Sequence from={s(1.9)}><BigThree /></Sequence>
      </Sequence>
      <Sfx at={s(2.8)} n="whoosh" v={0.45} />
      <Sfx at={s(4.7)} n="pop" v={0.6} />
      {/* C — three problems, then flip to solutions */}
      <Sequence from={s(7.1)} durationInFrames={s(12.7)}>
        <Card icon="menu" title="المنيو مو واضح" sub="أقسام متداخلة وخط صغير" at={s(0.1)} solveAt={s(9.3)} solved={{title: 'منيو مرتب بأقسام', sub: 'صور وتفاصيل من الجوال'}} y={420} />
        <Card icon="tag" title="الأسعار مخفية" sub="العميل يدور السعر وما يلقاه" at={s(2.9)} solveAt={s(9.8)} solved={{title: 'السعر قدامك', sub: 'جنب كل طبق بوضوح'}} y={650} />
        <Card icon="chat" title="التواصل معقد" sub="رقم بدون رابط ولا طريقة طلب" at={s(5.9)} solveAt={s(10.3)} solved={{title: 'طلب بضغطة', sub: 'زر واتساب أو حجز مباشر'}} y={880} />
        <Sequence from={s(9.1)}><Words lines={['بموقع واحد']} hl={['واحد']} hlColor={C.green} size={84} top={1130} stagger={4} /></Sequence>
      </Sequence>
      <Sfx at={s(7.2)} n="error" v={0.3} />
      <Sfx at={s(10.0)} n="error" v={0.3} />
      <Sfx at={s(13.0)} n="error" v={0.3} />
      <Sfx at={s(16.4)} n="ding" v={0.35} />
      <Sfx at={s(16.9)} n="ding" v={0.3} />
      <Sfx at={s(17.4)} n="ding" v={0.3} />
      {/* E — real demo on phone */}
      <Sequence from={s(19.8)} durationInFrames={s(8.5)}>
        <Phone src="rec/v02-restaurant-menu.mp4" trim={0.4} w={540} y={330} />
        <Chip text="منيو واضح" at={s(0.8)} x={70} y={520} />
        <Chip text="الأسعار ظاهرة" icon="tag" at={s(1.8)} x={600} y={830} />
        <Chip text="حجز وطلب سهل" icon="chat" at={s(2.8)} x={80} y={1110} />
        <Tag text="نموذج تصميم من elyaweb · الاسم والأسعار خيالية" top={1290} at={s(0.5)} />
      </Sequence>
      <Sfx at={s(19.8)} n="whoosh" v={0.5} />
      <Sfx at={s(20.6)} n="pop" v={0.5} />
      <Sfx at={s(21.6)} n="pop" v={0.5} />
      <Sfx at={s(22.6)} n="pop" v={0.5} />
      {/* F — outro */}
      <Sequence from={s(28.2)}>
        <Outro line1="شوف نماذج تصاميمنا" line2="الرابط في البايو" cta="elyaweb-studio.pages.dev" />
      </Sequence>
      <Sfx at={s(28.2)} n="riser" v={0.25} />
      <Captions lines={V1_LINES} />
      <Frame total={T} />
    </AbsoluteFill>
  );
};

const HookIcon: React.FC = () => {
  const f = useCurrentFrame();
  const p = prog(f, 0, 16, backOut);
  const slide = prog(f, 22, 18);
  return (
    <div style={{width: 230, height: 230, borderRadius: 60, background: `${C.red}22`, display: 'grid', placeItems: 'center', scale: String(p)}}>
      <div style={{translate: `${slide * -50}px 0`, opacity: 1 - slide * 0.6}}><Icon n="exit" s={130} w={1.8} /></div>
    </div>
  );
};
