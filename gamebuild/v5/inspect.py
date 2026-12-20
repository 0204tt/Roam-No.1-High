import bpy
for o in bpy.data.objects:
 if o.type not in ('MESH','CURVE'):continue
 pts=[o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box];lo,hi=[list(map(f,zip(*pts))) for f in (min,max)]
 if ('32'==o.users_collection[0].name[:2] or (lo[0]<27 and hi[0]>-15 and lo[1]<164 and hi[1]>133 and lo[2]<4 and hi[2]>.22 and (hi[0]-lo[0])<125) or '旗' in o.name):
  print(o.name,o.users_collection[0].name[:2],*[round(z,3) for z in lo+hi])
