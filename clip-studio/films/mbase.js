// Small shared kit for the motion films (m02…): easing, words that arrive one by one, simple helpers. Every film is a pure function of time.
const $ = (s, r = document) => r.querySelector(s), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k, P = (t, a, d) => cl((t - a) / d);
const eo = (k) => 1 - Math.pow(1 - cl(k), 3), eo5 = (k) => 1 - Math.pow(1 - cl(k), 5), ei = (k) => Math.pow(cl(k), 3), eio = (k) => { k = cl(k); return k < .5 ? 8 * k ** 4 : 1 - 8 * (1 - k) ** 4; }, sm = (k) => { k = cl(k); return k * k * (3 - 2 * k); }, qn = (k) => { k = cl(k); return k * k * k * (k * (6 * k - 15) + 10); };
const back = (k, c = 1.6) => { k = cl(k); return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const spring = (x, f = 2.1, d = 6.5) => x <= 0 ? 0 : 1 - Math.exp(-d * x) * Math.cos(2 * Math.PI * f * x);
const rng = (seed) => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const show = (el, on) => { el.style.display = on ? 'block' : 'none'; };
const put = (el, words, extra = () => '') => { el.innerHTML = words.map((w, i) => `<span style="display:inline-block;margin:0 .13em;${extra(i)}">${w}</span>`).join(''); };
const arrive = (el, k, dx = -70, dy = 26, bl = 14) => { const e = eo(k); el.style.opacity = cl(k * 1.8).toFixed(3); el.style.transform = `translate(${((1 - e) * dx).toFixed(2)}px,${((1 - e) * dy).toFixed(2)}px)`; el.style.filter = k < 1 && bl * (1 - e) > .3 ? `blur(${(bl * (1 - e)).toFixed(1)}px)` : 'none'; };
const decode = () => Promise.all([...document.images].map((i) => i.decode().catch(() => { throw new Error('image ' + i.src); })));
