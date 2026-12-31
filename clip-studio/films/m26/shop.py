"""m26 «موقعك ما يقفل»: a small shop of brass and clay at two in the night. It is shut; the one light inside is the site. Units: 10 cm, z up, the street is at −y.
.venv3d/bin/python shop.py --out media/t --width 405 --list 0 --cam street|desk|shelf"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import lib; from lib import *; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import real; real.PH = '/home/user/clip-studio/films/ph'; from real import surf, scan, hand
import bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d; UI = HERE + '/media/ui/'
CAM = arg('--cam', 'street'); DAY = '--day' in sys.argv; WW, WH = 25., 23.        # the window's width and height
def flat(name, w, h, m, loc, rot=(0, 0, 0), parent=None): me = D.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[i], 'uv', c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]; o = add(name, me, [m], parent, smooth_=False); o.location = loc; o.rotation_euler = [rad(a) for a in rot]; return o
def paper(name, pic, power=0., rough=.5):
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); b = bsdf(m); t = image(pic, nt, nt.n('UVMap').outputs[0]); nt.link(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if power: nt.link(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = power
    return m
def building():
    st = surf('street', 'concrete_pavement_02', scale=1 / 22., tint='#8f8c8a', rough_mul=.55, bump=.8, dist=.05); rbox('street', (160, 60, 1), 0, 1, st, (0, -30.2, -.5)); fl = surf('floor', 'smoked_walnut_veneer', scale=1 / 18., tint='#c9b5a2', rough_mul=.75, bump=.4, dist=.02); rbox('floor', (60, 46, 1), 0, 1, fl, (0, 23, -.45))
    pl = surf('plaster', 'clay_plaster', scale=1 / 26., tint='#c0a48c', bump=.9, dist=.06); rbox('back', (60, 1, 34), 0, 1, pl, (0, 40, 16)); rbox('left', (1, 46, 34), 0, 1, pl, (-21, 20, 16)); rbox('right', (1, 46, 34), 0, 1, pl, (21, 20, 16)); rbox('ceil', (60, 46, 1), 0, 1, mat('ceil', '#2a211c', rough=.9), (0, 22, 30))
    fr = mat('frame', '#16110f', rough=.35, metal=.7, bump=[.6, .15]); ou = surf('front', 'granite_tile', scale=1 / 16., tint='#6d625a', rough_mul=.8, bump=.6, dist=.03)
    x0 = -4.; rbox('sill', (WW + 3, 2.2, 3.4), .12, 3, ou, (x0, -.2, 1.7)); rbox('head', (90, 2.6, 12), .1, 2, ou, (0, -.2, 3.4 + WH + 6)); rbox('pierL', (30, 2.2, 40), .1, 2, ou, (x0 - WW / 2 - 15.6, -.2, 18)); rbox('pierR', (40, 2.2, 40), .1, 2, ou, (x0 + WW / 2 + 12.8 + 19.5, -.2, 18))
    for x in (x0 - WW / 2, x0 + WW / 2, x0 + WW / 2 + 12.): rbox(f'jamb{x}', (.7, 1.3, WH + 3.6), .06, 3, fr, (x, -.3, (WH + 3.6) / 2))
    for z, w, x in ((3.6, WW, x0), (3.4 + WH, WW + 13, x0 + 6.)): rbox(f'rail{z}', (w, 1.3, .7), .06, 3, fr, (x, -.3, z))
    gl = D.materials.new('pane'); gl.use_nodes = True; nt = NT(gl.node_tree); nt.nt.nodes.clear(); g = nt.n('BsdfGlossy', Color=(1, 1, 1, 1), Roughness=.015); tr = nt.n('BsdfTransparent', Color=(.93, .95, .94, 1)); f = nt.n('LayerWeight', Blend=.18); mx = nt.n('MixShader', Fac=nt.math('MULTIPLY_ADD', f.outputs['Fresnel'], .75, .02)); nt.link(tr.outputs[0], mx.inputs[1]); nt.link(g.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], nt.n('OutputMaterial').inputs[0])
    flat('pane', WW, WH, gl, (x0, -.3, 3.6 + WH / 2)); flat('doorpane', 11.4, WH + 2, gl, (x0 + WW / 2 + 6., -.3, 2.4 + WH / 2)); rbox('doorrail', (11.4, 1.0, 2.4), .06, 3, fr, (x0 + WW / 2 + 6., -.3, 1.2)); br = mat('brass', '#b98a45', rough=.28, metal=1., bump=[.8, .1]); tube('handle', [(x0 + WW / 2 + 1.6, -1.6, 9), (x0 + WW / 2 + 1.6, -1.6, 17)], .22, br)
    s = empty('sign', (x0 + WW / 2 + 6., -.75, 17.5)); flat('shut', 5.6, 3.6, paper('shut', UI + ('open.png' if DAY else 'shut.png'), .0, .35), (0, 0, 0), parent=s); tube('string', [(-1.9, .02, 1.8), (0, .1, 3.6), (1.9, .02, 1.8)], .035, mat('string', '#d9cbb4', rough=.8), parent=s)
def goods():
    wd = surf('wood', 'american_walnut_veneer', scale=1 / 20., tint='#b89478', rough_mul=.85, bump=.5, dist=.03, coat=.15)
    for z in (9.5, 16.2, 22.6): rbox(f'shelf{z}', (34, 4.6, .55), .05, 2, wd, (-2, 37, z)); [rbox(f'br{z}{x}', (.25, 3.6, .25), 0, 1, mat('iron', '#1a1614', rough=.4, metal=.8), (x, 37.6, z - .4)) for x in (-16, -2, 12)]
    rbox('table', (24, 9.5, .7), .08, 3, wd, (-4, 9.5, 8.6)); [rbox(f'leg{x}{y}', (.8, .8, 8.4), .06, 2, wd, (x, y, 4.2)) for x in (-15, 7) for y in (6, 13)]
    P = [('brass_vase_01', 4.2, -15.5, 9.8), ('ceramic_vase_01', 4.6, -10.6, 9.8), ('brass_vase_03', 3.9, -5.6, 9.8), ('jug_01', 3.6, -.6, 9.8), ('brass_vase_04', 4.3, 4.6, 9.8), ('ceramic_vase_02', 4.2, 10., 9.8), ('brass_pot_01', 2.6, -14.8, 16.5), ('ceramic_vase_03', 4.4, -9.6, 16.5), ('brass_vase_02', 4.6, -4.2, 16.5), ('Lantern_01', 4.8, 1.2, 16.5), ('brass_vase_01', 3.8, 6.4, 16.5), ('jug_01', 3.4, 11.2, 16.5), ('ceramic_vase_02', 3.9, -14., 22.9), ('brass_vase_04', 4.0, -7., 22.9), ('ceramic_vase_01', 4.2, 1., 22.9), ('brass_vase_03', 3.7, 8.6, 22.9)]
    for i, (n, h, x, z) in enumerate(P): scan(n, height=h, loc=(x, 37., z), rot=40 * i)
    for n, h, x, y in (('brass_vase_02', 6.2, -13.2, 9.8), ('ceramic_vase_03', 5.2, -10.2, 12.2), ('brass_diya_lantern', 4.4, 5.6, 10.6)): scan(n, height=h, loc=(x, y, 8.95), rot=25)
    scan('potted_plant_04', height=13, loc=(-17.4, 5.5, .05), rot=60); scan('gallinera_chair', height=8.6, loc=(12.5, 20, .05), rot=150)
def device():
    r = laptop('lap', 7.4, UI + 'site.png', metal='#5b5652'); r.location = (-2.6, 9.6, 8.95); r.rotation_euler = (0, 0, rad(-6)); D.objects['lap-lid'].rotation_euler = (rad(-106), 0, 0); lid = D.objects['lap-lid']; W = 7.4; o = area('page', (0, 0, 0), (W * .9, W * .56), 3600, (0, 0, 1), '#ffe0b0', glossy=False, spread=160); o.parent = lid; o.location = (0, -W * .33, -.12); o.rotation_euler = (0, 0, 0)
def light():
    if DAY: world('#bcd3ea', .5); area('sky', (0, -40, 40), (90, 40), 90000, (0, 10, 8), '#dbe8f5', glossy=True); s = D.lights.new('sun', 'SUN'); s.energy = 5.; s.angle = rad(1.2); s.color = lin('#ffd9a6')[:3]; q = D.objects.new('sun', s); bpy.context.collection.objects.link(q); q.rotation_euler = (rad(62), 0, rad(-28)); return
    world('#0b1226', .35); area('lamp', (-30, -46, 52), (6, 6), 52000, (0, -14, 0), '#ffb469', glossy=True); area('moon', (52, -34, 58), (14, 14), 30000, (-6, 8, 6), '#93a9e8', glossy=False); area('far', (0, -80, 14), (70, 8), 6000, (0, 0, 12), '#6f88c4', glossy=True); area('in', (-2, 30, 28), (30, 3), 2600, (-2, 38, 10), '#ff9d55', glossy=False)
    [panel(f'win{i}', (x, -92, z), (w, h), p, (0, 0, 12), c, .15) for i, (x, z, w, h, p, c) in enumerate(((-34, 30, 5, 8, 5., '#ffc27a'), (-20, 18, 4, 7, 3., '#ffb765'), (12, 34, 5, 7, 4., '#cfe0ff'), (30, 22, 6, 9, 5., '#ffcf94')))]      # the house across the street, seen in the glass
def build():
    bpy.context.scene.world = None; building(); goods(); device(); light()
    k = dict(street=[0, 11., -44., 14.6, 2.2, 4., 13.2, 34.], desk=[0, 1.6, -9.5, 15.2, -2.4, 12., 11.4, 40.], shelf=[0, 2., 13., 15., -2., 37., 15.5, 30.])[CAM]; hand([k, [.1, *k[1:]]], .1, sway=0, tilt=0, fstop=dict(street=.5, desk=.10, shelf=.25)[CAM], focus=[[0, *dict(street=(-2, 6, 12), desk=(-2.6, 12, 11.5), shelf=(-2, 37, 12))[CAM]]], shutter=0, roll=[[0, -1.]])
if __name__ == '__main__': run(build, .1, samples=48, bounces=4)
