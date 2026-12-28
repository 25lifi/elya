# elyaweb (إيلِيا)

استوديو تصميم مواقع: الموقع، نماذج المشاريع، ومصادر المقاطع.

كل العلامات اللي داخل النماذج خيالية للعرض.

## المجلدات

| المجلد | وش فيه |
|---|---|
| `src/pages` | صفحات الموقع الأصلية (منها تنبني ملفات `site/*.html`) |
| `site` | مجلد النشر: الخطوط والصور والسكربتات والنماذج |
| `demos3d` | مصدر النماذج ثلاثية الأبعاد وحركة الموقع (React و three.js) |
| `clip-studio/films` | مصادر المقاطع `m01` إلى `m09`، وأدوات التصوير والمونتاج والفحص |
| `clip-studio/brands/elya` | المشاهد والمؤثرات الصوتية الخاصة بإيليا |
| `marketing/ads-src` | قوالب الإعلانات القابلة للتعديل |
| `studio3` و `motion` | أدوات المقاطع القديمة |
| `tools` و `tests` | البناء والفحوصات |
| `licenses/fonts` | تراخيص الخطوط |

## البناء

الصفحات الجاهزة والحزم ما تنحفظ هنا، تنبني من المصدر:

```bash
npm install                       # خطوط الأدوات
(cd demos3d && npm install && sh build.sh)
python3 tools/build.py
node tests/run.js                 # الفحوصات (يحتاج playwright)
npm run serve                     # http://localhost:8080
```

## المقاطع

كل مقطع صفحة `index.html` ترسم أي لحظة بدالة `render(t)`، وتتصور لقطة لقطة ثم تتجمع:

```bash
bash clip-studio/films/look3.sh  m05 438 mrec.cjs      # معاينة 720p
bash clip-studio/films/final3.sh m05 876 mrec.cjs 2    # نسخة نهائية 1080×1920 و 60 فريم
```

- المقاطع من `m06` إلى `m09` تحتاج `bundle.sh` قبل التصوير، و `m07` يحتاج `prep.py` قبله، و `m08` و `m09` يحتاجون `shoot.cjs` ثم `prep.py`.
- جدار الطوب في `m09` من Poly Haven برخصة CC0، ينزل عن طريق `clip-studio/tools/get_tex.py red_brick_03`.
- الأدوات مكتوبة على المسارات `/home/user/elya` و `/home/user/clip-studio`.
- ملفات القواعد `brand-rules.json` و `brand.json` محلية وما تنحفظ هنا، وفحص النصوص يحتاجها.

## الصور والخطوط

- الصور من Unsplash، والمصادر في `docs/IMAGE-CREDITS.md` و `studio3/photos/CREDITS.md`.
- الخطوط بتراخيصها في `licenses/fonts` و `site/assets/fonts`.
