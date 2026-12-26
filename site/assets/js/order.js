/* elyaweb — order wizard + cost calculator. Runs in the browser only; nothing is sent
   unless the visitor taps the WhatsApp button (which opens WhatsApp with a ready message). */
(() => {
'use strict';
const D = document, E = window.Elya, DATA = window.ELYA_DATA, F = D.getElementById('order-form'); if (!E || !DATA || !F) return;
const C = DATA.calc, t = E.tr, esc = E.esc, I = E.icon, L = (a, e) => E.lang === 'ar' ? a : e;
const q = new URLSearchParams(location.search);
const st = { act:'', actOther:'', type:'brand', pages:3, lang:'ar', pal:'', feats:new Set(), budget:'', design:'', care:'none', notes:'' };
const pd = q.get('demo') && DATA.demos.find(d => d.id === q.get('demo'));
const pp = q.get('plan') && C.types.find(x => x.plan === q.get('plan'));
const DEMO_ACT = {italian:'restaurant',restaurant:'restaurant',burger:'restaurant',cafe:'cafe',sweets:'sweets',perfume:'perfume',abaya:'abaya',jewelry:'jewelry',flowers:'flowers',furniture:'store',salon:'salon',dental:'clinic',gym:'gym',estate:'estate',build:'build',tech:'company',travel:'travel'};
if (pd){ st.design = pd.id; st.act = DEMO_ACT[pd.id] || ''; const ty = C.types.find(x => x.plan === pd.plan); if (ty) st.type = ty.id; }
if (pp) st.type = pp.id;
st.pages = C.types.find(x => x.id === st.type).pages;

const type = () => C.types.find(x => x.id === st.type);
const feats = () => C.features.filter(f => !(f.skip || []).includes(st.type) && (!f.only || f.only.includes(st.type)));
function calc(){
  const ty = type(), extra = Math.max(0, st.pages - ty.pages), pagesCost = extra * C.perPage;
  const biFree = ty.id === 'business';
  const bi = st.lang === 'two' && !biFree ? Math.round((ty.base + pagesCost) * C.bilingual) : 0;
  const fs = feats().filter(f => st.feats.has(f.id));
  const total = ty.base + pagesCost + bi + fs.reduce((s, f) => s + f.add, 0);
  const care = C.care.find(c => c.id === st.care);
  return { ty, extra, pagesCost, bi, biFree, fs, total, care, from: ty.id === 'store' || ty.id === 'custom' };
}
const opt = (name, val, label, checked, type = 'radio', sub = '') => `<label class="opt"><input type="${type}" name="${name}" value="${esc(val)}" ${checked ? 'checked' : ''}><span>${label}${sub ? ` <small>${sub}</small>` : ''}</span></label>`;

function build(){
  const plan = id => DATA.plans.find(p => p.id === id);
  F.innerHTML = `
  <fieldset class="q"><legend><i>1</i>${L('وش نشاطك؟','What’s your business?')}</legend>
    <div class="opts">${C.acts.map(([id, a, e]) => opt('act', id, L(a, e), st.act === id)).join('')}</div>
    <div class="field" ${st.act === 'other' ? '' : 'hidden'} id="act-other"><label for="act-o">${L('اكتب نشاطك','Describe your business')}</label><input type="text" id="act-o" maxlength="60" value="${esc(st.actOther)}" autocomplete="off"></div></fieldset>
  <fieldset class="q"><legend><i>2</i>${L('وش نوع الموقع؟','What kind of site?')}</legend>
    <div class="opts cards">${C.types.map(x => { const p = plan(x.plan); return opt('type', x.id, `<b>${esc(t(x))}</b><small>${p.name} · ${p.from ? L('من ','from ') : ''}${E.money(x.base)}</small>`, st.type === x.id); }).join('')}</div></fieldset>
  <fieldset class="q"><legend><i>3</i>${L('كم صفحة تحتاج؟','How many pages?')}</legend>
    <p class="hint" id="pages-hint"></p>
    <div class="stepper"><button type="button" data-pg="-1" aria-label="${L('أقل','Fewer')}">−</button><output id="pages-out" aria-live="polite">${st.pages}</output><button type="button" data-pg="1" aria-label="${L('أكثر','More')}">+</button></div></fieldset>
  <fieldset class="q"><legend><i>4</i>${L('لغة الموقع','Site language')}</legend>
    <div class="opts">${opt('lang', 'ar', L('عربي فقط','Arabic only'), st.lang === 'ar')}${opt('lang', 'en', L('إنجليزي فقط','English only'), st.lang === 'en')}${opt('lang', 'two', L('عربي + إنجليزي','Arabic + English'), st.lang === 'two', 'radio', '<span id="bi-note"></span>')}</div></fieldset>
  <fieldset class="q"><legend><i>5</i>${L('الألوان اللي تحبها','Colours you like')}</legend>
    <div class="opts">${C.palettes.map(([id, n, cs]) => opt('pal', id, `${cs ? `<span class="sw">${cs.map(c => `<i style="background:${c}"></i>`).join('')}</span>` : ''}${L(n, {plum:'Rich purple',sand:'Warm sand',green:'Natural green',navy:'Formal navy',black:'Black & gold',bright:'Bold colours',pink:'Soft pink',mine:'My brand colours'}[id])}`, st.pal === id)).join('')}</div></fieldset>
  <fieldset class="q"><legend><i>6</i>${L('خدمات إضافية (اختياري)','Add-ons (optional)')}</legend>
    <div class="opts cards" id="feats"></div></fieldset>
  <fieldset class="q"><legend><i>7</i>${L('ميزانيتك التقريبية','Your rough budget')}</legend>
    <div class="opts">${C.budgets.map(([id, a, e]) => opt('budget', id, L(a, e), st.budget === id)).join('')}</div><p class="hint" id="budget-hint" style="margin:0"></p></fieldset>
  <fieldset class="q"><legend><i>8</i>${L('تصميم أعجبك من نماذجنا (اختياري)','A demo you liked (optional)')}</legend>
    <div class="field"><label class="sr" for="design">${L('التصميم المفضل','Preferred design')}</label><select id="design"><option value="">${L('بدون — صمموا لي شي جديد','None — design something new')}</option>${DATA.demos.map(d => `<option value="${d.id}" ${st.design === d.id ? 'selected' : ''}>${esc(L(d.name, d.en))} — ${esc(t(d.cat))}</option>`).join('')}</select></div>
    <div class="field"><label for="notes">${L('ملاحظات (اختياري)','Notes (optional)')}</label><textarea id="notes" maxlength="400" placeholder="${L('مثال: عندي شعار جاهز وأبي الموقع قبل رمضان. لا تكتب بيانات حساسة.','e.g. I already have a logo. Please don’t include sensitive data.')}">${esc(st.notes)}</textarea></div></fieldset>
  <fieldset class="q" style="border:0"><legend><i>9</i>${L('صيانة شهرية بعد الإطلاق (اختياري)','Monthly care after launch (optional)')}</legend>
    <div class="opts">${C.care.map(c => opt('care', c.id, esc(t(c)), st.care === c.id, 'radio', c.m ? `${E.money(c.m)}/${L('شهر','mo')}` : '')).join('')}</div></fieldset>`;
  feat(); update();
  const pr = D.getElementById('order-presets');
  if (pr) pr.innerHTML = PRESETS.map((x, i) => `<button type="button" class="chip" data-preset="${i}">${I(x.icon)}<span>${L(x.ar, x.en)}</span></button>`).join('');
}
// Quick starts: fill the usual choices for a kind of business. Prices still come from the same listed numbers.
const PRESETS = [
  {icon:'cup', ar:'مطعم أو كافيه', en:'Restaurant or café', act:'restaurant', type:'brand', feats:['menu','booking']},
  {icon:'bag', ar:'متجر إلكتروني', en:'Online store', act:'store', type:'store', feats:[]},
  {icon:'building', ar:'شركة أو عيادة', en:'Company or clinic', act:'company', type:'business', feats:['booking']},
  {icon:'land', ar:'صفحة وحدة لحملة', en:'One page for a campaign', act:'', type:'landing', feats:[]}
];
D.addEventListener('click', e => {
  const b = e.target.closest('[data-preset]'); if (!b) return; const x = PRESETS[+b.dataset.preset];
  st.act = x.act; st.type = x.type; st.pages = type().pages; st.feats.clear(); x.feats.forEach(id => { if (feats().some(f => f.id === id)) st.feats.add(id); });
  build(); D.querySelectorAll('[data-preset]').forEach(c => c.setAttribute('aria-pressed', c === D.querySelector(`[data-preset="${b.dataset.preset}"]`)));
  E.toast(L('عبّينا لك الاختيارات المعتادة، وتقدر تغيّر أي شي.', 'We filled the usual choices. Change anything you like.'));
});
function feat(){
  const box = D.getElementById('feats');
  box.innerHTML = feats().map(f => opt('feat', f.id, `<b>${esc(t(f))}</b><small>+ ${E.money(f.add)}</small>`, st.feats.has(f.id), 'checkbox')).join('');
}
const budgetMax = {'<1000':999,'1000-2000':2000,'2000-4000':4000,'>4000':Infinity};
function summary(){
  const r = calc(), ty = r.ty;
  const actL = st.act === 'other' ? (st.actOther || L('نشاط آخر','Other')) : ((C.acts.find(a => a[0] === st.act) || [,'',''])[E.lang === 'ar' ? 1 : 2]);
  const plan = DATA.plans.find(p => p.id === ty.plan);
  const d = DATA.demos.find(x => x.id === st.design);
  const pal = C.palettes.find(p => p[0] === st.pal);
  const langL = {ar:L('عربي','Arabic'), en:L('إنجليزي','English'), two:L('عربي + إنجليزي','Arabic + English')}[st.lang];
  const cost = (r.from ? L('تبدأ من ','from ') : '') + E.money(r.total);
  const rows = [
    [`${plan.name} — ${t(ty)}`, E.money(ty.base)],
    ...(r.extra ? [[L(`${r.extra} صفحة إضافية`, `${r.extra} extra page(s)`), E.money(r.pagesCost)]] : []),
    ...(st.lang === 'two' ? [[L('لغة ثانية','Second language'), r.biFree ? L('مشمولة','Included') : E.money(r.bi)]] : []),
    ...r.fs.map(f => [t(f), E.money(f.add)])
  ];
  const addons = r.fs.map(f => t(f));
  if (st.lang === 'two') addons.unshift(L('عربي + إنجليزي','Arabic + English'));
  const extra = [
    L(`عدد الصفحات: ${st.pages}`, `Pages: ${st.pages}`),
    L(`اللغة: ${langL}`, `Language: ${langL}`),
    pal ? L(`الألوان: ${pal[1]}`, `Colours: ${pal[0]}`) : '',
    st.budget ? L(`الميزانية: ${(C.budgets.find(b => b[0] === st.budget) || [])[1]}`, `Budget: ${(C.budgets.find(b => b[0] === st.budget) || [])[2]}`) : '',
    r.care.m ? L(`الصيانة الشهرية: ${t(r.care)} (${E.money(r.care.m)}/شهر)`, `Monthly care: ${t(r.care)} (${E.money(r.care.m)}/mo)`) : '',
    st.notes ? L(`ملاحظات: ${st.notes}`, `Notes: ${st.notes}`) : ''
  ].filter(Boolean).join('\n');
  const msg = { act: actL, plan: `${plan.name} — ${t(ty)}`, design: d ? `${d.name} / ${d.en}` : L('تصميم جديد','A new design'), addons: addons.join('، ') || L('لا يوجد','None'), cost, extra };
  return { r, rows, cost, msg };
}
function update(){
  const ty = type();
  st.pages = Math.min(ty.max, Math.max(ty.pages, st.pages));
  D.getElementById('pages-out').value = st.pages; D.getElementById('pages-out').textContent = st.pages;
  D.getElementById('pages-hint').textContent = ty.max === 1 ? L('صفحة الهبوط صفحة واحدة طويلة بأقسام.','A landing page is one long page with sections.') : L(`الباقة تشمل ${ty.pages} صفحات، وكل صفحة زيادة بـ${E.money(C.perPage)}.`, `Includes ${ty.pages} pages; each extra page is ${E.money(C.perPage)}.`);
  F.querySelectorAll('[data-pg]').forEach(b => b.disabled = (b.dataset.pg < 0 ? st.pages <= ty.pages : st.pages >= ty.max));
  const bn = D.getElementById('bi-note'); if (bn) bn.textContent = ty.id === 'business' ? L('مشمولة','included') : '+25%';
  const s = summary(), r = s.r;
  D.getElementById('sum-total').textContent = E.fmt(r.total);
  D.getElementById('sum-from').textContent = r.from ? L('تبدأ من','From') : '';
  D.getElementById('sum-rows').innerHTML = s.rows.map(([a, b]) => `<li><span>${esc(a)}</span><b>${esc(b)}</b></li>`).join('') + (r.care.m ? `<li><span>${L('صيانة شهرية (منفصلة)','Monthly care (separate)')}</span><b>${E.money(r.care.m)}/${L('شهر','mo')}</b></li>` : '');
  const bh = D.getElementById('budget-hint');
  bh.textContent = st.budget && r.total > budgetMax[st.budget] ? L('التقدير أعلى من ميزانيتك. جرّب تقلل الصفحات أو الإضافات، أو اكتب لنا ونقترح عليك بداية أبسط.','The estimate is above your budget. Try fewer pages or add-ons, or message us and we’ll suggest a simpler start.') : '';
  const link = E.waLink(s.msg);
  D.querySelectorAll('[data-order-wa]').forEach(a => a.href = link);
  D.getElementById('mbar-total').textContent = (r.from ? L('من ','from ') : '') + E.money(r.total);
  D.getElementById('sum-msg').value = E.waText(s.msg);
  // 3D preview (assets/css/fx.css .sum-3d): pages, colours, add-ons and language shape the little site
  const pal = C.palettes.find(p => p[0] === st.pal);
  window.ELYA_ORDER = {pages: st.pages, pal: pal && pal[2] ? pal[2] : null, feats: r.fs.length + (r.care.m ? 1 : 0), two: st.lang === 'two', type: st.type};
  D.dispatchEvent(new CustomEvent('elya:order', {detail: window.ELYA_ORDER}));
}
F.addEventListener('change', e => {
  const n = e.target.name, v = e.target.value;
  if (n === 'act'){ st.act = v; D.getElementById('act-other').hidden = v !== 'other'; }
  else if (n === 'type'){ st.type = v; st.pages = type().pages; [...st.feats].forEach(id => { if (!feats().some(f => f.id === id)) st.feats.delete(id); }); feat(); }
  else if (n === 'lang') st.lang = v;
  else if (n === 'pal') st.pal = v;
  else if (n === 'feat') e.target.checked ? st.feats.add(v) : st.feats.delete(v);
  else if (n === 'budget') st.budget = v;
  else if (n === 'care') st.care = v;
  else if (e.target.id === 'design') st.design = v;
  update();
});
F.addEventListener('input', e => { if (e.target.id === 'act-o') st.actOther = e.target.value.trim(); if (e.target.id === 'notes') st.notes = e.target.value.trim(); if (e.target.id === 'act-o' || e.target.id === 'notes') update(); });
F.addEventListener('click', e => { const b = e.target.closest('[data-pg]'); if (b){ st.pages += +b.dataset.pg; update(); } });
D.getElementById('sum-copy').addEventListener('click', () => E.copy(D.getElementById('sum-msg').value));
D.getElementById('sum-reset').addEventListener('click', () => { Object.assign(st, {act:'', actOther:'', type:'brand', pages:3, lang:'ar', pal:'', budget:'', design:'', care:'none', notes:''}); st.feats.clear(); build(); scrollTo({top:0, behavior:E.REDUCED ? 'auto' : 'smooth'}); });
D.body.classList.add('has-mbar');
D.addEventListener('elya:lang', build);
build();
})();
