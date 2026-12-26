"""Shared film grammar: easing, camera shots written as orbits around a target, where a point lands in the frame, text helpers.
A camera key is [t, px, py, pz, lx, ly, lz, fov, roll, 'cut'|'lin']: the stages of both brands read the same keys."""
import math, re

E = {'lin': lambda u: u, 'out': lambda u: 1 - (1 - u) ** 3, 'in': lambda u: u ** 3, 'sine': lambda u: -(math.cos(math.pi * u) - 1) / 2,
     'inOut': lambda u: 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2}


def P(u, v, lift=0.0):
    """A point on the laptop's page: u, v from 0 to 1 (left to right, top to bottom); lift moves it off the glass towards the viewer."""
    a = (0.5 - v) * 1.873
    return [round((u - 0.5) * 3.33, 3), round(1.098 + a * 0.9397 + lift * 0.342, 3), round(-1.473 - a * 0.342 + lift * 0.94, 3)]


def shot(t0, t1, tg0, a, b=None, tg1=None, ease='lin', cut=True, roll=(0, 0), step=0.2, drop=(0, 0)):
    """An orbit: (azimuth°, elevation°, distance, fov) at the start and at the end, around a target point.
    azimuth 0 looks straight at the subject, + = from the right. drop: how far down the frame the target sits (0.15 = 15% of the height lower)."""
    b = b or a; tg1 = tg1 or tg0; n = max(1, round((t1 - t0) / step)); keys = []
    for i in range(n + 1):
        u = E[ease](i / n); az, el, d, fov = [a[j] + (b[j] - a[j]) * u for j in range(4)]; tg = [tg0[j] + (tg1[j] - tg0[j]) * u for j in range(3)]
        az, el = math.radians(az), math.radians(el); dr = drop[0] + (drop[1] - drop[0]) * u
        pos = [tg[0] + d * math.sin(az) * math.cos(el), tg[1] + d * math.sin(el), tg[2] + d * math.cos(az) * math.cos(el)]
        look = [tg[0], tg[1] + dr * 2 * d * math.tan(math.radians(fov) / 2), tg[2]]
        keys.append([round(t0 + (t1 - t0) * i / n, 4)] + [round(v, 3) for v in pos + look] + [round(fov, 2), round(roll[0] + (roll[1] - roll[0]) * u, 4), 'cut' if (i == 0 and cut) else 'lin'])
    return keys


def where(key, pt, w=1080, h=1920):
    """Where a point of the room lands in the frame for one camera key (to check a framing before filming it)."""
    import numpy as np
    p, l, fov = np.array(key[1:4]), np.array(key[4:7]), key[7]; f = (l - p) / np.linalg.norm(l - p); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = np.array(pt) - p; z = v @ f; t = math.tan(math.radians(fov) / 2)
    return [round(w / 2 + (v @ r) / (z * t * w / h) * w / 2), round(h / 2 - (v @ u) / (z * t) * h / 2)]


def plain(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html or '')).strip()


LATIN = re.compile(r'[A-Za-z0-9][A-Za-z0-9./+-]*$')


def words(html):
    """The words of a written line as the stage shows them: Latin words that follow each other are one unit ("AMD EPYC")."""
    out = []
    for q in plain(html).split():
        if out and LATIN.match(q) and LATIN.match(out[-1].split(' ')[-1]): out[-1] += ' ' + q
        else: out.append(q)
    return out


def real(html):
    """How many words of a written line are read (a lone "." or "·" is drawn as a unit of its own but is not a word)."""
    return sum(1 for w in words(html) if re.search(r'\w', w))


def norm_ar(s):
    """Arabic text reduced to what is heard: no vowel marks, one form of alef, ta marbuta and ya, no punctuation."""
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي')
    return re.sub(r'[^\u0621-\u064Aa-zA-Z0-9]', '', s).lower()
