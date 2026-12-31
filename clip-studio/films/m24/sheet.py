"""m24: all 500 bottles in order, seen straight on, as one see-through picture for the phone's page; or only the found one, large. .venv3d/bin/python sheet.py OUT.png [pixels to a unit, 60] [one]"""
import sys; out = sys.argv[1]; ONE = 'one' in sys.argv; K = int(sys.argv[2]) if len(sys.argv) > 2 else 60; sys.argv = sys.argv[:1]
from show import *
for o in list(D.objects): D.objects.remove(o, do_unlink=True)
bpy.context.scene.world = None; me = bottle_mesh(48)
for r in range(ROWS):
    for c in range(COLS):
        if ONE and (c, r) != FOUND: continue
        o = add(f'b{c}-{r}', me); o.color = (*colour(c, r), 1.); o.location = ((c - (COLS - 1) / 2) * 1.4, 0, ((ROWS - 1) / 2 - r) * 2.0 - .02)
        if ONE: o.location = (0, 0, -.02)
world('#ffffff', .55, hdri='studio_small_09_2k.hdr', hdri_power=.5); area('key', (-30, -60, 50), (14, 14), 90000, color='#fff4e6', glossy=False); panel('pl', (-24, -40, 0), (8, 90), 3., look=(0, 0, 0)); panel('pr', (30, -40, 0), (5, 90), 2., look=(0, 0, 0))
c = D.cameras.new('cam'); o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); S = bpy.context.scene; S.camera = o; c.type = 'ORTHO'; c.ortho_scale = 2.0 if ONE else ROWS * 2.0; o.location = (0, -60, 0); o.rotation_euler = (rad(90), 0, 0); r = S.render; r.engine = 'CYCLES'; S.cycles.samples = 48 if ONE else 12; S.cycles.use_denoising = True; r.film_transparent = True; r.resolution_x, r.resolution_y = COLS * 14 * K // 10, (1 if ONE else ROWS) * 2 * K; r.resolution_x = 14 * K // 10 if ONE else r.resolution_x; S.view_settings.view_transform = 'Khronos PBR Neutral'; S.view_settings.exposure = .1; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = out; bpy.ops.render.render(write_still=True)
