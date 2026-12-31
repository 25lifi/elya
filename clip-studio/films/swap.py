"""The studio's licensed sound packs (ClashiVFX, in assets/clashi). Their licence covers finished clips only: the sound files are never saved here or passed on.
A cue sheet keeps its times; the designed sounds (hits, air, risers, taps, chimes, the logo) come from the packs, the matter in the picture (water, ice, cloth, wood, paper) stays recorded.
old id → [[pack id, moment on the cue, dB, seconds kept after it, tail], …], taken in turn so that no two neighbours are the same"""
G, L = 'c/gift/', 'c/lolli/'
I, W, R, U, S, T, A, N = L + '01-impacts/', L + '02-whooshes/', L + '03-risers-and-drops/', L + '13-ui/', L + '11-sparkles-and-stars/', L + '16-tactile/', L + '05-success-and-achievements/', L + '15-granular/'
BIG = [[I + 'impact-03-big-sub-reverb', 'peak', 0, 2.2, 1.4], [I + 'impact-05-kick-long-tail', 'peak', 0, 1.9, 1.3], [G + 'cinematic-booms/boom-093', 'peak', 0, 1.8, 1.2]]
HIT = [[G + 'title-hits/title-hit-014', 'peak', 0, 1.2, .8], [G + 'cinematic-low-bass-hits/low-bass-hit-083', 'peak', 0, .9, .6], [G + 'cinematic-impacts/impact-081', 'peak', -1, .8, .5]]
SUB = [[G + 'cinematic-sub-drops/sub-drop-078', 'peak', 0, .8, .5], [G + 'cinematic-low-bass-hits/low-bass-hit-083', 'peak', -1, .8, .5]]
SOFT = [[W + 'whoosh-08-air-soft-short', 'peak', 0, .5, .3], [W + 'whoosh-03-ui-swipe-clean', 'peak', -1, .5, .3], [G + 'transition-fast-swooshes/swoosh-fast-065', 'peak', -2, .5, .3]]
AIR = [[W + 'whoosh-09-air-soft-medium-l-r', 'peak', 1, .7, .4], [W + 'whoosh-10-air-soft-long-r-l', 'peak', 1, .8, .5], [G + 'transition-whooshes/whoosh-040', 'peak', 0, .9, .6]]
DEEP = [[G + 'cinematic-whooshes/cinematic-whoosh-016', 'peak', 0, .9, .5], [G + 'transition-whooshes/whoosh-040', 'peak', 0, .9, .6], [G + 'transition-zoom-in/zoom-in-015', 'peak', -1, .3, .2]]
RISE = [[R + 'riser-08-short-ui-riser', 'peak', 0, .10, .08], [G + 'transition-reverse-whooshes/reverse-whoosh-001', 'peak', 0, .08, .06], [R + 'riser-13-overtone-riser-short', 'peak', -2, .10, .08]]
TAP = [[T + 'tactile-12-press-release', 'onset', -5, .35, .2], [T + 'tactile-14-tone-tap', 'onset', -2, .4, .3], [L + '14-foley-and-typing/typing-05-single-key', 'onset', 0, .2, .1]]
TING = [[S + 'star-07-twinkle-single', 'onset', -2, 1.0, .7], [U + 'ui-08-click-glass-tick', 'onset', 0, .3, .2], [S + 'star-08-twinkle-double', 'peak', -3, .9, .6]]
DUST = [[S + 'sparkle-03-fairy-dust-short', 'peak', -1, .8, .5], [S + 'star-12-glitter-dust-pass', 'peak', -3, .9, .6], [L + '15-granular/granular-11-glass-grains-sparkle', 'peak', -3, .8, .5]]
DONE = [[A + 'success-05-check-soft', 'peak', 0, 1.0, .7], [A + 'success-08-unlock-bloom', 'onset', -2, 1.1, .8]]
MAP = {
    'boom/heavy': BIG, 'boom/deep': BIG, 'boom/wide': BIG, 'impact/slam': [[G + 'cinematic-metal-trailer-hits/trailer-hit-metal-042', 'peak', -2, 1.3, .9]] + HIT, 'impact/deep': HIT[::-1] + BIG, 'bass_drum/orchestral': [BIG[1], HIT[0]], 'heavy_drop/floor': [HIT[1], HIT[0]],
    'cut_hit/punch': HIT, 'hit/drop': HIT, 'kick/punch': HIT[1:], 'cut_hit/sub': SUB, 'boom/short': SUB[::-1], 'kick/deep': [[L + '09-bubbles/bubble-10-ui-tap', 'onset', 1, .2, .1], [U + 'ui-07-click-soft-bubble', 'onset', 1, .2, .1]], 'title/bag': HIT,
    'whoosh/soft': SOFT, 'swish/soft': SOFT, 'whoosh/pass': [SOFT[2], [W + 'whoosh-17-double-pass', 'peak', -1, .4, .25]], 'whoosh/fast': [SOFT[2], SOFT[1]], 'swish/fast': [SOFT[2], SOFT[0]], 'whoosh_fast/tight': [SOFT[1], SOFT[2]], 'swipe/glide': [SOFT[1], SOFT[0]], 'swoosh/in': SOFT,
    'whoosh/airy': AIR, 'whoosh/long': AIR[::-1], 'whoosh/sweep': AIR[1:], 'whoosh_big/gust': AIR[::-1], 'whoosh/spin': [[G + 'transition-spins/spin-071', 'peak', -2, .3, .2], AIR[0]],
    'whoosh/heavy': DEEP, 'whoosh/deep': DEEP[1:] + DEEP[:1], 'whoosh/low': [[G + 'transition-zoom-out/zoom-out-026', 'peak', 0, .7, .4], DEEP[1]], 'whoosh_big/swell': DEEP, 'whoosh_big/jet': DEEP, 'whoosh_fast/heavy': [DEEP[2], DEEP[0]],
    'riser/snatch': RISE, 'riser/rush': RISE[1:] + RISE[:1], 'cymbal/reverse': [[R + 'riser-14-reverse-bell-swell', 'peak', -2, .12, .1], [L + '17-reverse/reverse-02-glitter-burst', 'peak', -3, .06, .05]], 'riser/dark': [[G + 'cinematic-reverse-hits/reverse-hit-029', 'peak', 0, .1, .08]], 'whoosh_big/reverse': RISE[1:2], 'impact/suck': RISE[:1],
    'click/mouse': TAP, 'click/trackpad': TAP, 'tap/tone': [TAP[1]], 'typing_key/thock': [TAP[2], [L + '14-foley-and-typing/typing-06-space-bar', 'onset', 0, .2, .1]], 'success/click': DONE[:1], 'toggle/key_down': [[T + 'tactile-06-toggle-on', 'onset', -3, .3, .2]], 'toggle/key_up': [[T + 'tactile-07-toggle-off', 'peak', 0, .3, .2]],
    'success/fifth': DONE, 'success/done': DONE, 'notify/single': [[U + 'ui-13-notification-glass-duo', 'peak', 0, 1.2, .8]], 'startup/rise': [[L + '07-jingles/jingle-08-open-app', 'onset', -3, 1.3, .8]],
    'own/glint': TING, 'gem/sparkle': DUST[1:], 'shine/sweep': [[S + 'star-12-glitter-dust-pass', 'peak', -2, .9, .6]], 'own/shimmer': DUST, 'sparkle/burst': [[L + '12-star-explosions/star-explosion-14-burst-small', 'onset', -3, .8, .5]], 'heal/glow': DUST[:1],
    'own/swell': [[L + '04-logo-reveals/logo-reveal-09-soft-glass-bb-', 'peak', 3, 2.6, 1.6], [L + '04-logo-reveals/logo-reveal-12-crystal-rise-e-', 'peak', 3, 2.4, 1.5]],
    'pop/soft': [[L + '09-bubbles/bubble-02-pop-round', 'onset', 0, .3, .2], [L + '09-bubbles/bubble-03-pop-big-deep', 'onset', 0, .3, .2], [G + 'pops/pop-079', 'onset', 0, .2, .1]], 'pop/bubble': [[L + '09-bubbles/bubble-14-pop-double', 'peak', 0, .3, .2], [G + 'bubble-pops/bubble-pop-022', 'onset', 0, .3, .2]],
    'power_down/fall': [[R + 'drop-01-sparkle-fall', 'peak', -2, 1.0, .7]], 'slide/panel': [[U + 'ui-02-card-swipe', 'peak', 0, .5, .3]], 'cards/shuffle': [[N + 'granular-12-wood-ticks-roll', 'start', 0, 1.2, .3]]}

DEEPS = tuple(G + x for x in ('title-hits', 'cinematic-low', 'cinematic-impacts', 'cinematic-sub', 'cinematic-booms', 'cinematic-metal', 'cinematic-reverse-hits')) + (I,)

# where the name lands in each film, and which logo sound it gets
LOGO = dict(m12=[[11.62, 'logo-reveal-09-soft-glass-bb-', -3]], m13=[[10.80, 'logo-reveal-12-crystal-rise-e-', -2]], m17=[[13.55, 'logo-reveal-17-logo-hit-sweet-crystal-d-', -2]], m18=[[12.90, 'logo-reveal-10-harp-sweep-g-', -3]], m19=[[12.60, 'logo-reveal-20-logo-hit-sweet-instant-c-', -3]], m20=[[12.70, 'logo-reveal-01-candy-bloom', -3]], m21=[[13.10, 'logo-reveal-06-star-bloom-c-', -3]], m01=[[14.45, 'logo-reveal-09-soft-glass-bb-', -3]], m02=[[13.70, 'logo-reveal-12-crystal-rise-e-', -3]])


def swap(cues, film=None):
    """cues with the pack's sounds in; at the logo one of its logo sounds takes over from our glint and shimmer"""
    turn, out, sealed = {}, [], False
    for t, s, db, pan, o in cues:
        if s not in MAP: out.append([t, s, db, pan, o]); continue
        k = turn[s] = turn.get(s, -1) + 1; n, at, d, keep, tail = MAP[s][k % len(MAP[s])]; a = o.get('at', 'onset')
        q = dict(at='start' if a == 'start' and at != 'start' and not s.startswith(('whoosh', 'cards')) else at, cut=keep, fade=tail, verb=min(o.get('verb', .12), .06) if keep > .6 else o.get('verb', .12))
        if o.get('rate'): q['rate'] = max(.72, min(1.35, o['rate'] ** .5))
        for x in ('pan2', 'hp', 'lp'):
            if x in o: q[x] = o[x]
        if a == 'start' and s.startswith('whoosh'): t = t + .30
        if n.startswith(DEEPS): q['warm'] = 3.2; q['hp'] = max(48, q.get('hp', 0)); q['verb'] = .05                    # a phone's speaker plays nothing under 200 Hz: the hit gets overtones it can play
        if s in ('cut_hit/punch', 'impact/slam', 'hit/drop', 'impact/deep'): out.append([t, s, db - 6, pan, dict(o)])      # and the first crack of our own hit stays under it
        out.append([t, n, db + d, pan, q])
    return out + [[t, L + '04-logo-reveals/' + n, db, 0, dict(at='peak', cut=2.6, fade=1.5, hp=60, verb=.04)] for t, n, db in LOGO.get(film, [])]
