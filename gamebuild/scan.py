import bpy, json
from pathlib import Path
g=bpy.context.evaluated_depsgraph_get()
for c in bpy.context.scene.collection.children:
 if c.name[:2] in ('90','林木','远景'):continue
 print('----',c.name)
 for o in c.objects:
    m=o.evaluated_get(g).to_mesh()
    print(o.name, len(m.vertices), len(m.loop_triangles), ','.join(map(lambda x:str(round(x,1)),o.location)),' '.join(mat.name for mat in m.materials)[:125])
    o.evaluated_get(g).to_mesh_clear()
print('MATS',[(m.name,tuple(round(x,2) for x in m.diffuse_color[:3])) for m in bpy.data.materials if not m.name.startswith('#')][:115])
