"""Still study for idea 4 «يوم الافتتاح»: a dark hall, one light, something big under a silk cover. STAGE=a the cover on, b the site standing where it was."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; from real import *
DUR = .5; ST = os.environ.get('STAGE', 'a'); ART = os.path.join(HERE, 'art/shop')


def build():
    world('#0a0a10', .10); N = round(DUR * FPS) + 2
    fl = surf('floor', 'concrete_pavement_02', .16, '#2a2830', 1.3, .33, .5, .004, coat=.55, coat_rough=.07); q = rbox('fl', (60, 60, .2), .01, 1, fl, (0, 0, -.1))
    wl = surf('wall', 'clay_plaster', .12, '#1a1820', 1.2, 1.0, .5, .01); rbox('w', (60, .4, 16), .01, 1, wl, (0, 11, 8))
    # a long lamp in the ceiling and its thin frame
    lampm = mat('lamp', '#ffffff', emit='#ffe7c8', emit_power=16); rbox('lamp', (5.6, .16, .05), .02, 2, lampm, (0, .2, 5.0)); rbox('lamp2', (.16, 3.0, .05), .02, 2, lampm, (-2.72, 1.7, 5.0)); rbox('lamp3', (.16, 3.0, .05), .02, 2, lampm, (2.72, 1.7, 5.0)); rbox('lamp4', (5.6, .16, .05), .02, 2, lampm, (0, 3.2, 5.0))
    area('top', (0, 1.6, 4.9), (5.4, 3.0), 420, (0, 1.2, 0), '#ffe3c2', spread=110); area('rimL', (-6.5, 6.5, 2.6), (.6, 4), 300, (0, 1.2, .6), '#cdb8ee'); area('rimR', (6.8, 5.0, 1.6), (.5, 3), 260, (0, 1.2, .6), '#ffb877')
    area('wash', (0, 9.6, .3), (9, .3), 260, (0, 11, 3), '#6d4fa0', glossy=False)
    area('front', (2.4, -4.2, 3.6), (.35, 3.6), 260, (.2, .2, .6), '#ffe2bf'); area('edge', (-3.4, -1.5, .5), (.2, 3.4), 30, (0, 1, .6), '#c9b0ee')
    if ST == 'a':
        silk = None; c = scan('covered_car', None, silk, (-.12, 1.7, 0), 21, None, 1.98); 
        for m in D.materials:                                    # the cover becomes heavy dark satin; its own folds stay
            if 'car' not in m.name.lower() or not m.use_nodes: continue
            b = bsdf(m); [m.node_tree.links.remove(l) for l in list(m.node_tree.links) if l.to_node == b and l.to_socket.name in ('Base Color', 'Roughness', 'Metallic')]
            for k, v in {'Base Color': lin('#2b1420'), 'Roughness': .34, 'Metallic': .35, 'Specular IOR Level': .9, 'Anisotropic': .5, 'Coat Weight': .15, 'Coat Roughness': .3}.items(): b.inputs[k].default_value = v
            for n in m.node_tree.nodes:
                if n.type == 'NORMAL_MAP': n.inputs['Strength'].default_value = 1.7
        hand([[0, .3, -7.6, .55, .0, 1.0, 1.42, 47], [DUR, .28, -7.5, .55, .0, 1.0, 1.42, 47]], DUR, fstop=[[0, 1.2], [DUR, 1.2]], focus=[[0, 0, .2, .8], [DUR, 0, .2, .8]])
    else:
        W, H = 2.55, 4.05; g = slab('back', W + .10, H + .10, .12, .16, .02, mat('blk', '#0b0a0e', rough=.18, metal=.6, coat=1)); g.location = (0, 1.75, H / 2 + .16); g.rotation_euler = (rad(90), 0, 0)
        me = D.meshes.new('scr'); me.from_pydata([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, 0, H), (-W / 2, 0, H)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); s = add('scr', me, [screen_mat('scr', os.environ['PAGE'], 1.5, rough=.1)]); s.location = (0, 1.67, .16)
        area('glow', (0, 1.5, 1.6), (2.4, 3.6), 130, (0, -4, .2), '#ffcf9a', glossy=False)
        hand([[0, .75, -6.6, .80, 0, 1.2, 1.72, 34], [DUR, .7, -6.5, .8, 0, 1.2, 1.72, 34]], DUR, fstop=[[0, 1.6], [DUR, 1.6]], focus=[[0, 0, 1.6, 1.8], [DUR, 0, 1.6, 1.8]])


run(build, DUR, look='AgX', contrast='Medium High Contrast', exposure=.35)
