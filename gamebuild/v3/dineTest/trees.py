import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Blender'/'src'))
from core import *
for o in layer('林木 · 秋色').all_objects:
 x,y,z=o.location
 if 36<x<158 and 132<y<155 or -31<x<-23 and 236<y<265:
  print(o.name,x,y)
d=bpy.context.evaluated_depsgraph_get()
for x in (41,43,72,75,78,81,84,101,109,112,125,133,135,138,144,149,151):
 print(x,[(y,r[4].name[:8],round(r[1].z,2))for y in ([138.7,139.8,152,154]if x<46 else [150.3,151.4,152.5,155.,156.])for r in[scene.ray_cast(d,(x,y,4),(0,0,-1),distance=4.3)]if r[0]])
