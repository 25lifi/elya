"""Élya: the scenes its films are cut from. The world is a dim room with a desk; the realistic laptop and phone from the site stand on it and play footage filmed from the real pages.
Every scene is a function (ctx, beat, d) → what happens during its d seconds, counted from the scene's own start (see core/direct.py for the vocabulary).
The framings are the ones checked shot by shot for the delivered clips (n01–n06); each scene lists its variants and a film never uses the same one twice in a row.
A camera move was checked at a certain length; when a scene is shorter the camera travels a shorter part of the same path, so it never moves faster than it was checked at."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.kit import P, shot

PH_SIDE = [1.9, 0, 1.3, -0.25, -0.1]          # the phone beside the laptop: x, lift, z, turn, tilt
PH_WIDE = [2.15, 0, 1.05, -0.5, -0.08]        # … where it stands when both are in one frame
PH_ORBIT = [2.6, 0, 0.45, -0.5, -0.08]        # … out of the camera's way while it travels round the laptop
SOLO = [0, 0.93, 2.2]                         # the middle of the phone when it stands alone on the desk

DEFAULT = {'show': {'laptop': 1, 'phone': 0}, 'lid': 1.92, 'focus': 0, 'fade': 0, 'expo': 1, 'phk': PH_SIDE}
MIN = {'hero': 2.4, 'black': 1.1, 'lid': 2.2, 'wide': 2.0, 'macro': 1.6, 'side': 1.8, 'top': 2.0, 'orbit': 2.6, 'code': 2.6, 'phone': 1.5, 'solo': 1.8, 'both': 2.2, 'card': 2.0, 'end': 2.9}
TEXT_POS = {'hero': 't0', 'black': 'mid', 'lid': 't1', 'wide': 't1', 'macro': 't1', 'side': 'b0', 'top': 'b0', 'orbit': 't1', 'code': 'c0', 'phone': 't0', 'solo': 't0', 'both': 't0', 'card': 'k0'}
CHIP_POS = {'phone': 't0', 'solo': 't1', 'macro': 'b0', 'wide': 'b0', 'both': 'b0', 'code': 'b0'}


def path(a, b, d, ref):
    """The end of a move when the scene is shorter than the move was checked at."""
    u = min(1.0, d / ref); return tuple(a[i] + (b[i] - a[i]) * u for i in range(4))


def hero(ctx, b, d):
    """A photoreal shot made in Blender and finished in Natron (the beat names it: "plate": "phone-sofa"). It fills the picture while it plays; the taps filmed on its screen are heard."""
    name = b.get('plate') or 'phone-sofa'; m = ctx.plate(name); f0 = b.get('from', 0); n = round(d * 60); sp = min(1.0, (m['n'] - f0) / n)
    if sp < 0.85: raise SystemExit(f'[elya] the plate "{name}" is {(m["n"] - f0) / 60:.1f} s long and this beat needs {d:.1f} s: shorten its line, or make a longer plate')
    taps = [[round((t - f0 / 60) / sp, 3), 'tap', 0.0, 0.58] for t in m.get('taps', []) if 0.05 < (t - f0 / 60) / sp < d - 0.1]
    return {'cam': shot(0, d, P(.5, .5), (0, 8, 10.6, 30)), 'plate': {'name': name, 'from': f0, 'speed': sp}, 'show': {'phone': 0}, 'sfx': [[0.03, 'swell', -10, 0.5]] + taps, 'hear': []}


def black(ctx, b, d):
    """Words alone on black: a film's first breath before the room appears."""
    return {'cam': shot(0, d, P(.5, .5), (-12, 6, 13.2, 30), drop=(.12, .12)), 'fade': [[0, 1]], 'lid': [[0, 0.3]], 'show': {'phone': 0}}


def lid(ctx, b, d):
    """The laptop opens in the dark and its light fills the room."""
    a, e = (9, 5, 12.6, 30), (4, 7, 10.8, 30); late = 0.25 if ctx.prev != 'black' else 0.05
    r = {'cam': shot(0, d, P(.5, .5), a, path(a, e, d, 2.0), ease='out', drop=(.12, .12)), 'lid': [[0, 0.34], [late, 0.34], [late + 1.35, 1.92, 'out']], 'expo': [[0, 0.3], [late + 1.05, 1, 'out']],
         'sfx': [[late, 'swell', -9, 0.5], [late + 1.2, 'seat', -12, 0.5]], 'press': 2.0, 'hear': ['laptop'], 'text_from': 0.1}
    if ctx.prev == 'black': r['fade'] = [[0, 1], [0.85, 0, 'out']]
    return r


WIDE = [((-22, 9, 11.4, 30), (-6, 11, 9.4, 30), 4.6, 'sine', .12), ((-12, 6, 13.2, 30), (-4, 8, 10.6, 30), 4.4, 'sine', .12), ((7, 8, 10.6, 30), (0, 8, 9.6, 30), 2.4, 'lin', .06)]


def wide(ctx, b, d):
    """The whole laptop on the desk, the page playing."""
    a, e, ref, ease, dr = WIDE[ctx.pick('wide', len(WIDE))]
    return {'cam': shot(0, d, P(.5, .5), a, path(a, e, d, ref), ease=ease, drop=(dr, dr)), 'press': 1.2, 'hear': ['laptop']}


def macro(ctx, b, d):
    """Close on the part of the page where the pointer works (the bound click, or "at": [u, v])."""
    u, v = ctx.tap_uv(b, 'laptop', (.62, .45)); right = u >= .5; n = ctx.pick('macro', 2)
    if right: a, e, ref, dr = [((14, 14, 3.4, 28), (6, 16, 3.0, 28), 1.6, .10), ((16, 13, 3.3, 28), (-2, 18, 2.7, 28), 2.8, .04)][n]
    else: a, e, ref, dr = [((-22, 16, 3.6, 28), (-14, 18, 3.1, 28), 1.7, .0), ((-36, 12, 4.7, 30), (-26, 10, 4.3, 30), 2.2, .13)][n]
    return {'cam': shot(0, d, P(u, v), a, path(a, e, d, ref), ease='out', drop=(dr, dr)), 'press': 0.7, 'hear': ['laptop']}


SIDE = [(P(.62, .55), (52, 20, 4.9, 30), (46, 20, 4.3, 30), 2.0, -.07), (P(.5, .58), (-46, 18, 4.8, 30), (-38, 18, 4.1, 30), 3.3, -.05)]


def side(ctx, b, d):
    """Three quarters from the side, the screen in depth."""
    tg, a, e, ref, dr = SIDE[ctx.pick('side', len(SIDE))]
    return {'cam': shot(0, d, tg, a, path(a, e, d, ref), drop=(dr, dr)), 'press': 0.8, 'hear': ['laptop']}


def top(ctx, b, d):
    """A little from above, the page readable."""
    a, e = (-16, 20, 6.3, 30), (-6, 22, 5.8, 30)
    return {'cam': shot(0, d, P(.5, .52), a, path(a, e, d, 2.5), drop=(-.06, -.06)), 'press': 0.8, 'hear': ['laptop']}


def orbit(ctx, b, d):
    """The camera travels round the laptop while the page plays."""
    a, e = (-34, 14, 9.0, 30), (22, 17, 8.4, 30)
    return {'cam': shot(0, d, P(.45, .5), a, path(a, e, d, 3.0), ease='sine', drop=(.13, .13)), 'phk': [[0] + PH_ORBIT], 'show': {'phone': 1 if (b.get('phone') or ctx.flags.get('phone')) else 0}, 'press': 1.0, 'hear': ['laptop']}


def code(ctx, b, d):
    """Close on the editor while lines are typed (bind the editor footage to the laptop); the keys are heard."""
    a, e = (-22, 8, 3.9, 30), (-13, 4, 3.5, 30)
    return {'cam': shot(0, d, P(.26, .3), a, path(a, e, d, 3.6), tg1=P(.26, .36), drop=(-.08, -.08)), 'typing': [[0.05, d - 0.08, 12]], 'press': 0.5, 'hear': []}


PHONE = [((-6, 5, 5.6, 24), (4, 6, 5.0, 24), 1.5), ((10, 6, 5.3, 24), (2, 7, 4.9, 24), 1.8), ((12, 6, 5.4, 24), (4, 7, 5.0, 24), 1.6)]


def phone(ctx, b, d):
    """The phone beside the laptop, close: the same site in the hand."""
    a, e, ref = PHONE[ctx.pick('phone', len(PHONE))]; ctx.flags['phone'] = 1
    return {'cam': shot(0, d, [1.9, 0.85, 1.3], a, path(a, e, d, ref), drop=(.02, .02)), 'show': {'phone': 1}, 'press': 0.8, 'hear': ['phone']}


SOLO_IN = ((-16, 6, 9.4, 24), (-5, 6, 7.4, 24), 1.75, .06)
SOLO_ON = [((17, 8, 5.9, 24), (10, 8, 5.6, 24), 1.85, -0.18, -0.12), ((-13, 5, 5.8, 24), (-10, 5, 5.6, 24), 1.4, 0.16, 0.06), ((15, 12, 5.9, 24), (5, 10, 5.6, 24), 3.1, -0.1, -0.04)]


def solo(ctx, b, d):
    """The phone alone on the desk. It turns to face the camera the first time; later shots change side."""
    ctx.flags['phone'] = 1
    if ctx.prev != 'solo':
        a, e, ref, dr = SOLO_IN; s = min(0.95, d * 0.5)
        return {'cam': shot(0, d, SOLO, a, path(a, e, d, ref), ease='out', drop=(dr, dr)), 'show': {'laptop': 0, 'phone': 1},
                'phk': [[0, 0, .12, 2.2, 0.95, -0.22], [s, 0, .12, 2.2, 0.1, -0.1, 'out'], [d, 0, .12, 2.2, 0.05, -0.1]], 'press': 1.3, 'hear': ['phone'], 'sfx': [[0.05, 'swish', -14, 0.5]]}
    a, e, ref, t0, t1 = SOLO_ON[ctx.pick('solo', len(SOLO_ON))]
    return {'cam': shot(0, d, SOLO, a, path(a, e, d, ref), drop=(.015, .015)), 'show': {'laptop': 0, 'phone': 1}, 'phk': [[0, 0, .12, 2.2, t0, -0.1], [d, 0, .12, 2.2, t1, -0.1]], 'press': 0.8, 'hear': ['phone']}


BOTH = [((3, 8, 12.5, 36), (6, 9, 13.6, 36), 2.8, -.03), ((-4, 8, 12.8, 36), (-8, 9, 13.8, 36), 2.5, -.15), ((4, 8, 12.5, 36), (-2, 9, 13.4, 36), 2.4, -.03)]


def both(ctx, b, d):
    """Laptop and phone together: one site, two screens."""
    a, e, ref, dr = BOTH[ctx.pick('both', len(BOTH))]; ctx.flags['phone'] = 1
    return {'cam': shot(0, d, [0.75, 1.0, 0], a, path(a, e, d, ref), drop=(dr, dr)), 'show': {'phone': 1}, 'phk': [[0] + PH_WIDE], 'press': 1.0, 'hear': []}


def card(ctx, b, d):
    """A motion-graphics card (core/mg.js): the brand's plum and gold gradient with one solid icon, the film's line under it in large light type.
    beat options: "icon": window | heart | gauge | shield | cloud | infinity."""
    a, e, ref, dr = BOTH[0]      # the room goes on behind the card, ready for the cut after it
    return {'cam': shot(0, d, [0.75, 1.0, 0], a, path(a, e, d, ref), drop=(dr, dr)), 'mg': {'icon': b.get('icon', 'window')},
            'sfx': [[0.0, 'swish', -10, 0.5], [0.16, 'glint', -11, 0.5]]}


def end(ctx, b, d):
    """The end card over both screens: the wordmark, the film's last line, the button, and a pointer that presses it."""
    e = ctx.brand.p['end']; a, z = BOTH[0][0], BOTH[0][1]; pr = round(min(d - 0.7, 2.15), 2)
    text = [{'t': [0.15, 99], 'cls': 'mark', 'pos': 't0', 'html': ctx.brand.p['wordmark'], 'style': 'font-size:calc(80 * var(--u))', 'fx': 'blur', 'in': 0.5, 'out': 0.01},
            {'t': [0.35, 99], 'cls': 'head', 'pos': 't1', 'html': b.get('say') or e['line'], 'words': 0.09, 'out': 0.01, 'line': True},
            {'t': [1.0, 99], 'cls': 'cta', 'pos': 'b1', 'html': f'<span>{e["cta"]}</span><small>{e["small"]}</small>', 'fx': 'pop', 'in': 0.3, 'press': [pr], 'out': 0.01}]
    return {'cam': shot(0, d, [0.75, 1.0, 0], a, path(a, z, d, 2.8), drop=(-.03, -.03)), 'show': {'phone': 1}, 'phk': [[0] + PH_WIDE], 'text': text, 'hear': [],
            'ocur': [[1.25, 900, 1560], [pr - 0.05, 600, 1300, 'inOut'], [d, 604, 1304]], 'oclick': [pr], 'own_line': True}


SCENES = {'hero': hero, 'black': black, 'lid': lid, 'wide': wide, 'macro': macro, 'side': side, 'top': top, 'orbit': orbit, 'code': code, 'phone': phone, 'solo': solo, 'both': both, 'card': card, 'end': end}


def globals_(spec, ctx):
    """What the stage needs once per film: the room's light and accent (the brief's "look", or one picked by the film's name), the address-bar label."""
    looks = ctx.brand.p['looks']; name = ctx.brief.get('look') or sorted(looks)[ctx.seed % len(looks)]
    if name not in looks: raise SystemExit(f'[elya] no look called "{name}" (have: {", ".join(looks)})')
    spec.update({'accent': looks[name]['accent'], 'look': looks[name]['look'], 'shake': ctx.brief.get('shake', 0.6), 'label': ctx.brand.p['wordmark']})
    spec['labels'] = ctx.labels or []


def say(t, html, pos, wt=None, pace=None, small=False, beat=None, scene=None):
    """The film's written line. A beat may ask for a type: "head" (default) · "line" (light) · "kin" (huge, slams in) · "serif" (quiet, luxurious) · "step" with "no": "01"."""
    b = beat or {}; kind = b.get('type') or ('kin' if scene == 'black' else 'head'); pace = pace or {}
    if scene == 'card': kind = 'mgk'
    if kind == 'kin':
        x = {'t': t, 'cls': 'kin' if scene == 'black' else 'kin s', 'pos': pos, 'html': html, 'fx': 'slam', 'in': 0.18, 'out': 0.1}
        if scene == 'black': x['style'] = 'margin-top:calc(-260 * var(--u))'
        return x
    if kind == 'serif': return {'t': t, 'cls': 'serif s' if small else 'serif', 'pos': pos, 'html': html, 'fx': 'blur', 'in': 0.5, 'out': 0.25}
    if kind == 'step': return {'t': t, 'cls': 'step', 'pos': pos, 'html': f'<i>{b.get("no", "")}</i>{html}', 'fx': 'right', 'in': 0.3, 'out': 0.22}
    x = {'t': t, 'cls': kind, 'pos': pos, 'html': html, 'win': pace.get('win', 0.22), 'out': 0.22}
    x.update({'wt': wt} if wt else {'words': pace.get('step', 0.09)}); return x


def chip(t, html, pos='b0'):
    return {'t': t, 'cls': 'cap', 'pos': pos, 'html': f'<span>{html}</span>', 'fx': 'pop', 'in': 0.25, 'out': 0.22}


SOUNDS = {'cap': 'chip', 'kin': 'slam', 'serif': 'swell', 'step': 'step', 'mark': 'glint', 'cta': 'chip', 'vs': 'chip'}      # which kit role a written element makes when it arrives
