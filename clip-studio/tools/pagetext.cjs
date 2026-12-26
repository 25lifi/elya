// Print the visible text of a page (to read what a site really says before writing copy about it).
// usage: node tools/pagetext.cjs URL [URL…]      → text on stdout, and the page's own links at the end
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch({proxy: process.env.HTTPS_PROXY ? {server: process.env.HTTPS_PROXY} : undefined});
  const c = await b.newContext({viewport: {width: 1280, height: 900}, locale: 'ar-SA', timezoneId: 'Asia/Riyadh'});
  // COOKIES='name=value;name2=value2' sets cookies for each URL's own host first (a language choice, say)
  for (const url of process.argv.slice(2)) {
    if (process.env.COOKIES) await c.addCookies(process.env.COOKIES.split(';').map((kv) => ({name: kv.split('=')[0], value: kv.split('=')[1], domain: new URL(url).hostname, path: '/'})));
    const p = await c.newPage();
    try { await p.goto(url, {waitUntil: 'domcontentloaded', timeout: 45000}); await p.waitForTimeout(5000); } catch (e) { console.log('!! ' + url + ' ' + String(e).slice(0, 200)); await p.close(); continue; }
    const r = await p.evaluate(() => ({text: document.body.innerText, links: [...new Set([...document.querySelectorAll('a[href]')].map((a) => a.href))].filter((h) => h.startsWith(location.origin)).slice(0, 60)}));
    console.log('===== ' + url + '\n' + r.text.replace(/\n{3,}/g, '\n\n') + '\n----- links\n' + r.links.join('\n'));
    await p.close();
  }
  await b.close();
})();
