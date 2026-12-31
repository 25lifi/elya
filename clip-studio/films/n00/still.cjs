// a still with its words in the films' caption style: node still.cjs PICTURE.png OUT.jpg TOP SIZE "light words *heavy words*" ["second line"]
const { chromium } = require('playwright'), path = require('path');
(async () => { const shade = +(process.env.SHADE || 620), [pic, out, top, size, ...lines] = process.argv.slice(2), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve(__dirname, '../m17/index.html')); await p.evaluate(() => Promise.all([300, 700].map(w => document.fonts.load(w + ' 90px Alexandria'))));
  await p.evaluate(({ u, top, size, lines, shade }) => { const h = lines.map(l => l.replace(/\*([^*]+)\*/g, '<b style="font-weight:700">$1</b>')).join('<br>');
    document.body.innerHTML = `<img src="${u}" style="position:absolute;left:0;top:0;width:1080px"><div style="position:absolute;left:0;top:0;width:1080px;height:${shade}px;background:linear-gradient(rgba(12,2,18,.55),rgba(12,2,18,0))"></div><div dir="rtl" style="position:absolute;left:0;right:0;top:${top}px;text-align:center;white-space:nowrap;font:300 ${size}px/1.32 Alexandria;color:#fbf8f2;filter:drop-shadow(0 3px 22px #0a050d90)">${h}</div>`; },
    { u: 'file://' + path.resolve(pic), top, size, lines, shade });
  await p.waitForFunction(() => document.images[0].complete); await p.waitForTimeout(200); await p.screenshot({ path: out, type: 'jpeg', quality: 94 }); await b.close(); })();
