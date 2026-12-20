import bpy,sys,mathutils
from pathlib import Path
base=Path.cwd()
sys.path.insert(0,str(base/'Blender'/'src'))
from core import *
cache.update({m.name:m for m in bpy.data.materials})
print('asphalt?',bpy.data.materials.get('asphalt'))
print('labels',[(o.name,tuple(round(c,2) for c in o.location)) for o in scene.objects if (o.name[:1] in '餐厅進無永')])
for o in layer('林木 · 秋色').objects:
 x,y,h=o.location
 if (-33<x<-15 and 240<y<261) or (-13<x<3 and 268<y<285) or (34<x<156 and 138<y<150):print('tree',o.name,round(x,1),round(y,1),round(o.dimensions.z,1))
def surf(xs,ys,height=5):
 d=bpy.context.evaluated_depsgraph_get()
 keys={}
 for y in ys:
  row=[]
  for x in xs:
   flag,loc,_,idx,obj,_=scene.ray_cast(d,(x,y,height),(0,0,-1),distance=height+.3)
   if not flag:row.append('??');continue
   k=obj.name[:10]+' '+(obj.data.materials[obj.data.polygons[idx].material_index].name if idx<len(obj.data.polygons) else '-')
   if k not in keys:keys[k]=chr(65+len(keys))
   row.append('%s%02d'%(keys[k],round(loc.z*100)))
  print(y,' '.join(row))
 print(keys)
surf(range(36,158,4),range(152,135,-1),3.3)
surf(range(-32,-10,2),range(260,240,-1),2.6)
surf(range(-15,6,2),range(285,269,-1),2.6)
