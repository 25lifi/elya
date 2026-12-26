"""Writes briefs/elya/elya-cu04.json and draws its overlays: «أول شي تشوفه عين الزبون» (an illustration, not a measurement).
The screen is dark but for a soft circle of light, the eye's focus. On a crowded first screen of the fictional furniture store «دفء»
(the elya repo's studio3/live/hero-messy, filmed as cu-messy) it jumps from place to place and gets lost; the eye blinks (two
eyelids close and open), and on the real example's first screen (/demos/furniture/, filmed as cu-good) it goes picture → headline →
button, with a trail of gold dots, the circle sized to each; then it opens like an iris on the whole page.
The light and the dots are drawn by the page itself while it is filmed (eye_js, on the recorder's held clock), so they sit exactly on
the page; a 3D sheet with a hole lost a triangle of itself in EffectCraft when it was very large. The eyelids and the "?" marks are
3D pieces; a point of a recording is put on the stage with the phone's own scale (F stage px per css px) from its centre.
Also writes the two recordings' specs (studio3/live/cu-messy.json, cu-good.json): film them again after a change here."""
import json, math, os
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
DIR = '/home/user/clip-studio/footage/_idea3d/elya-cu04'
PW, PY = 0.52, 0.03
F = 1.5 * PW * W / 633
SA = 4.8                                     # the eye blinks; the good page is there when it opens
D = 12.6
DARK = (12, 2, 18)
GOLD = (232, 197, 140)


def draw():
    os.makedirs(DIR, exist_ok=True)
    lw, lh, bulge = 2700, 1750, 230                              # eyelids: the opening between them is an almond
    for name, top in (('lidT', True), ('lidB', False)):
        im = Image.new('RGBA', (lw, lh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); pts = []
        for x in range(0, lw + 1, 10):
            u = (x - lw / 2) / (lw / 2); e = bulge * (1 - min(1.0, u * u))
            pts.append((x, lh - 40 - e) if top else (x, 40 + e))
        poly = ([(0, 0)] + pts + [(lw, 0)]) if top else ([(0, lh)] + pts + [(lw, lh)])
        d.polygon(poly, fill=DARK + (255,))
        rim = Image.new('RGBA', (lw, lh), (0, 0, 0, 0)); ImageDraw.Draw(rim).line(pts, fill=GOLD + (255,), width=6)
        glow = rim.filter(ImageFilter.GaussianBlur(18)); out = Image.alpha_composite(im, glow); out = Image.alpha_composite(out, rim); out.save(os.path.join(DIR, name + '.png'))


def st(x, y):
    """A point of the 390 × 844 recording (css px, the status bar included) → [dx, dy] on the stage."""
    X = W / 2 + (x - 195) * F; Y = H / 2 + PY * H + (y - 422) * F
    return [round((X - W / 2) / W, 4), round((Y - H / 2) / H, 4)]


# the eye on the crowded page: fixations (held) and quick jumps between them
# the eye on the crowded page: fixations (held) and quick jumps between them; points in the page's css px (below the status bar), radii in css px
mess = [(0.0, (195, 232), 150), (0.45, (110, 134), 128), (0.9, (300, 174), 128), (1.7, (195, 670), 158), (2.3, (300, 378), 128),
        (2.85, (40, 732), 112), (3.35, (120, 38), 120), (3.9, (250, 538), 135), (4.4, (195, 342), 142)]
good = [(0.0, (195, 266), 215, 1.9), (2.05, (210, 450), 172, 3.5), (3.65, (308, 671), 108, 5.3)]      # times in the good recording (it starts at SA)
BAR = 58


def eye_js(keys, dots):
    """The eye's light, drawn by the page itself on the recorder's held clock: a dark veil with a soft hole, keys [t, x, y, r, opacity]
    eased in and out between them, and gold dots [t_in, x, y, t_out] of a trail. Exactly on the page, whatever the phone does in 3D."""
    return ("(()=>{const K=%s,D=%s,T0=performance.now(),Z=2147483000;const o=document.createElement('div');"
            "o.style.cssText='position:fixed;inset:0;pointer-events:none;z-index:'+Z;document.documentElement.append(o);"
            "const ds=D.map(d=>{const e=document.createElement('i');e.style.cssText='position:fixed;left:'+(d[1]-8)+'px;top:'+(d[2]-8)+'px;width:16px;height:16px;"
            "border-radius:50%%;background:#e8c58c;box-shadow:0 0 14px 5px rgba(232,197,140,.75);pointer-events:none;opacity:0;z-index:'+(Z+1);"
            "document.documentElement.append(e);return [d,e]});"
            "const E=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;"
            "const at=t=>{let i=0;while(i<K.length-1&&K[i+1][0]<=t)i++;const a=K[i],b=K[Math.min(i+1,K.length-1)];"
            "if(t<=a[0]||a===b)return a.slice(1);const u=E(Math.min(1,(t-a[0])/(b[0]-a[0])));return a.slice(1).map((v,j)=>v+(b[j+1]-v)*u)};"
            "const f=()=>{const t=(performance.now()-T0)/1000,[x,y,r,op]=at(t);"
            "o.style.background='radial-gradient(circle at '+x+'px '+y+'px,rgba(12,2,18,0) 0px,rgba(12,2,18,0) '+(r*.5)+'px,rgba(12,2,18,.9) '+r+'px)';o.style.opacity=op;"
            "for(const [d,e] of ds){const k=Math.max(0,Math.min(1,(t-d[0])/.18)),g=t>d[3]?Math.max(0,1-(t-d[3])/.2):1;"
            "e.style.opacity=k*g;e.style.transform='scale('+(.2+.8*k+(k<1?.3*Math.sin(Math.PI*k):0))+')'}requestAnimationFrame(f)};f()})()") % (json.dumps(keys), json.dumps(dots))


km = []
for i, (t, (x, y), r) in enumerate(mess):
    hold = 0.24 if i < len(mess) - 1 else 0.6
    km += [[t, x, y, r, 1], [round(t + hold, 3), x, y, r, 1]]
kg = []
for t, (x, y), r, t1 in good: kg += [[t, x, y, r, 1], [t1, x, y, r, 1]]
kg += [[5.9, 195, 393, 900, 1], [6.1, 195, 393, 900, 0]]
dg = []
for (_, pa, _, t1), (_, pb, _, _) in zip(good, good[1:]):
    for k in range(1, 5):
        u = k / 5; dg.append([round(t1 + 0.035 * k, 3), round(pa[0] + (pb[0] - pa[0]) * u, 1), round(pa[1] + (pb[1] - pa[1]) * u, 1), 5.2])
LIVE = '/home/user/elya/studio3/live'
json.dump({'name': 'cu-messy', 'url': '/studio3/live/hero-messy/?rec=1', 'w': 390, 'h': 844, 'dpr': 2, 'fps': 60, 'dur': 5.4, 'pre': 0.1, 'wait': 1500, 'settle': 0.5,
           'bar': BAR, 'cursor': False, 'js': [[0, eye_js(km, [])], [1.3, "document.body.classList.add('pop-on')"]]}, open(os.path.join(LIVE, 'cu-messy.json'), 'w'), ensure_ascii=False)
json.dump({'name': 'cu-good', 'url': '/demos/furniture/?hq=1', 'w': 390, 'h': 844, 'dpr': 2, 'fps': 60, 'dur': 8.2, 'pre': 0.1, 'wait': 3200, 'settle': 1.2, 'bar': BAR,
           'scheme0': 'light', 'css': '.kit-fab{display:none!important}', 'taps': [[4.8, "~a.btn[href='#/shop/all']"]], 'js': [[0, eye_js(kg, dg)]]},
          open(os.path.join(LIVE, 'cu-good.json'), 'w'), ensure_ascii=False)

# eyelids: half open at the first frame, open; a blink round the change of page
OPEN = 1.0                                   # lids off the frame; at -0.13 they meet (the almond shut)
def lid(top):
    s = -1 if top else 1; y = lambda o: round(s * (0.3 + o * 0.62), 3)
    return [[0.0, 0, y(0.18), -60, 0, 0, 0, 1], [0.38, 0, y(OPEN), -60, 0, 0, 0, 1], [4.6, 0, y(OPEN), -60, 0, 0, 0, 1], [4.76, 0, y(-0.13), -60, 0, 0, 0, 1],
            [4.86, 0, y(-0.13), -60, 0, 0, 0, 1], [5.08, 0, y(OPEN), -60, 0, 0, 0, 1]]      # shut a tenth of a second, a real blink (the picture gate fails 0.2 s of black)
lids = [{'name': n, 'at': lid(top)[0][1:7], 't': [0.0, 5.25], 'keys': lid(top), 'fade': [[0, 100], [5.2, 100], [5.22, 0]]} for n, top in (('lidT', True), ('lidB', False))]

qs = []
for t, p, side in ((0.95, (300, 174), -1), (2.33, (300, 378), -1), (3.93, (250, 538), 1)):
    a = st(p[0], p[1] + BAR); a = [a[0] + 0.17 * side, a[1] - 0.05]
    qs.append({'name': 'q', 'at': a + [-110, 0, 10 * side, 8 * side], 't': [t, round(t + 0.7, 2)], 'from': [a[0], a[1] + 0.04, -380], 'sfx': 'blip'})
chips = lids + qs + [
    {'name': 'illus', 'at': [-0.2, 0.36, -100, 0, 0, 0], 't': [5.2, D], 'from': [-0.2, 0.44, 300]},
    {'name': 'ex', 'at': [0.3, 0.36, -100, 0, 0, 0], 't': [5.2, D], 'from': [0.3, 0.44, 300]}]

wins = [{'phone': True, 'rec': ['cu-messy', 0.0], 'width': PW, 't': [0.0, 4.82], 'keys': [[0.0, 0, PY, 0, 3, -5, 1], [2.4, 0, PY, 0, 1.5, -2.5, 0.5], [4.8, 0, PY, 0, 0, 0, 0]]}]
phone = [[SA, 0, PY, 0, 0, 0, 0], [7.0, 0, PY, 0, 1.5, -3, 0], [9.5, 0, PY, 0, 0, 2, 0], [10.2, 0, PY, 0, 0, 0, 0], [D, 0, PY, 0, 4, -10, 2]]
cam = [[0.0, 0, 0.02, 1.1], [0.4, 0, 0.03, 0.98], [2.2, 0.03, 0.03, 0.96], [4.5, 0, 0.03, 0.95], [5.2, 0, 0.0, 0.92], [6.85, 0.01, 0.06, 0.9],
       [8.45, 0.05, 0.12, 0.88], [10.1, 0.04, 0.1, 0.9], [10.9, 0, 0.03, 1.05], [D, 0, 0.03, 1.12]]
poi = [[t, x, y, 0] for t, x, y, _ in cam]

C = [('q', '؟', 'glass', 64), ('illus', 'رسم توضيحي', 'muted', 38), ('ex', 'مثال', 'glass', 46)]
sfx = [[0.0, 'swish', -9], [0.36, 'seat', -14]]
for t, _, _ in mess[1:]: sfx.append([round(t - 0.08, 2), 'tick', -16])
sfx += [[4.6, 'swish', -10], [4.76, 'thud', -12], [4.88, 'swish', -12]]
for t, _, _, _ in good: sfx.append([round(SA + t + 0.2 if t == 0 else SA + t, 2), 'glint', -10])
for t in (6.72, 8.32): sfx.append([t, 'roll', -14])
sfx += [[10.15, 'swell', -10], [10.6, 'shimmer', -12]]
lines = [{'text': 'عين الزبون… <b>وين تروح؟</b>', 'at': 0.05, 'to': 2.0, 'zone': 'top', 'size': 160},
         {'text': 'صفحة زحمة… <b>العين تضيع</b>', 'at': 2.1, 'to': 4.5, 'zone': 'top', 'size': 160},
         {'text': 'أول شي… <b>الصورة</b>', 'at': 5.15, 'to': 6.75, 'zone': 'top', 'size': 170},
         {'text': 'بعدها… <b>العنوان</b>', 'at': 6.85, 'to': 8.35, 'zone': 'top', 'size': 170},
         {'text': 'وآخر شي… <b>الزر</b>', 'at': 8.45, 'to': 10.05, 'zone': 'top', 'size': 170},
         {'text': 'وأنا أرتب صفحتك… <b>على هالمسار</b>', 'at': 10.15, 'to': 12.5, 'zone': 'top', 'size': 150}]
beat = {'card': 'phone3d', 'dur': D, 'cy': 0.5, 'site': ['cu-good', 0.0], 'site_at': SA, 'phone_width': PW, 'phone': phone, 'wins': wins,
        'cam': cam, 'poi': poi, 'scrim': 70, 'chips': chips, 'taps': [9.6], 'moves': [4.76, 4.87],
        'orbs': [[-0.45, -0.3, 2600, 620, '#a76ddd', 30], [0.5, 0.3, 3200, 700, '#e8c58c', 16], [-0.2, 0.45, 2300, 480, '#7a3fa8', 30], [0.3, -0.42, 2000, 360, '#e8c58c', 12]],
        'assets': {'dir': DIR, 'colors': {'bg': '#14041c', 'card': '#22102e', 'accent': '#e8c58c', 'ink': '#f8f6f1', 'mute': '#5a4668', 'paper': '#fbf7f0', 'inkdark': '#1d0a2a'},
                   'chips': [{'name': n, 'text': s, 'style': stl, 'size': z} for n, s, stl, z in C]},
        'lines': lines, 'sfx': sfx}
brief = {'brand': 'elya', 'name': 'elya-cu04', 'w': W, 'h': H, 'fps': 60, 'trans': 0.22, 'grain': 0.1,
         'idea': 'v5-cu04 «أول شي تشوفه عين الزبون» (رسم توضيحي مو قياس): الشاشة مظلمة إلا دائرة ضوء مثل تركيز العين. على صفحة أولى مزدحمة لمتجر الأثاث الخيالي «دفء» '
                 'تتنطط وتضيع، ثم العين ترمش، وعلى صفحة المثال الفعلية تمشي: الصورة ← العنوان ← الزر بخط نقاط ذهبي، ثم تنفتح مثل قزحية على الصفحة كاملة. بدون موسيقى.',
         'beats': [beat, {'hero': 'e-logo', 'in': 'flash', 'end': {'hold': 3.0, 'name': False, 'zone': 0.6, 'text': 'وين تبي عين زبونك تروح؟ <b>قلّي</b>.'},
                          'sfx': [[0.15, 'rise', -6], [0.9, 'seat', -6]]}]}
json.dump(brief, open('/home/user/clip-studio/briefs/elya/elya-cu04.json', 'w'), ensure_ascii=False, indent=1)
draw()
print('eye keys', len(km), len(kg), 'dots', len(dg))
