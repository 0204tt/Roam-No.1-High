import bpy,sys
from pathlib import Path
base=Path.cwd();sys.path.insert(0,str(base/'Blender'/'src'))
from core import *
exec((base/'gamebuild/v3/dining.py').read_text(encoding='utf-8-sig').replace("deck=.174","deck=.174;globals()['edges_xy']=north_edge,south_edge"))
print('labels',[(o.name,tuple(round(c,2) for c in o.location),tuple(round(c,2)for c in o.dimensions)) for o in scene.objects if o.name in ['北餐厅','西餐厅']])
print('nav',bpy.data.objects['西餐厅 · 入口台阶'].get('nav'))
d=bpy.context.evaluated_depsgraph_get()
for x,y in [(-5.96,274.6),(-22,249.42),(131.1,146.3),(127.6,153.25)]:
 print('ray',x,y)
 for z in (2.1,1.7,.9,.68):
  flag,loc,n,p,o,m=scene.ray_cast(d,(x,y,z),(0,0,-1),distance=z+.2)
  print(o.name if o else None,tuple(round(c,3) for c in loc))
def sweep():
 ds={}
 for t in range(408,1546,4):
  i=t/10
  for part in range(1,31):
   yy=round(edges_xy[1](i)+(edges_xy[0](i)-edges_xy[1](i))*part/31,2)
   flag,loc,n,p,o,m=scene.ray_cast(d,(i,yy,2.6),(0,0,-1),distance=2.9)
   if flag and loc.z>.289:ds.setdefault(o.name,[]).append((i,yy,round(loc.z,2)))
 for k,v in ds.items():print('intrusion?',k, v[:6],v[-4:])
sweep()
def front():
 for x,y,dx,dy in [(-5.96,274.6,0,1),(-22,249.42,-1,0)]:
  for alt in [.3,.6,1.1,1.9,2.2,4.1,5.20,5.50,6.1]:
   flag,loc,n,p,o,m=scene.ray_cast(d,(x,y,alt),(dx,dy,0),distance=15.)
   print(x,alt,'touch',o.name if o else None,tuple(round(c,2) for c in loc))
front()
root=base/'gamebuild/v3/dineTest'
def output():
 src=(base/'gamebuild/mesh.py').read_text(encoding='utf-8-sig')
 src=src[:src.index('# Save a display-referred')]
 src=src.replace("out=home.parent/'Walk'","out=root")
 exec(src,globals())
output()
