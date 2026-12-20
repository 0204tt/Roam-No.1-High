import bpy
s=bpy.context.scene
for c in s.collection.children:
 if '林' in c.name or c.name[:2] in ['70','90','60']:continue
 print(c.name)
 for o in c.all_objects:
    p=tuple(round(x,1) for x in o.location)
    d=tuple(round(x,1) for x in o.dimensions)
    print(' ',o.name,p,d,len(o.data.vertices) if o.type=='MESH' else '-',str([m.name for m in o.data.materials])[:90])
