// «٣ ثواني»: three real seconds. Take one: a heavy page, pop-ups, and the customer is gone (the zero is a dot). Everything runs backwards.
// Take two: the same three seconds, one clear page: they saw, they understood, they ordered.
const T = window.T = { a: 1.10, out: 4.10, rew: 5.20, b: 6.24, done: 9.24, say: 9.62, close: 11.62, logo: 12.02, end: 14.2 };
const RED = ['#ff8a76', '#ff3b2f', '#a80f12', '#5c0508'], GLD = ['#fff3d2', '#ecc98d', '#b98242', '#5f3a14'];
/* the clock of take one: forward, then fast backwards */
const tau = (t) => t < T.rew ? t : mix(T.rew - .55, T.a - .02, eio(P(t, T.rew, T.b - T.rew - .06)));
/* one digit = 22 thin copies behind each other, so it has a real side when it turns */
const NL = 22, DG = ['٣', '٢', '١'];
$('#dk').innerHTML = DG.map((d, i) => `<div class="dg" id="d${i}">${[...Array(NL)].map((_, k) => `<i style="transform:translateZ(${-(NL - 1 - k) * 6}px)">${d}</i>`).join('')}</div>`).join('');
$('#ds').innerHTML = [...Array(60)].map((_, i) => { const a = i * 6 * Math.PI / 180, r0 = i % 5 ? 462 : 440, r1 = 492; return `<line x1="${(Math.sin(a) * r0).toFixed(1)}" y1="${(-Math.cos(a) * r0).toFixed(1)}" x2="${(Math.sin(a) * r1).toFixed(1)}" y2="${(-Math.cos(a) * r1).toFixed(1)}" stroke-width="${i % 5 ? 6 : 11}" stroke-linecap="round"/>`; }).join('') + '<line id="hand" x1="0" y1="-430" x2="0" y2="-520" stroke-width="16" stroke-linecap="round"/>';
const TK = [...$('#ds').querySelectorAll('line')];
$('#bg').innerHTML = '<i class="abs" style="width:1900px;height:1900px;left:-410px;top:-20px;border-radius:50%"></i>';
/* take one: the page itself, then what jumps in front of it */
$('#P1').innerHTML = `<div class="abs" style="inset:0 0 auto 0;height:150px;background:#fff"></div><div class="sk" style="right:50px;top:50px;width:220px;height:52px"></div><div class="sk" style="left:50px;top:42px;width:68px;height:68px;border-radius:18px"></div>
<div id="sh" class="abs" style="left:0;top:150px;width:1080px;height:1770px"><div class="abs" id="slow" style="left:0;top:0;width:1080px;height:792px;background:#c9ced7;overflow:hidden"><img src="img/slow.jpg" id="sl" style="width:1080px;position:absolute;left:0;top:0"></div><div class="sk" style="right:50px;top:850px;width:760px;height:72px"></div><div class="sk" style="right:50px;top:950px;width:560px;height:72px"></div><div class="sk" style="right:50px;top:1080px;width:980px;height:34px"></div><div class="sk" style="right:50px;top:1136px;width:900px;height:34px"></div><div class="sk" style="right:50px;top:1192px;width:940px;height:34px"></div><div class="sk" style="right:50px;top:1290px;width:480px;height:420px"></div><div class="sk" style="left:50px;top:1290px;width:480px;height:420px"></div></div><div class="abs" id="bar" style="left:0;top:0;height:10px;background:#2f6bff"></div>`;
const PP = [
  [.34, 60, 1470, 960, -2, '<b>نستخدم ملفات الارتباط</b><span>اقرأ السياسة قبل ما تكمّل</span><u>موافق</u><u class="g">إعدادات</u>'],
  [1.10, 170, 560, 760, 3, '<em>×</em><b>اشترك في النشرة</b><span>اكتب بريدك أول</span><u>اشترك</u>'],
  [1.52, 70, 250, 820, -3, '<em>×</em><b>حمّل التطبيق</b><span>التصفح أفضل من التطبيق</span>'],
  [1.90, 260, 1010, 760, 2, '<b>تسمح بالإشعارات؟</b><u>سماح</u><u class="g">لا</u>'],
  [2.16, 40, 760, 720, -4, '<em>×</em><b>سجّل دخولك أول</b><span>وبعدين تشوف القائمة</span>'],
  [2.38, 330, 1250, 700, 4, '<em>×</em><b>لحظة، لا تطلع!</b><span>باقي شوي ويكمّل التحميل</span>'],
  [2.56, 90, 420, 880, 1, '<em>×</em><b>أكمل بياناتك</b><span>الاسم، الجوال، المدينة…</span>'] ];
$('#P1f').innerHTML = PP.map((p, i) => `<div class="pp" id="q${i}" style="left:${p[1]}px;top:${p[2]}px;width:${p[3]}px">${p[5]}</div>`).join('');
/* take two: the same burger on a page made for it */
$('#p2bg').innerHTML = `<div class="abs" style="inset:0;background:#140604"></div><i class="abs" id="am" style="width:2000px;height:2000px;left:-460px;top:-90px;border-radius:50%;background:radial-gradient(circle,rgba(232,120,40,.78),rgba(170,50,16,.42) 34%,transparent 64%)"></i>`;
$('#P2f').innerHTML = `<div class="abs" id="rib" style="left:0;right:0;top:0;height:112px;background:#1d0b2b;text-align:center;line-height:112px;font-size:33px;font-weight:300">نموذج تصميم من <b style="font-weight:600">elyaweb</b> · علامة خيالية للعرض</div>
<i class="abs" id="shd" style="left:150px;top:1190px;width:780px;height:90px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.75),transparent)"></i><img class="abs" id="bg1" src="img/burger.png" style="width:900px;left:90px;top:520px">
<div class="ln" id="h1" style="top:1218px;font-size:96px;font-weight:800"></div><div class="ln" id="h2" style="top:1350px;font-size:46px;font-weight:300;color:#f4d9b8"></div>
<div class="abs" id="btn" style="left:190px;top:1362px;width:700px;height:168px;border-radius:84px;background:linear-gradient(170deg,#ffd98f,#f0a23a 60%,#d67a1c);color:#2a0e04;font-weight:800;font-size:74px;display:flex;align-items:center;justify-content:center"><span id="bt">أبي هذا</span></div>`;
const WD = [['ثقيل…', 0], ['زحمة…', 1], ['طلع', 2]];
$('#A').innerHTML = `<div class="ln" id="a0" style="top:128px;font-size:126px;font-weight:300"></div><div class="ln" id="a1" style="top:1336px;font-size:138px;font-weight:800"></div><div class="ln" id="lab" style="top:180px;font-size:190px;font-weight:800"></div><div class="ln" id="gone" style="top:1130px;font-size:170px;font-weight:800"></div><div class="ln" id="again" style="top:1330px;font-size:132px;font-weight:500"></div>`;
put($('#a0'), ['قدّامك'], () => ''); put($('#a1'), ['ثواني'], () => ''); put($('#gone'), ['الزبون', 'طلع'], (i) => i ? '' : 'font-weight:300'); put($('#again'), ['نعيدها…'], () => 'background:rgba(14,4,8,.95);border-radius:120px;padding:18px 74px 34px;box-shadow:0 0 0 3px rgba(236,201,141,.55),0 30px 80px rgba(0,0,0,.45)');
put($('#h1'), ['برجر', 'على', 'الفحم'], () => ''); put($('#h2'), ['لحم', 'طازج', '·', 'خبز', 'اليوم', '·', 'توصيل', 'وجلسات'], () => 'margin:0 .1em');
$('#E').innerHTML = `<div class="ln" id="e1" style="top:560px;font-size:128px;font-weight:300"></div><div class="ln" id="e2" style="top:740px;font-size:128px;font-weight:300"></div><div class="ln" id="e3" style="top:960px;font-size:176px;font-weight:800;color:#e8c58c"></div>`;
put($('#e1'), ['نفس', 'الزبون'], (i) => i ? 'font-weight:700' : ''); put($('#e2'), ['نفس', 'الثواني'], (i) => i ? 'font-weight:700' : ''); put($('#e3'), ['موقع', 'ثاني'], () => ''); put($('#f1'), ['إيليا', 'تصمّم', 'أول', '٣', 'ثواني'], (i) => i > 1 ? 'font-weight:700;color:#e8c58c' : '');
const paint = (i, C, a = 1) => { const L = $('#d' + i).children; for (let k = 0; k < NL; k++) { const e = L[k]; if (k === NL - 1) { e.style.background = `linear-gradient(168deg,${C[0]} 18%,${C[1]} 46%,${C[2]} 86%)`; e.style.webkitBackgroundClip = 'text'; e.style.color = 'transparent'; } else { const m = k / (NL - 1); e.style.color = k === NL - 2 ? C[0] : k % 3 ? C[3] : C[2]; } } };
let last = '';
window.subs = (t) => (t > T.out - .02 && t < T.out + .5) || (t > T.rew && t < T.b + .4) || (t > T.close && t < T.logo + .4) ? 11 : [0, T.a, T.a + 1, T.a + 2, T.b + 1, T.b + 2, T.done].some((s) => t > s - .04 && t < s + .34) ? 9 : 5;
window.render = (t) => {
  const s1 = t < T.b - .02, x = s1 ? tau(t) : t, rewind = t > T.rew && s1, warm = sm(P(t, T.rew + .1, .7));
  const live = s1 ? cl((x - T.a) / 3, 0, 1) : cl((t - T.b) / 3, 0, 1), sec = s1 ? (x < T.a ? 0 : Math.min(2, Math.floor(live * 3))) : Math.min(2, Math.floor(live * 3)), zero = s1 ? x >= T.out : t >= T.done;
  const C = warm > .5 ? GLD : RED, base = s1 ? T.a : T.b, gold = warm;
  const hits = [0, T.a, T.a + 1, T.a + 2, T.out, T.b, T.b + 1, T.b + 2, T.done], hk = Math.max(...hits.map((h) => t >= h ? Math.exp(-(t - h) * 6) : 0));
  /* light */
  const I = $('#bg').firstChild; I.style.background = gold > .5 ? 'radial-gradient(circle,rgba(150,84,226,.60),rgba(90,34,150,.28) 38%,transparent 64%)' : 'radial-gradient(circle,rgba(230,30,24,.62),rgba(120,8,14,.30) 36%,transparent 62%)'; I.style.opacity = (t > T.out && t < T.rew ? .16 + .5 * Math.exp(-(t - T.out) * 5) : t >= T.close && t < T.logo ? .25 : .62 + .38 * hk).toFixed(3); I.style.transform = `translate(${Math.sin(t * .9) * 60}px,${Math.cos(t * .8) * 60}px) scale(${1 + .10 * hk})`;
  /* take one */
  const p1 = s1 && x > T.a - .02 && x < T.out + .62; show($('#P1'), p1); show($('#P1f'), p1);
  if (p1) {
    const u = x - T.a, inn = eo5(P(u, 0, .34)), k = P(x, T.out, .20), fl = ei(P(x, T.out + .14, .36)), g = eio(k), sc = mix(mix(1.12, 1, inn), .62, g), tf = `translateY(${(-fl * 2700 - g * 0).toFixed(1)}px) rotate(${(-fl * 9 - g * 2).toFixed(2)}deg) scale(${sc.toFixed(4)})`, br = `${(g * 110).toFixed(1)}px`;
    for (const q of ['#P1', '#P1f']) { const e = $(q); e.style.transform = tf; e.style.clipPath = g > 0 ? `inset(0 round ${br})` : `circle(${mix(200, 1250, inn)}px at 50% 48.4%)`; e.style.opacity = 1; }
    $('#P1').style.filter = `brightness(${.97 - .05 * hk})`;
    $('#bar').style.width = [0, 180, 300, 420, 640, 660, 700][Math.min(6, Math.floor(u * 2.2))] + 'px'; const rows = Math.floor(cl(u / 2.9) * 13) / 13; $('#sl').style.clipPath = `inset(0 0 ${(1 - rows * .74) * 100}% 0)`; $('#sl').style.filter = 'saturate(.55) contrast(.9)';
    $('#sh').style.transform = `translateY(${(u > 1.10 ? 150 : 0) + (u > 1.52 ? 110 : 0) - (u > 1.9 ? 190 : 0) + (u > 2.38 ? 130 : 0)}px)`;
    PP.forEach((p, i) => { const e = $('#q' + i), b = P(u, p[0], .22), s = back(b, 2.2); show(e, b > 0); e.style.transform = `rotate(${p[4]}deg) scale(${Math.max(0, s)})`; });
  }
  /* take two */
  const p2 = t >= T.b - .02 && t < T.close + .2; show($('#P2'), p2); show($('#P2f'), p2);
  if (p2) {
    const u = t - T.b, inn = eo5(P(u, 0, .50)), out = eio(P(t, T.done + .20, .42)), clip = out > 0 ? `circle(${mix(1250, 0, out)}px at 50% 48.4%)` : `circle(${mix(60, 1250, inn)}px at 50% 48.4%)`; $('#P2').style.clipPath = clip; $('#P2f').style.clipPath = clip;
    $('#am').style.transform = `scale(${1 + .08 * hk + u * .03})`; $('#rib').style.transform = `translateY(${-(1 - eo(P(u, .15, .3))) * 120}px)`;
    const b1 = back(P(u, .04, .52), 1.25), dr = u * 8, up = eio(P(u, .92, .5)), pr = Math.sin(P(u, 2.42, .22) * Math.PI); const bz = mix(.35, 1, b1) * mix(1, .90, up) + u * .012 - pr * .03; $('#bg1').style.transform = `translateY(${mix(900, 0, b1) - up * 96 - dr}px) rotate(${mix(-16, -2.5, b1) + u * 1.1}deg) scale(${bz})`; $('#shd').style.opacity = cl(b1) * .9; $('#shd').style.transform = `translateY(${-up * 118}px) scale(${bz})`;
    [...$('#h1').children].forEach((e, i) => { arrive(e, P(u, .98 + i * .09, .28), 60, 20); }); [...$('#h2').children].forEach((e, i) => arrive(e, P(u, 1.24 + i * .045, .24), 30, 10, 8));
    const bk = back(P(u, 1.98, .32), 1.7), mv = eio(P(u, 1.92, .34)), press = P(u, 2.46, .10), rel = P(u, 2.56, .16), btn = $('#btn'), sq = 1 - .09 * Math.sin((press - rel) * Math.PI / 2); $('#h1').style.transform = `translateY(${-mv * 14}px)`; $('#h1').style.opacity = 1; $('#h2').style.opacity = 1 - mv; const mo = eio(P(u, 2.62, .30)), wd = mix(700, 168, mo); btn.style.width = wd + 'px'; btn.style.left = 540 - wd / 2 + 'px'; btn.style.top = '1362px'; btn.style.opacity = u > 1.98 ? 1 : 0; btn.style.transform = `scale(${Math.max(.01, bk) * sq})`; btn.style.boxShadow = `0 ${30 * sq}px 70px rgba(0,0,0,.5),0 0 ${80 * (press - rel) + 30}px rgba(255,180,80,${.35 + .5 * (press - rel)}),inset 0 3px 0 rgba(255,255,255,.6)`; $('#bt').style.opacity = 1 - cl(mo * 3); $('#bt').style.whiteSpace = 'nowrap';
  }
  /* the dial: sixty marks light up as the second runs; it spins back in the rewind */
  const dOn = t < T.done + .3 && !(t > T.out + .12 && t < T.rew); show($('#dial'), dOn);
  if (dOn) {
    const f = zero ? 1 : (live * 3) % 1 || 0, on = t < T.a ? 60 * eo(P(t, .02, .5)) : f * 60, ds = $('#ds'), key = [Math.round(on * 4), C === GLD, s1 && x > T.a, t < T.a].join(); const pale = s1 && x > T.a && x < T.out + .1;
    TK.forEach((l, i) => { if (i === 60) { l.setAttribute('stroke', C === GLD ? (pale ? '#b98242' : C[0]) : pale ? '#ff3b2f' : C[0]); l.setAttribute('transform', `rotate(${on * 6})`); return; } const lit = i <= on; l.setAttribute('stroke', lit ? (pale && C === GLD ? '#b98242' : C[1]) : pale ? 'rgba(40,46,60,.28)' : 'rgba(255,255,255,.20)'); });
    const k = t < .5 ? eo5(P(t + .04, 0, .45)) : 1, z = P(t, T.out, .12); ds.style.transformOrigin = '540px 930px'; ds.style.transform = `translateY(${s1 && t < T.a + .3 ? 0 : 0}px) scale(${mix(1.35, 1, k) * (1 + .035 * hk) * (1 - z * (s1 && !rewind ? 1 : 0))})`; ds.style.opacity = t > T.done ? 1 - P(t, T.done, .2) : 1; $('#dial').style.opacity = pale && x > T.a + 1.05 ? .9 : 1;
  }
  /* the digits: each second a new one swings in */
  const kc = warm > .5 ? 'g' : 'r'; if (kc !== last) { [0, 1, 2].forEach((i) => paint(i, C)); last = kc; }
  const vis = !zero && t < T.done && !(t > T.out && t < T.rew + .1); show($('#D'), vis || (t >= T.out && t < T.out + .16));
  if (vis || (t >= T.out && t < T.out + .16)) {
    const u = s1 ? (x < T.a ? t : x - T.a - sec) : t - T.b - sec;
    DG.forEach((_, i) => { const e = $('#d' + i), cur = i === sec, prev = i === sec - 1 && u < .22 && !rewind; show(e, cur || prev); if (!cur && !prev) return; let ry, z = 0, sc = 1, o = 1, rx = 0;
      if (cur) { const first = t < .6 && i === 0, k = first ? eo5(P(t + .05, 0, .5)) : i === 0 && (s1 ? x < T.a + .4 : true) && !rewind ? 1 : eo5(P(u, 0, .46)); ry = mix(i ? 105 : first ? -48 : 0, -17 + u * 13, k); sc = first ? mix(1.5, 1, k) : mix(.86, 1, k); rx = 4 - u * 5; if (rewind) { ry = -17 + (x - T.a) * 13 % 30; } }
      else { const k = ei(P(u, 0, .2)); ry = -4 - 105 * k; sc = 1 - .1 * k; o = 1 - k; }
      const pop = 1 + .05 * hk, zz = zero ? ei(P(t, T.out, .15)) : 0; e.style.opacity = o; e.style.transform = `translate3d(0,0,${z}px) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) scale(${(sc * pop * (1 - .94 * zz) * (s1 && x > T.a ? .80 : !s1 ? .92 : .86)).toFixed(4)})`; });
    const dim = t >= T.b ? mix(1, .46, eio(P(u, .20, .24))) : 1; $('#D').style.filter = (dim < 1 ? `brightness(${dim.toFixed(3)}) sepia(${((1 - dim) * .9).toFixed(3)}) saturate(${(1 + (1 - dim) * 2).toFixed(3)}) ` : '') + (s1 && x > T.a ? 'drop-shadow(0 26px 40px rgba(60,6,8,.38))' : 'drop-shadow(0 30px 60px rgba(0,0,0,.45))'); $('#D').style.transform = t >= T.b ? `translateY(${-215 * eo(P(t, T.b + .02, .5))}px)` : t < T.a + .3 ? `translateY(${-100 * (1 - eio(P(t, T.a - .06, .32)))}px)` : 'none'; $('#dial').style.transform = $('#D').style.transform;
  }
  /* the zero is a dot: it stays alone in the dark, turns gold, and starts the clock again; at the end it is the tick */
  { const d = $('#dot'), a = t >= T.out + .10 && t < T.rew + .16, b = t >= T.b + 2.90 && t < T.logo; show(d, a || b); const cc = t < T.rew - .42 ? '#ff3b2f' : '#ecc98d';
    if (a) { const k = back(P(t, T.out + .10, .26), 2), bt = Math.exp(-((t - T.out - .62) % .9 + .9) % .9 * 7) * .12, g = eio(P(t, T.rew - .04, .2)), r = 62 * k * (1 + bt) * (1 + g * 2.4); d.style.cssText = `position:absolute;display:block;border-radius:50%;left:${540 - r}px;top:${930 - r}px;width:${2 * r}px;height:${2 * r}px;background:${cc};opacity:${1 - g};box-shadow:0 0 90px 10px ${cc}66`; }
    if (b) { const m = eio(P(t, T.done - .06, .44)), c = ei(P(t, T.close, .34)), r = mix(84, 150, back(m, 1.4)) * (1 - .86 * c), y = mix(mix(1446, 360, m), 860, c); d.style.cssText = `position:absolute;display:block;border-radius:50%;left:${540 - r}px;top:${y - r}px;width:${2 * r}px;height:${2 * r}px;background:linear-gradient(165deg,#fff0c8,#ecc98d 50%,#c98f45);box-shadow:0 0 120px 10px rgba(236,190,110,${.35 + .3 * hk})`; const ck = eo(P(t, T.b + 2.92, .26)); d.innerHTML = `<svg viewBox="-50 -50 100 100" style="position:absolute;inset:0;width:100%;height:100%;opacity:${1 - c}"><path d="M-22 2 L-6 18 L24 -16" fill="none" stroke="#2a0e04" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="70" stroke-dashoffset="${70 * (1 - ck)}"/></svg>`; } else d.innerHTML = ''; }
  /* words */
  const a0 = t < T.a + .12; show($('#a0'), a0); show($('#a1'), a0); if (a0) { const o = 1 - P(t, T.a - .05, .14), k = eo5(P(t + .07, 0, .4)), e0 = $('#a0'), e1 = $('#a1'); e0.style.opacity = e1.style.opacity = o * cl(k * 1.4); e0.style.transform = `translateY(${-(1 - k) * 90}px)`; e1.style.transform = `translateY(${(1 - k) * 120}px)`; }
  { const L = $('#lab'), on2 = t >= T.b && t < T.done + .25, on1 = s1 && x >= T.a && x < T.out + .02 && !rewind; show(L, on1 || on2); if (on1 || on2) { const u = on1 ? x - T.a - sec : Math.min(t, T.done - .001) - T.b - sec, w = on1 ? ['ثقيل…', 'زحمة…', 'وين القائمة؟'][sec] : ['شاف', 'فهم', 'طلب'][sec], k = eo5(P(u, .03, .26)); L.textContent = w; L.style.fontSize = (on1 ? [170, 170, 136][sec] : 200) + 'px'; L.style.top = on1 ? '184px' : '150px'; L.style.color = on1 ? '#1b0a0c' : '#fff'; L.style.textShadow = on1 ? '0 0 50px rgba(255,255,255,.95),0 0 24px #fff' : '0 10px 50px rgba(20,4,0,.6)'; L.style.opacity = cl(k * 1.5) * (1 - P(t, T.done + .02, .2) * (on2 ? 1 : 0)); L.style.transform = `scale(${mix(1.45, 1, k)})`; L.style.filter = k < .98 ? `blur(${(1 - k) * 14}px)` : 'none'; } }
  { const g = $('#gone'), on = t > T.out + .2 && t < T.rew + .1; show(g, on); if (on) [...g.children].forEach((e, i) => { arrive(e, P(t, T.out + .30 + i * .16, .28), -50, 20); const o = P(t, T.rew - .40, .22); if (o > 0) { e.style.opacity = 1 - o; e.style.filter = `blur(${o * 10}px)`; } }); const r = $('#again'), o2 = t > T.rew - .34 && t < T.b + .06; show(r, o2); if (o2) { arrive(r.children[0], P(t, T.rew - .32, .24), 0, 40); const q = P(t, T.b - .14, .16); if (q > 0) r.children[0].style.opacity = 1 - q;  } }
  const eOn = t > T.say - .05 && t < T.logo; show($('#E'), eOn);
  if (eOn) { const o = ei(P(t, T.close - .02, .26)); [['#e1', 0], ['#e2', .38], ['#e3', .86]].forEach(([s, d]) => [...$(s).children].forEach((e, i) => { if (s === '#e3') { const k = eo5(P(t, T.say + d, .3)); e.style.opacity = cl(k * 1.5); e.style.transform = `scale(${mix(1.6, 1, k)})`; e.style.filter = k < .98 ? `blur(${(1 - k) * 16}px)` : 'drop-shadow(0 0 40px rgba(236,190,110,.35))'; } else arrive(e, P(t, T.say + d + i * .10, .28)); if (o > 0) { e.style.opacity = 1 - o; e.style.filter = `blur(${o * 14}px)`; } })); }
  const lOn = t > T.logo - .02; show($('#F'), lOn);
  if (lOn) { const w = t - T.logo, lo = $('#logo'), le = eo5(P(w, 0, .55)); lo.style.opacity = cl(w * 7); lo.style.transform = `scale(${mix(.2, 1, le) + Math.max(0, w) * .012})`; lo.style.filter = `blur(${((1 - le) * 22).toFixed(2)}px) drop-shadow(0 0 ${(70 * Math.exp(-Math.max(0, w) * 2.4) + 18).toFixed(1)}px rgba(240,196,124,.42))`; [...$('#f1').children].forEach((e, i) => arrive(e, P(w, .30 + i * .12, .32), -60, 24)); }
  const fl = t >= T.b && t < T.b + .5 ? .55 * Math.exp(-(t - T.b) * 13) : t >= T.logo ? .12 * Math.exp(-(t - T.logo) * 10) : t < .2 ? .35 * Math.exp(-t * 22) : 0; $('#flash').style.background = t < 1 ? '#ff5a45' : '#fff0d0'; $('#flash').style.opacity = fl.toFixed(3); show($('#flash'), fl > .004);
};
(async () => { await document.fonts.load('800 100px Alexandria', '٣٢١'); await document.fonts.ready; await decode(); window.count = 0; window.ready = 1; })();
