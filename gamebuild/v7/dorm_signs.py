import bpy,re
base=[o for o in bpy.context.scene.objects if o.name.startswith('北苑 · 学生宿舍电话墙标牌 ')]
letters=[o for o in bpy.context.scene.objects if re.fullmatch(r'学生宿舍(?:\.\d+)?',o.name)]
print('Dorm plaques / inscriptions',len(base),len(letters),flush=True)
assert len(base)==5 and len(letters)==10
for obj in base+letters:
    data=obj.data
    bpy.data.objects.remove(obj,do_unlink=True)
    if not data.users:bpy.data.meshes.remove(data)
assert len([o for o in bpy.context.scene.objects if o.name.startswith('北苑 · 校园电话 /')])==10
