// written words of the 3D films (m17…): window.CAPS = [[from, to, "words, *the heavy ones*", size, "a small line under them"]…], window.SCRIM(t) = how dark the top stays between them, window.INK(n) = another colour for the n-th one (on a light picture), window.HALO = a light edge behind those (when something dark passes under them). window.render(t) draws the moment t
const cl = u => Math.max(0, Math.min(1, u)), out = u => 1 - (1 - cl(u)) ** 4, inn = u => cl(u) ** 3, sm = u => (u = cl(u), u * u * (3 - 2 * u));
const C = window.CAPS, E = C.map(([a, b, s, z, sub], n) => { const d = document.createElement('div'); d.className = 'cap'; d.style.fontSize = z + 'px'; let on = false;
  for (const w of s.split(' ')) { const m = document.createElement('span'), i = document.createElement('i'); let x = w; if (x[0] == '*') { on = true; x = x.slice(1); } const off = x.endsWith('*'); if (off) x = x.slice(0, -1); i.textContent = x; i.className = on ? 'b' : ''; if (off) on = false; m.appendChild(i); d.appendChild(m); }
  if (sub) { const u = document.createElement('b'); u.className = 'sub'; u.textContent = sub; d.appendChild(u); }
  const ink = window.INK && window.INK(n); if (ink) { d.style.color = ink; d.style.filter = window.HALO || 'none'; if (sub) d.lastChild.style.color = ink; }
  document.body.appendChild(d); return d; });
window.render = t => {
  let k = 0;
  C.forEach(([a, b], n) => { const d = E[n], v = t >= a && t <= b + .28; d.style.display = v ? 'block' : 'none'; if (!v) return;
    [...d.children].forEach((m, j) => { if (m.className == 'sub') { const v = out((t - a - .30) / .5); m.style.opacity = v * (1 - inn((t - b) / .2)); m.style.transform = `translateY(${(1 - v) * 26}px)`; return; } const u = out((t - a - j * .085) / .5), o = inn((t - b - j * .02) / .24), i = m.firstChild; i.style.transform = `translateY(${(1 - u) * 105 - o * 60}%)`; i.style.opacity = cl((t - a - j * .085) / .16) * (1 - o); });
    k = Math.max(k, sm((t - a) / .4) * (1 - sm((t - b) / .28))); });
  document.getElementById('scrim').style.opacity = Math.max(k * (window.DIM ? window.DIM(t) : 1), window.SCRIM(t));
};
