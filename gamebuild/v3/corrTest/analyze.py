import bpy,numpy as np,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]/'Blender'/'src'))
from core import *
cache.update({m.name:m for m in bpy.data.materials})
if 'run' in sys.argv:
    exec((here.parent/'corridor.py').read_text(encoding='utf-8-sig'))
    bpy.context.view_layer.update()
ls=[]
for c in scene.collection.children:
    if c.name.startswith('90'):continue
    for o in c.objects:
        if o.type!='MESH':continue
        w=o.matrix_world
        a=np.array([w@Vector(v) for v in o.bound_box])
        x,y,z=a.min(0);p,q,r=a.max(0)
        if z>3.5 or r<.27:continue
        for i,(X1,Y1,X2,Y2) in enumerate([(-66,60,-44,68),(-11,72,10,80),(9,153,19,165)]):
            if p<X1 or q<Y1 or x>X2 or y>Y2:continue
            vs=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',vs)
            vs=(vs.reshape(-1,3)@np.array(w.to_3x3()).T+np.array(w.translation))
            v=vs[(vs[:,0]>X1)&(vs[:,0]<X2)&(vs[:,1]>Y1)&(vs[:,1]<Y2)&(vs[:,2]<3.5)&(vs[:,2]>.28)]
            if len(v):ls.append([i,o.name,len(v),' '.join('%.2f'%t for t in [*v.min(axis=0),*v.max(axis=0)])])
            elif o.name.startswith('德源'):ls.append([i,o.name,len(v),'all: '+' '.join('%.2f'%t for t in [x,y,z,p,q,r])])
for l in sorted(ls):print(*l)
