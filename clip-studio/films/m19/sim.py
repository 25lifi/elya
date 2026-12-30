"""The messages of m19 as real falling blocks (MuJoCo, Apache-2.0): they pop in at the top of the phone, pile up behind the glass; then the glass goes and the site, moving forward, throws them out.
python sim.py → media/sim.npz: pose[frame, block] = place + quaternion wxyz (60 to the second, the film's own frames), born[block], kind[block] (which words)"""
import os, sys, json, math, random
import numpy as np, mujoco as mj
from geo import *
HERE = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(HERE + '/media/ui/rects.json')); SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 40; rnd = random.Random(SEED); W = [w[0] for w in R['words']]; hw, hh = GW / 2, GH / 2; PRE = 1.35; END = round(5.4 * 60); SUB = 12; H = 1 / 60 / SUB
names = 'السلام عليكم|ألو؟|متوفر؟|أرسل لي صور|وين محلكم؟|وعليكم السلام|بكم؟|؟؟|كم السعر؟|متى تفتحون؟|لحظة وأرد عليك|فيه لون ثاني؟|فيه مقاس أصغر؟|وينكم؟|لسا متوفر؟|دقيقة أشوف لك|ألو؟|كيف أطلب؟|متوفر؟|أي طقم تقصد؟|؟؟|كم يوم التوصيل؟|ردوا علي|بكم؟|السلام عليكم|مفتوحين اليوم؟|وينكم؟|حياك الله|أبي صورة أوضح|متوفر؟|؟؟|كم يوم التوصيل؟|موجود، أي لون؟|كم السعر؟|ألو؟|متى تفتحون؟|ردوا علي|أرسل لي موقعك|ترسلون للشرقية؟|كيف أطلب؟|وين محلكم؟|وينكم؟|دقيقة أشوف لك|بكم؟|لسا متوفر؟|فيه لون ثاني؟|السلام عليكم|أي طقم تقصد؟|ألو؟|كم يوم التوصيل؟|متوفر؟|ردوا علي|؟؟|كيف أطلب؟|بكم؟|خلاص طلبت من غيركم'.split('|')
kind = [W.index(s) for s in names]; NB = len(kind); sz = [(R['bubs'][k][2] * KB, R['bubs'][k][3] * KB) for k in kind]; LAST = NB - 1; born = [-1.32 + 3.50 * (i / (NB - 1)) ** .92 for i in range(NB)]; born[-1] = 2.16; born[-2] = 1.98
wall = lambda n, p, s, e='', a='': f'<body name="{n}" pos="{p[0]} {p[1]} {p[2]}" {a}><geom type="box" size="{s[0] / 2} {s[1] / 2} {s[2] / 2}" friction=".25 .01 .001" {e}/></body>'
(ry, rz), L = ramp(); c, s = math.cos(math.radians(RAMP)), math.sin(math.radians(RAMP)); lip = (0, ry - c * L / 2 + s * .25, rz - s * L / 2 - c * .25)
x = f'<mujoco><option gravity="0 0 -58" timestep="{H}" iterations="60" cone="elliptic" impratio="3"/><default><geom solref=".006 .75" solimp=".95 .99 .01" condim="4"/></default><worldbody>'
x += wall('L', (-hw - 1 + .1, 0, CZ + 3), (2, 8, GH + 9)) + wall('R', (hw + 1 - .1, 0, CZ + 3), (2, 8, GH + 9)) + wall('B', (0, DEEP / 2 + .02, CZ - hh - 1 + .1), (GW + 4, DEEP, 2)) + wall('Tp', (0, DEEP / 2 + .02, CZ + hh + 1 - .06), (GW + 4, DEEP, 2)) + wall('lip', lip, (40, L, .5), 'priority="1"', f'euler="{RAMP} 0 0"').replace('.25 .01 .001', '.02 .001 .0001') + wall('G', (0, -1.5, CZ), (GW + 2, 3, GH + 3), '', 'mocap="true"') + wall('P', (0, DEEP - FACE + 1.5, CZ), (GW + .4, 3, GH + .4), '', 'mocap="true"')
for i, (w, h) in enumerate(sz): x += f'<body name="b{i}" pos="{60 + 9 * i} 60 0"><freejoint/><geom type="box" size="{w / 2} {h / 2} {BD / 2}" mass="{w * h * .3:.3f}" friction=".35 .01 .001"/></body>'
m = mj.MjModel.from_xml_string(x + '</worldbody></mujoco>'); d = mj.MjData(m); adr = [m.jnt_qposadr[i] for i in range(NB)]; vel = [m.jnt_dofadr[i] for i in range(NB)]; mg, mp = m.body('G').mocapid[0], m.body('P').mocapid[0]; m.dof_damping[:] = .02; spawn = []
for i, (w, h) in enumerate(sz):
    side = 1 if i % 2 else -1; X = side * rnd.uniform(.1, .95) * max(.05, hw - w / 2 - .35); a = math.radians(rnd.uniform(-15, 15) if w < 4.2 else rnd.uniform(-3, 3)); y = (DEEP - FACE) * rnd.uniform(.32, .68); z = CZ + hh - .85 - .4 * rnd.random()
    if i == LAST: X, y, a = 0, .28, .02
    elif i > LAST - 6: y = 1.36
    q = np.zeros(4); mj.mju_mulQuat(q, np.array([math.cos(math.pi / 4), math.sin(math.pi / 4), 0, 0]), np.array([math.cos(a / 2), 0, 0, math.sin(a / 2)])); spawn.append((X, y, z, *q))
pose = np.zeros((END, NB, 7), np.float32); F0 = -round(PRE * 60)
for f in range(F0, END):
    if f >= 0: pose[f] = np.stack([d.qpos[a:a + 7] for a in adr])
    for s in range(SUB):
        t = f / 60 + s * H
        for i in range(NB):
            if t < born[i]: d.qpos[adr[i]:adr[i] + 7] = (60 + 9 * i, 60, 0, 1, 0, 0, 0); d.qvel[vel[i]:vel[i] + 6] = 0
            elif t - H < born[i]: d.qpos[adr[i]:adr[i] + 7] = spawn[i]; d.qvel[vel[i]:vel[i] + 6] = (0, 0, -6, 0, 0, rnd.uniform(-1.5, 1.5))
        d.mocap_pos[mg][1] = -1.5 if t < T['push'] else -400; d.mocap_pos[mp][1] = 1.5 - FACE + piston(t); mj.mj_step(m, d)
def legible(f, zmax):      # how much can be read from the front: upright, facing us, near the glass
    s = 0.
    for i, (w, h) in enumerate(sz):
        x, y, z, *q = pose[f, i]; R3 = np.zeros(9); mj.mju_quat2Mat(R3, np.array(q, float)); R3 = R3.reshape(3, 3)
        if abs(y) < 3 and R3[2, 1] > .82 and abs(R3[1, 2]) > .8 and y < .95 and z - CZ + hh < zmax: s += w * h
    return s
pose[~np.isfinite(pose).all(2)] = (0, 0, -99, 1, 0, 0, 0)      # far below the picture a block may fly apart
sc = [legible(0, 7.5), legible(20, 9), legible(round(2.42 * 60), 20)]; fl = round(2.40 * 60); zz = pose[fl, LAST]; clear = sum(1 for i in range(NB) if i != LAST and abs(pose[fl, i, 2] - zz[2]) < .5 * (sz[i][1] + sz[LAST][1]) + .1 and abs(pose[fl, i, 0] - zz[0]) < .5 * (sz[i][0] + sz[LAST][0]) and pose[fl, i, 1] < zz[1]); print('seed', SEED, 'covered', clear, 'lost sale at', round(float(zz[2] - CZ), 1), 'legible', *[round(v, 1) for v in sc], 'sum', round(1.6 * sc[0] + 1.2 * sc[1] + .5 * sc[2], 1))
np.savez(HERE + '/media/' + ('sim.npz' if len(sys.argv) < 3 else sys.argv[2]), pose=pose, born=np.array(born), kind=np.array(kind)); q = pose[round((T['push'] - .03) * 60)]
print(NB, 'blocks; top of the pile', round(float(q[:, 2].max() - CZ), 2), 'of', round(hh, 2), '; lost', int((np.abs(q[:, 0]) > hw).sum() + (np.abs(q[:, 1] - DEEP / 2) > DEEP / 2 + .2).sum()), '; still near at the end', int((pose[-1, :, 2] > CZ - hh - 3).sum()))
