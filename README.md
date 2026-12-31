# elyaweb (إيلِيا)

استوديو تصميم مواقع: الموقع، نماذج المشاريع، ومصادر المقاطع.

كل العلامات اللي داخل النماذج خيالية للعرض.

## المجلدات

| المجلد | وش فيه |
|---|---|
| `src/pages` | صفحات الموقع الأصلية (منها تنبني ملفات `site/*.html`) |
| `site` | مجلد النشر: الخطوط والصور والسكربتات والنماذج |
| `demos3d` | مصدر النماذج ثلاثية الأبعاد وحركة الموقع (React و three.js) |
| `clip-studio/films` | مصادر المقاطع `m01` إلى `m24` (و `m14` متوقف قبل المعاينة)، وأدوات التصوير والمونتاج والفحص |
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
bash clip-studio/films/final4.sh m15 912 mrec3.cjs 4   # نفس الشي على جزء جزء (ثانيتين)، إذا المساحة قليلة
```

- المقاطع من `m06` إلى `m16` تحتاج `bundle.sh` قبل التصوير، و `m07` يحتاج `prep.py` قبله، و `m08` و `m09` يحتاجون `shoot.cjs` ثم `prep.py`.
- جدار الطوب في `m09` من Poly Haven برخصة CC0، ينزل عن طريق `clip-studio/tools/get_tex.py red_brick_03`.
- السيارة في `m10` هي «Car Concept» من Eric Chadwick، والحقوق لـ Darmstadt Graphics Group GmbH برخصة CC BY 4.0، من مستودع Khronos `glTF-Sample-Assets`. الشعارات واللوحة مشالة منها. `prep.py` يجهّزها للمشهد، و `ev.py` يصنع صوت محركها من سرعتها بالمشهد. سطر الحقوق لازم يكون بوصف المقطع عند النشر.
- الحذاء في `m11` هو «Materials Variants Shoe» من Shopify برخصة CC BY 4.0، من نفس المستودع. تغيّر حجمه وألوانه ونعله، والكتابة والعلامة اللي عليه مشالة. `prep.py` يجهّزه، و `events.cjs` ثم `ev.py` يصنعون صوت الزجاج من القطع نفسها. سطر الحقوق لازم يكون بوصف المقطع عند النشر. خامات الخرسانة من Poly Haven برخصة CC0.
- المقهى في `m12` من صورة إضاءة «Comfy Cafe»، والخشب «Wood Table 001»، وكلها من Poly Haven برخصة CC0. `prep.py` يجهّزها من الملف `comfy_cafe_2k.hdr`. القهوة والحليب والثلج والكوب مرسومة بالكود.
- الورد والباقة والكمبيوتر والبتلات في `m13` مرسومة كلها بالكود (`flower.js` و `bouquet.js` و `petals.js`). ملمس الجدار والطاولة «Plastered Wall 04» من Poly Haven برخصة CC0، ينزل عن طريق `get_tex.py plastered_wall_04` ويجهّزه `prep.py`.
- الخاتم والحرير والغرفة واللابتوب والجوال في `m15` مبنية بالكود وتترندر بـ Blender: `cloth.py` للقماش، و `keys_tex.py` لحروف الكيبورد، و `name_tex.py` للنقش بخط Aref Ruqaa (رخصة OFL)، و `ring.py` للخاتم، و `room.py` للغرفة، ثم `prep.py`. النبتة والمزهرية والنظارة من Poly Haven برخصة CC0، تنزل عن طريق `get_props.py`. الناتج كله في `media` وما ينحفظ هنا.
- البيت والطاولة والتابلت والمجسّم الأبيض في `m16` مبنية بالكود وتترندر بـ Blender: `villa.py` للبيت (الشمس والجدار والكاميرا دوال من وقت المقطع)، و `villa_prev.sh` لصور المعاينة، و `plan_tex.py` للمخطط، و `room.py` مع `plates.sh` و `plates_c.sh` لضوء الغرفة (السماء واللمبة والشاشة والشمس كل واحد لحاله)، ثم `prep.py` و `bundle.sh`. الشجرة والمزهريات والكرسي والخامات من Poly Haven (رخصة CC0) وتنزل بـ `m15/get_props.py` و `get_tex.py`.
- `m17` و `m18` عن المواقع ومميزاتها، والمشهد كله مجسّم في Blender (`show.py`). أول شي `node pages.cjs media/ui` يرسم صفحات الموقع، وفي `m17` بعدها `icons.py` للأيقونات. ثم `take.sh` يصوّر، و `over.cjs` يرسم الكلام المكتوب (`words.js`)، و `finish.py` يجمع الصورة والكلام والصوت. موقع «صنعة» وموقع «طين» خياليين، وصور «طين» من بيت `m16` نفسه. خامة الطاولة والإضاءة من Poly Haven برخصة CC0.
- `m19` بنفس الطريقة، وقبل التصوير: `dish.py` يصوّر أطباق متجر «خزّاف» الخيالي، و `sim.py` يحسب سقوط الرسايل وخروجها بفيزياء حقيقية (MuJoCo برخصة Apache-2.0، في بيئة لحالها داخل `media/phys`)، والرقم اللي بأوله يختار السقطة الأوضح للقراءة. أصوات الطيحة في `m19.cues.py` مأخوذة من نفس الحساب. خامات الجدار والقاعدة من Poly Haven برخصة CC0.
- `m20` لوحة قطع تتقلّب مثل لوحات المطارات: `scapes.py` يقص المناظر من بانوراما Poly Haven (رخصة CC0: `rogland_clear_night` و `goegap_road` و `champagne_castle_1`، تنحط في `media/pano`)، ثم `pages.cjs`، ثم `flaps.py` يقرر متى تطيح كل قطعة، و `clatter.py` يسوي صوت اللوحة من نفس الجدول (حوالي 25 ألف نقرة). علامة «سُرى» خيالية.
- `m21` قهوة وورد يطلعون من نفس الجوال: `pages.cjs` يرسم صفحات «رايق» و«ندى» (علامات خيالية)، `flowers.py` يحسب الورد ورقة ورقة من البرعم للتفتّح (نفس حسبة `m13`)، و `show.py` فيه الرشّة والكاس والحليب والبلاط اللي ينقلب. السطر الصغير تحت الكلام هو الخانة الخامسة في `CAPS`.
- الصوت: `KIT=clashi` قبل `mix.py` يبدّل المؤثرات المصمّمة بمؤثرات حزمة ClashiVFX (`swap.py`)، والحزمة نفسها ما تنحفظ هنا لأن رخصتها ما تسمح بمشاركة الملفات، ومكانها `clip-studio/assets/clashi`. و `resound.sh` يركّب الصوت الجديد على مقطع جاهز بدون ما يلمس الصورة.
- التعليق الصوتي: `films/voice/scripts.json` فيه سطور كل مقطع وتوقيتها، و `guide.cjs` يسوي نسخة قراءة (عدّ ٣-٢-١ وبعدها كل سطر في وقته)، و `lay.py` ياخذ التسجيل ويحط كل سطر على مشهده.

```bash
cd clip-studio/films
bash take.sh m17 prev 720 12 2 924 --prev      # معاينة 720p بـ 30 فريم، ولو وقف يكمل من مكانه
node m17/over.cjs m17/media/words 720 30 462
python m17/finish.py m17/media/prev m17/media/words out.mp4 30 462 m17.wav
```

- الأدوات مكتوبة على المسارات `/home/user/elya` و `/home/user/clip-studio`.
- ملفات القواعد `brand-rules.json` و `brand.json` محلية وما تنحفظ هنا، وفحص النصوص يحتاجها.

## الصور والخطوط

- الصور من Unsplash، والمصادر في `docs/IMAGE-CREDITS.md` و `studio3/photos/CREDITS.md`.
- الخطوط بتراخيصها في `licenses/fonts` و `site/assets/fonts`.
