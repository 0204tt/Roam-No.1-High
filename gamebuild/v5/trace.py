import bpy, numpy as np
for o in bpy.data.objects:
 if o.type!='MESH' or o.users_collection[0].name[:2] not in ('30','20','11','12','13','14','15','16'): continue
 m=o.data;vs=np.empty((len(m.vertices),3),'f4');m.vertices.foreach_get('co',vs.ravel());q=np.array(o.matrix_world,'f4');vs=vs@q[:3,:3].T+q[:3,3]
 mask=(vs[:,0]>8)&(vs[:,0]<32)&(vs[:,1]>155.65)&(vs[:,1]<163.9)&(vs[:,2]<4.1)&(vs[:,2]>.205)
 if not mask.any():continue
 print(o.name,len(vs[mask]),vs[mask].min(axis=0),vs[mask].max(axis=0))
 for ma in set(m.materials):
  coords=set()
  for p in m.polygons:
   if m.materials[p.material_index]!=ma:continue
   for i in p.vertices:
    if mask[i]: coords.add(tuple(round(float(v),2) for v in vs[i]))
  if coords: print(ma.name, [(min(k),max(k)) for k in zip(*coords)],sorted(set([x[0] for x in coords]))[:22])
