"""The pictures on the phone's juice page: two pomegranates and seeds on nothing. .venv3d/bin/python cut.py   → media/art/pom.png"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import show; from show import *
def build():
    bpy.context.scene.world = None; world('#ffffff', .3, hdri='studio_small_09_2k.hdr', hdri_power=.5); area('k', (-14, -18, 18), (4, 4), 9000, look=(0, 0, 0), color='#fff1e0'); area('r', (14, 8, 10), (6, 6), 5000, look=(0, 0, 0), color='#ffb0a0'); panel('p', (12, -10, 4), (3, 14), 4, look=(0, 0, 0))
    for p, w, r in (((-2.0, 0, -1.0), 8.2, (24, 14, 20)), ((3.0, 2.6, 1.9), 6.0, (-30, -24, 150))): o = real.scan('food_pomegranate_01', width=w); h = empty('h'); o.parent = h; o.location = (0, 0, -o['h'] / 2); h.location = p; h.rotation_euler = [rad(x) for x in r]
    m = mat('aril', '#d1001f', rough=.04, coat=1., trans=.62, ior=1.38); bsdf(m).inputs['Subsurface Weight'].default_value = .5; bsdf(m).inputs['Emission Color'].default_value = lin('#ff0a26'); bsdf(m).inputs['Emission Strength'].default_value = .14; rnd = random.Random(2)
    for k in range(34): me = seedmesh(k % 5); me.materials.append(m); o = add(f'a{k}', me); a = rnd.uniform(0, 6.28); q = rnd.uniform(4.2, 6.6); o.location = (q * math.cos(a), rnd.uniform(-5, 2), q * math.sin(a) * .95); o.scale = (rnd.uniform(.42, .72),) * 3; o.rotation_euler = [rnd.uniform(0, 6) for _ in range(3)]
    c = D.cameras.new('c'); o = D.objects.new('c', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_width = 36; c.lens = 80; o.location = (0, -32, 1.5); o.rotation_euler = (Vector((0, 0, .1)) - o.location).to_track_quat('-Z', 'Y').to_euler(); S = bpy.context.scene; S.render.resolution_x = S.render.resolution_y = 1000; S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 48; S.cycles.use_denoising = True; S.view_settings.view_transform = 'Khronos PBR Neutral'; S.render.filepath = ART + 'pom.png'; bpy.ops.render.render(write_still=True)
for o in list(D.objects): D.objects.remove(o, do_unlink=True)
build()
