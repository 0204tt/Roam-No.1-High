import bpy,math,numpy as np
from pathlib import Path
work=Path(__file__).parent
scene=bpy.context.scene
out=(work/'info.txt').open('w',encoding='utf8')
def log(*a): print(*a,file=out)
for c in scene.collection.children:
    g=c.name[:2]
    if g in ('90','远景'):continue
    if g=='林木':
        for d in sorted(set(o.data for o in c.objects),key=lambda x:x.name):
            n=len(d.vertices)
            xyz=np.empty(n*3,np.float32);d.vertices.foreach_get('co',xyz)
            xyz.shape=(-1,3); rings=xyz[xyz[:,2]<1.]
            obj=next(o for o in c.objects if o.data==d)
            log('T',d.name, xyz.min(0).round(2),xyz.max(0).round(2), np.max(abs(rings),axis=0).round(2) if len(rings) else '',np.round(obj.scale[:],3),np.round(obj.location[:],2))
        continue
    for o in c.objects:
        if o.type!='MESH':continue
        xyz=np.empty(len(o.data.vertices)*3,np.float32)
        o.data.vertices.foreach_get('co',xyz);xyz.shape=(-1,3)
        m=np.array(o.matrix_world);xyz=xyz@m[:3,:3].T + m[:3,3]
        if len(xyz)==0:continue
        log(g,o.name,len(xyz),xyz.min(0).round(2),xyz.max(0).round(2),','.join(i.name for i in o.data.materials)[:120])
out.close()
