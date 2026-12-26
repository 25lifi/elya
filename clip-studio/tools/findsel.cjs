// Find a CSS path for the elements that carry a text (to aim a scroll or a click at them when filming a page).
// usage: node tools/findsel.cjs URL "text" ["text2"…]     env COOKIES='a=b;c=d', MOBILE=1 for a phone-sized page
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch({proxy: process.env.HTTPS_PROXY ? {server: process.env.HTTPS_PROXY} : undefined});
  const m = !!process.env.MOBILE, url = process.argv[2];
  const c = await b.newContext({viewport: m ? {width: 390, height: 786} : {width: 1280, height: 720}, isMobile: m, hasTouch: m, locale: 'ar-SA', timezoneId: 'Asia/Riyadh', colorScheme: 'dark'});
  if (process.env.COOKIES) await c.addCookies(process.env.COOKIES.split(';').map((kv) => ({name: kv.split('=')[0], value: kv.split('=')[1], domain: new URL(url).hostname, path: '/'})));
  const p = await c.newPage(); await p.goto(url, {waitUntil: 'domcontentloaded', timeout: 45000}); await p.waitForTimeout(5000);
  for (const text of process.argv.slice(3)) {
    const r = await p.evaluate((text) => {
      const out = [];
      for (const e of document.querySelectorAll('body *')) {
        if (![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.includes(text))) continue;
        const path = []; let x = e;
        for (let i = 0; i < 4 && x && x !== document.body; i++, x = x.parentElement) path.unshift(x.tagName.toLowerCase() + (x.id ? '#' + x.id : '') + (x.className && typeof x.className === 'string' ? '.' + x.className.trim().split(/\s+/).slice(0, 3).join('.') : ''));
        const q = e.getBoundingClientRect(); out.push({path: path.join(' > '), top: Math.round(q.top + scrollY), h: Math.round(q.height), w: Math.round(q.width), vis: q.width > 0 && getComputedStyle(e).visibility !== 'hidden'});
      }
      return {out, H: document.documentElement.scrollHeight};
    }, text);
    console.log('== ' + text + '   (page height ' + r.H + ')'); r.out.forEach((o) => console.log('  ', JSON.stringify(o)));
  }
  await b.close();
})();
