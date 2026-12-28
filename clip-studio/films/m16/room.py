"""The architect's table of m16: a tablet among drawings, samples and a white model of the house, by a tall window in daylight. Built from the parts of m15/room.py.
 .venv3d/bin/python room.py OUTDIR --look=r,g,b --cam=a [--s=0..1 the sun, --lamp=0..1]  a quick picture
                                   --cam=a,b      the plates: the sky, the lamp and what each patch of the screen throws, apart; --mesh the shapes
                                   --sun=a:b      the sun alone, seen from station a, one picture per step of the visitor's finger"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, '..', 'm15', 'room.py')).read().split('exec(open(')[0]
exec(src.replace("GX, GY = 4, 3; GR = ['room'] + [f's{i}' for i in range(GX * GY)] + ['p0', 'p1']", "GX, GY = 3, 4; GR = ['room', 'lamp'] + [f's{i}' for i in range(GX * GY)]"))
clamp = lambda u, a=0., b=1.: max(a, min(b, u)); lerp = lambda a, b, u: a + (b - a) * u
PL2 = SC + 'plan.png'
def add(name, me, m, loc=(0, 0, 0), rot=(0, 0, 0), par=None, smooth=35): return link(name, me, m, par, loc, rot, smooth)
def cube(name, m, x0, x1, y0, y1, z0, z1, bv=.0004, par=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((lerp(x0, x1, v.co.x + .5), lerp(y0, y1, v.co.y + .5), lerp(z0, z1, v.co.z + .5)))) for v in bm.verts]
    if bv: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bv, .45 * min(x1 - x0, y1 - y0, z1 - z0)), segments=2, profile=.5, affect='EDGES')
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); return add(name, me, m, par=par, smooth=0)
def lathe(name, prof, m, loc, n=72, closed=False):
    V = [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for r, z in prof for j in range(n)]; F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]; me = D.meshes.new(name); me.from_pydata(V, [], F); return add(name, me, m, loc, smooth=60)
def rod(name, a, b, r, m, n=24, r2=None):
    a, b = Vector(a), Vector(b); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(name, me, m, smooth=40); o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); return o
SW, SH = .1580, .2107; LEAN = 17; BASE = Vector((0, -.108, .0105))      # the tablet's glass (3:4), how far it leans, its lower edge
qn = lambda u: clamp(u) ** 3 * (clamp(u) * (6 * clamp(u) - 15) + 10)
exec(open(os.path.join(HERE, 'room_set.py')).read())
