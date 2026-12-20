import bpy,sys,mathutils
from pathlib import Path
base=Path.cwd()
sys.path.insert(0,str(base/'Blender'/'src'))
from core import *
cache.update({m.name:m for m in bpy.data.materials})
for o in layer('林木 · 秋色').all_objects:
 x,y,h=o.location
 if (-33<x<-17 and 239<y<261) or (-13<x<3 and 268<y<285) or (32<x<156 and 138<y<150.5):print('tree',o.name,round(x,1),round(y,1),round(o.dimensions.z,1))
from mathutils import Vector
def inspect(name,f):
 o=bpy.data.objects[name]
 mx=o.matrix_world
 for p in o.data.polygons:
  vs=np.array([tuple(mx@o.data.vertices[i].co) for i in p.vertices])
  (a,b,c),(d,e,h)=vs.min(axis=0),vs.max(axis=0)
  m=o.data.materials[p.material_index].name
  if f(a,b,c,d,e,h,m):print(o.name[:7],m,p.index,'%.3f %.3f %.2f : %.3f %.3f %.2f'%(a,b,c,d,e,h))
inspect('北区 · 林带、边庭与交通岛',lambda x,y,z,d,e,h,m:abs(h-z)<.005 and h>.4 and -30<x<-25 and y<258 and e>243)
inspect('北区 07  ·  餐厅后勤与三个屋面小塔',lambda x,y,z,d,e,h,m:h-z<.01 and -33<x<-30 and y<256 and e>243 and d>-32.3)
inspect('东园 · 永進無止景石与绿带步道',lambda x,y,z,d,e,h,m:h-z<.01 and y<150.2)
