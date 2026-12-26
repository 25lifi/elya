/* elyaweb — renders data.js content into pages. Each block runs only if its container exists. */
(() => {
'use strict';
const D = document, E = window.Elya, DATA = window.ELYA_DATA; if (!E || !DATA) return;
const $ = id => D.getElementById(id);
const t = E.tr, esc = E.esc, I = E.icon, ar = () => E.lang === 'ar';
const L = (a, e) => ar() ? a : e;
const planName = p => `${p.name} (${L(p.ar, p.name)}) — ${p.from ? L('تبدأ من ','from ') : ''}${E.money(p.price)}`.replace(` (${p.name})`, '');
const byId = (arr, id) => arr.find(x => x.id === id);

const planCard = (p, full) => `<article class="card plan ${p.feat ? 'feat' : ''}" id="plan-${p.id}" data-r>
  ${p.feat ? `<span class="tag" style="align-self:flex-start">${L('مناسبة للشركات والعيادات','Great for companies & clinics')}</span>` : ''}
  <div class="pname"><b>${p.name}</b><span class="faint small">${L(p.ar, '')}</span></div>
  <div class="price">${p.from ? `<small>${L('تبدأ من','From')}</small>` : ''}<b>${E.fmt(p.price)}</b><small>${L('ريال','SAR')}</small></div>
  <p class="tl">${esc(t(p.tag))}</p>
  ${full ? `<p class="small mut" style="margin:0">${esc(t(p.for))}</p>
  <dl class="specs">
    <div><dt>${L('الصفحات','Pages')}</dt><dd>${esc(t(p.pages))}</dd></div>
    <div><dt>${L('المدة','Time')}</dt><dd>${esc(t(p.time))}</dd></div>
    <div><dt>${L('التعديلات','Revisions')}</dt><dd>${esc(t(p.rev))}</dd></div>
    <div><dt>${L('الدعم','Support')}</dt><dd>${esc(t(p.support))}</dd></div>
    <div><dt>${L('الاستضافة','Hosting')}</dt><dd>${L('مجانية برابط فرعي','Free, sub-address')}</dd></div>
  </dl>` : ''}
  <ul>${(full ? t(p.f) : t(p.f).slice(0, 3)).map(x => `<li>${I('check')}<span>${esc(x)}</span></li>`).join('')}</ul>
  <div class="acts">
    <a class="btn ${p.feat ? '' : 'ghost'} sm" ${E.waAttr({plan: planName(p), cost: (p.from ? L('تبدأ من ','from ') : '') + E.money(p.price)})}>${I('wa')}<span>${L('اطلب هذي الباقة','Order this package')}</span></a>
    ${full ? `<a class="link small" href="order.html?plan=${p.id}" style="justify-content:center">${L('احسبها مع الإضافات','Price it with add-ons')} ${I('arrow','arr')}</a>` : ''}
  </div>
</article>`;

// Gallery: the live showroom (demos3d/src/site/showroom.jsx) takes this container over.
// Until it loads (or if it cannot), visitors still get every site as a plain, working link.
const demoRow = (d, i) => `<li class="sr-item on" data-id="${d.id}" style="--acc:${d.accent}"><a class="sr-hit" href="demos/${d.id}/"><span class="sr-n lat">${String(i + 1).padStart(2, '0')}</span><span class="sr-name">${esc(L(d.name, d.en))}<small class="lat">${esc(L(d.en, d.name))}</small></span><span class="sr-cat">${esc(t(d.cat))}</span></a></li>`;

function filters(el, grid){
  el.innerHTML = DATA.sectors.map(([id, a, e], i) => `<button class="chip" type="button" data-f="${id}" aria-pressed="${i === 0}">${L(a, e)}</button>`).join('');
  el.onclick = ev => {
    const b = ev.target.closest('[data-f]'); if (!b) return;
    el.querySelectorAll('[data-f]').forEach(x => x.setAttribute('aria-pressed', x === b));
    grid.querySelectorAll('.wk').forEach(w => { w.hidden = !(b.dataset.f === 'all' || w.dataset.sector === b.dataset.f); if (!w.hidden) w.classList.add('in'); });
  };
}

function render(){
  if ($('offer-rows')){
    const ids = ['essential','signature','prestige','commerce'];
    $('offer-rows').innerHTML = ids.map((id, i) => { const p = byId(DATA.plans, id); return `<a class="orow" href="pricing.html#plan-${id}" data-r style="transition-delay:${i * .05}s">
      <span class="n">0${i + 1}</span><h3>${esc(t(p.tag))}</h3><p>${esc(t(p.for))}</p>
      <div class="price">${p.from ? `<small>${L('تبدأ من','From')}</small>` : ''}<b>${E.fmt(p.price)}</b><small>${L('ريال','SAR')}</small></div>
      <svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></a>`; }).join('');
  }
  if ($('plans')) $('plans').innerHTML = DATA.plans.map(p => planCard(p, true)).join('');
  if ($('plans-mini')) $('plans-mini').innerHTML = DATA.plans.map(p => planCard(p, false)).join('');
  if ($('compare')){
    const cell = v => v === 1 ? I('check') : v === 0 ? `<span class="no">—</span>` : esc(t(v));
    $('compare').innerHTML = `<thead><tr><th scope="col">${L('المقارنة','Compare')}</th>${DATA.plans.map(p => `<th scope="col">${p.name}</th>`).join('')}</tr></thead>
      <tbody>${DATA.compare.map(([lab, vals]) => `<tr><th scope="row">${esc(t(lab))}</th>${vals.map(v => `<td>${cell(v)}</td>`).join('')}</tr>`).join('')}</tbody>`;
  }
  if ($('addons')){
    const c = DATA.calc;
    $('addons').innerHTML = [
      `<li><span>${L('صفحة إضافية','Extra page')}</span><b>${E.money(c.perPage)}</b></li>`,
      `<li><span>${L('لغة ثانية (عربي + إنجليزي)','Second language (AR + EN)')}</span><b>${L('+25% من السعر','+25% of price')}</b></li>`,
      ...c.features.map(f => `<li><span>${esc(t(f))}</span><b>${E.money(f.add)}</b></li>`),
      ...c.care.filter(x => x.m).map(x => `<li><span>${L('صيانة شهرية','Monthly care')} — ${esc(t(x))}</span><b>${E.money(x.m)} / ${L('شهر','mo')}</b></li>`)
    ].join('');
  }
  if ($('always')) $('always').innerHTML = t(DATA.always).map(x => `<li>${I('check')}<span>${esc(x)}</span></li>`).join('');
  if ($('notincl')) $('notincl').innerHTML = t(DATA.notIncl).map(x => `<li>${I('minus')}<span>${esc(x)}</span></li>`).join('');
  D.querySelectorAll('[data-showroom]').forEach(el => {
    if (el.dataset.on) return;   // the live showroom owns it from here on
    const ids = (el.dataset.ids || '').split(',').filter(Boolean);
    el.innerHTML = `<ol class="sr-list">${(ids.length ? ids.map(id => byId(DATA.demos, id)) : DATA.demos).map(demoRow).join('')}</ol>`;
  });
  if ($('svc-list')){
    $('svc-list').innerHTML = DATA.services.map((s, i) => `<article class="svc-row" id="${s.id}" data-r>
      <button class="svc-head" type="button" aria-expanded="false" aria-controls="svc-${s.id}"><span class="n">${String(i + 1).padStart(2, '0')}</span><span class="t">${esc(t(s))}</span>
        <span class="p">${s.from ? `${L('تبدأ من','From')} <b>${E.fmt(s.from)}</b> ${L('ريال','SAR')}` : L('حسب النطاق','By scope')}</span><span class="x">${I('plus')}</span></button>
      <div class="svc-more" id="svc-${s.id}"><div>
        <div><p>${esc(t(s.d))}</p><p class="ex">${L('مثال: ','Example: ')}${esc(t(s.ex))}</p><p class="ex">${L('تناسب: ','Best for: ')}${esc(t(s.who))}</p>
          <div class="acts"><a class="btn sm wa" ${E.waAttr({addons: t(s), extra: L('حاب أستفسر عن خدمة: ','Asking about: ') + t(s)})}>${I('wa')}<span>${L('اسأل عنها واتساب','Ask on WhatsApp')}</span></a>${s.demo ? `<a class="btn ghost sm" href="work.html#${s.demo}">${L('شوف مثال حي','See a live example')}</a>` : ''}</div></div>
        <ul class="ticks small">${t(s.f).map(x => `<li>${I('check')}<span>${esc(x)}</span></li>`).join('')}</ul>
      </div></div></article>`).join('');
  }
  const faqHtml = list => list.map(([q, a]) => `<details><summary>${esc(t(q))}</summary><p>${esc(t(a))}</p></details>`).join('');
  if ($('faq-list')) $('faq-list').innerHTML = faqHtml(DATA.faq);
  if ($('faq-mini')) $('faq-mini').innerHTML = faqHtml(DATA.faq.slice(0, 5));
  if ($('compose')) compose();
  D.dispatchEvent(new CustomEvent('elya:rendered'));
}

function compose(){
  const f = $('compose'), sel = f.querySelector('#c-plan'), out = f.querySelector('#c-out'), go = f.querySelector('#c-go');
  const keep = sel.value;
  sel.innerHTML = `<option value="">${L('مو متأكد — ساعدوني أختار','Not sure — help me choose')}</option>` + DATA.plans.map(p => `<option value="${p.id}">${esc(planName(p))}</option>`).join('');
  sel.value = keep;
  const upd = () => {
    const p = byId(DATA.plans, sel.value);
    const o = {act: f.querySelector('#c-act').value.trim(), plan: p ? planName(p) : '', cost: p ? (p.from ? L('تبدأ من ','from ') : '') + E.money(p.price) : '', extra: f.querySelector('#c-msg').value.trim()};
    out.value = E.waText(o); go.href = E.waLink(o);
  };
  f.oninput = upd; upd();
  f.querySelector('#c-copy').onclick = () => E.copy(out.value);
}

D.addEventListener('click', e => { const b = e.target.closest('[data-copy]'); if (b) E.copy(b.dataset.copy); });
D.addEventListener('elya:lang', render);
render();
})();
