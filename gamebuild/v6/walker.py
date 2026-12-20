"""Replace the two riders south of Deyuan in both the scene and web pose stream."""
import base64
import gzip
import json
from pathlib import Path
import sys

import bpy
import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root /'Blender'/'src'))
import core
import life

core.cache.update({m.name: m for m in bpy.data.materials})
old = '北环 · 骑行'
title = '德源楼南 · 结伴步行'
crowd = root / 'gamebuild' / 'crowd'
groups = json.loads((crowd / 'motion.json').read_text(encoding='utf-8'))
index, = [i for i, group in enumerate(groups) if group[0] == old]
previous = groups[index]

# life._person plants a foot over 0.63 m during 58% of one walking cycle.
# Match ground speed to that contact interval. Keep the original path length.
period = 24
speed = 1.09
seconds = 15.958 * previous[2] / speed
x, y = core.P(535, 1301)
items = [
    (x-.095, y-.55, .100,  .035, 'walk', 37, .07, None),
    (x+.095, y+.55, .100, -.035, 'walk', 35, .45, None),
]
bpy.context.scene.frame_set(1)
for name in (old, title):
    ob = bpy.data.objects.get(name)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
life._section(title, items, speed, period, 0.)
obj = bpy.data.objects[title]
for curve in obj.animation_data.action.fcurves:
    last = curve.keyframe_points[-1]
    last.co = (1 + seconds*24, seconds*speed if curve.array_index == 0 else 0.)
    curve.update()
bpy.context.scene.frame_set(1)

# Same exported vertex ordering as mesh.py: split vertices by material and
# map the index boundaries of both people before serializing the seven deltas.
mesh = obj.data
tri = mesh.loop_triangles
verts = np.empty((len(tri), 3), 'i4')
mats = np.empty((len(tri), 1), 'i4')
tri.foreach_get('vertices', verts.ravel())
tri.foreach_get('material_index', mats.ravel())
keys = np.unique(verts*512 + mats) // 512
parts = []
q = life._Batch(True)
for item in items:
    life._person(q, item, 0)
    end = int(np.searchsorted(keys, len(q.v)))
    parts.append([end, round(item[0], 4), round(-item[1], 4), item[2], 'walk'])
assert len(q.v) == len(mesh.vertices) and parts[-1][0] == len(keys)
poses = []
for k in mesh.shape_keys.key_blocks:
    p = np.empty((len(mesh.vertices), 3), 'f4')
    k.data.foreach_get('co', p.ravel())
    p = p[keys][:, [0, 2, 1]]
    p[:, 2] *= -1
    poses.append(p)
assert len(poses) == 8
clip = np.rint((np.array(poses[1:]) - poses[0]) * 1000).astype('<i2').tobytes()

# Reuse the stock crowd clips byte for byte outside this pair. The seventh
# metadata field is an optional route duration; all other jobs keep 15.958 s.
def size(group):
    return group[1]*3*7*2 if group[2] or group[3] else 0

raw = gzip.decompress((crowd / 'poses.gz').read_bytes())
assert len(raw) == sum(map(size, groups))
start = sum(map(size, groups[:index]))
raw = raw[:start] + clip + raw[start+size(previous):]
groups[index] = [title, len(keys), speed, 0., period, parts, round(seconds, 5)]
assert len(raw) == sum(map(size, groups))
src = (crowd / 'people.template.js').read_text(encoding='utf-8-sig')
src = src.replace('period,parts] of META', 'period,parts,len=15.958] of META')
src = src.replace('      const len=15.958;\n', '')
src = src.replace("mode==='ride'?1.72:.78", '.78')
src = src.replace("            if(mode==='ride'){foot.elements[0]=1.67;foot.elements[10]=.94;}\n", '')
assert 'len=15.958] of META' in src and "'ride'" not in src
src = src.replace('@meta@', json.dumps(groups, ensure_ascii=False, separators=(',', ':')))
src = src.replace('@data@', base64.b64encode(gzip.compress(raw, 6, mtime=0)).decode())
(root / 'Walk' / 'people.js').write_text(src, encoding='utf-8')
print(title, len(keys), 'vertices;', period, 'frames;', parts, flush=True)
