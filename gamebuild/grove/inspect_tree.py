import bpy,json,math,collections
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
scene=bpy.context.scene
samples=[];species={}
for o in scene.objects:
    if o.type!='MESH' or not o.data.name.startswith('Plant.'):continue
    name=o.data.name
    species.setdefault(name,[]).append(o)
    samples.append([name,*[round(c,3) for c in [*o.location,*o.scale,o.rotation_euler.z]],*[round(c,4) for c in o.color[:3]]])
for name in sorted(species):
    oo=species[name]
    z=[o.scale.z for o in oo]
    ob=oo[0];print(name,len(oo),round(min(z),2),round(max(z),2),len(ob.data.vertices),len(ob.data.polygons),sorted(set(o.name.split('.')[0] for o in oo)),[[round(q,2) for q in p] for p in list(ob.bound_box)[::6]])
print(len(samples))
(here/'trees.json').write_text(json.dumps(samples,separators=(',',':')))
