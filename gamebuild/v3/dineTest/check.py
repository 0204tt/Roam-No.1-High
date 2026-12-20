import bpy,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Blender'/'src'))
from core import *
def inspect(name,f):
 o=bpy.data.objects[name];mx=o.matrix_world
 for p in o.data.polygons:
  vs=np.array([tuple(mx@o.data.vertices[i].co) for i in p.vertices]); (a,b,c),(d,e,h)=vs.min(axis=0),vs.max(axis=0)
  m=o.data.materials[p.material_index].name
  if f(a,b,c,d,e,h,m):print(o.name[:7],m,p.index,'%.3f %.3f %.2f : %.3f %.3f %.2f'%(a,b,c,d,e,h))
print([o.name for o in scene.objects if o.name.startswith(('东岸','东院 · 04'))])
for o in list(scene.objects):
 if o.name.startswith(('北区 · 林带','东岸','东院 · 04')): inspect(o.name,lambda x,y,z,d,e,h,m: h-z<.01 and h>.17 and h<3 and ((41<d and x<43) or (149<d and x<152) or (110<d and x<114)) and y<149 and e>138)
