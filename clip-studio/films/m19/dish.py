"""The pictures inside m19's shop («خزّاف», made up): a stoneware breakfast set on plaster, in three glazes. .venv3d/bin/python dish.py OUTDIR [width] [samples]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from lib import *
import lib, bpy; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
out, W, SM = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1080, int(sys.argv[3]) if len(sys.argv) > 3 else 48; os.makedirs(out, exist_ok=True)
for o in list(D.objects): D.objects.remove(o, do_unlink=True)
G = {'petrol': ('#0c4148', '#9a6a3e'), 'honey': ('#a55713', '#4f2a10'), 'chalk': ('#e4dccb', '#8d6a48')}
gl = mat('glaze', rough=.16, coat=.9, coat_rough=.08); nt = NT(gl.node_tree); b = bsdf(gl); body = nt.n('RGB'); edge = nt.n('RGB'); z = nt.n('TexCoord').outputs['Object']
n1 = nt.n('TexNoise', Vector=z, Scale=2.2, Detail=5.).outputs['Fac']; sp = nt.n('TexNoise', Vector=z, Scale=62., Detail=1.).outputs['Fac']; pt = nt.n('NewGeometry').outputs['Pointiness']
rim = nt.n('MapRange', Value=nt.math('ADD', pt, nt.math('MULTIPLY', nt.math('SUBTRACT', n1, .5), .05)), From__Min=.525, From__Max=.60, _interpolation_type='SMOOTHSTEP').outputs[0]; dots = nt.n('MapRange', Value=sp, From__Min=.70, From__Max=.735).outputs[0]
c = nt.mix(nt.n('MapRange', Value=n1, From__Min=.35, From__Max=.7, To__Max=.35).outputs[0], body.outputs[0], (.02, .02, .02, 1)); c = nt.mix(nt.math('MULTIPLY', dots, .55), c, (.03, .018, .01, 1)); c = nt.mix(rim, c, edge.outputs[0]); nt.link(c, b.inputs['Base Color'])
raw = mat('raw', '#b99a78', rough=.85, bump=(40, .12) if False else None)
def turn(name, prof, z=0, x=0, y=0): o = lathe(name, prof, gl, 160, (x, y, z)); md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = 2; return shade(o, 60)
def plate(n, r, z, x=0, y=0): return turn(n, [(0, .10), (r * .62, .10), (r * .80, .20), (r * .97, .52), (r, .60), (r * .985, .64), (r * .95, .58), (r * .78, .30), (r * .60, .21), (0, .21)], z, x, y)
def bowl(n, r, h, z, x=0, y=0): return turn(n, [(0, .12), (r * .42, .12), (r * .46, .0), (r * .54, .0), (r * .56, .16), (r * .82, h * .36), (r * .96, h * .72), (r, h), (r * .985, h + .05), (r * .95, h), (r * .90, h * .72), (r * .76, h * .40), (r * .5, .30), (0, .26)], z, x, y)
def cup(n, r, h, z, x, y, a):
    o = turn(n, [(0, .10), (r * .70, .10), (r * .74, 0), (r * .82, 0), (r * .90, .16), (r, h * .30), (r, h * .72), (r * .95, h), (r * .92, h + .05), (r * .88, h), (r * .92, h * .72), (r * .92, h * .3), (r * .8, .24), (0, .22)], z, x, y)
    P = [(r * .93, h * .78), (r * 1.30, h * .84), (r * 1.62, h * .66), (r * 1.60, h * .40), (r * 1.30, h * .22), (r * .95, h * .26)]; Q = []
    for i in range(40):      # a soft handle through the points
        u = i / 39 * (len(P) - 1); k = min(int(u), len(P) - 2); f = u - k; g = lambda j: P[max(0, min(len(P) - 1, j))]; a0, a1, a2, a3 = g(k - 1), g(k), g(k + 1), g(k + 2); Q.append(tuple(.5 * (2 * a1[d] + (a2[d] - a0[d]) * f + (2 * a0[d] - 5 * a1[d] + 4 * a2[d] - a3[d]) * f * f + (3 * a1[d] - a0[d] - 3 * a2[d] + a3[d]) * f ** 3) for d in (0, 1)))
    hd = tube(n + 'h', [(p[0], 0, p[1]) for p in Q], .17, gl); hd.location = (x, y, z); hd.rotation_euler = (0, 0, rad(a)); return o
plate('p1', 5.4, 0, -.6, 0); plate('p2', 4.2, .42, -.6, 0); bowl('b1', 2.9, 2.2, .72, -.6, 0); cup('c1', 1.45, 2.7, 0, 5.4, -2.6, -28); cup('c2', 1.45, 2.7, 0, 6.2, 2.4, 40); bowl('b2', 1.9, 1.5, 0, -6.4, -2.6)
pl = tex_mat('plaster', 'plastered_wall_04', .07, tint='#d9c6ae', rough_mul=1.1, bump=.25); cove(pl, w=90, front=-40, back_=11, r=5, h=40)
world('#bcd0d8', .55); sun = D.lights.new('sun', 'SUN'); sun.energy = 5.2; sun.angle = rad(.9); sun.color = (1., .86, .68); so = D.objects.new('sun', sun); bpy.context.collection.objects.link(so); so.rotation_euler = (rad(52), rad(8), rad(-58))
dk = mat('flag', '#000000')
for i in range(5): rbox(f'bar{i}', (1.5, .1, 40), .02, 2, dk, (-34 + i * 6.4, -22, 22)).rotation_euler = (0, 0, rad(-50))
panel('soft', (14, -22, 16), (10, 16), 1.3, color='#ffffff')
cd = D.cameras.new('c'); co = D.objects.new('c', cd); bpy.context.collection.objects.link(co); S = bpy.context.scene; S.camera = co; cd.lens = 64; tg = Vector((-.2, 0, 1.1)); co.location = (-3, -30, 17); co.rotation_euler = (tg - co.location).to_track_quat('-Z', 'Y').to_euler(); cd.dof.use_dof = True; cd.dof.focus_distance = (tg - co.location).length - 2.5; cd.dof.aperture_fstop = .045
S.render.engine = 'CYCLES'; S.cycles.samples = SM; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.render.resolution_x, S.render.resolution_y = W, round(W * .70); S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .1; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 94
for g, (x, y) in G.items():
    body.outputs[0].default_value = lin(x); edge.outputs[0].default_value = lin(y); S.render.filepath = f'{out}/{g}.jpg'; bpy.ops.render.render(write_still=True); print(g, flush=True)
