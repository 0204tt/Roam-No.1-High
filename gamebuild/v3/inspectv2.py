import bpy,mathutils
for o in bpy.context.scene.objects:
 if o.type=='CAMERA' or any(t in o.name for t in ['竹风','谦初','刘','纪念','衣襟','长衫','罗','春','华','秋','实','林间石径','东教学楼','高三']):
  if o.type not in ('MESH','CAMERA'):continue
  v=[o.matrix_world@mathutils.Vector(x) for x in o.bound_box]
  print('XYZ',o.name,tuple(round(x,2) for x in o.location),[round(min(x),2) for x in zip(*v)],[round(max(x),2) for x in zip(*v)])
