import bpy,sys,math,io,gzip,base64,json
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'Blender'/'src'))
import life
scene=bpy.context.scene
scene.frame_set(1)
people={}
def capture(name,items,pace=0.,period=24,angle=None):
    people[name]=items,pace,period
life._section=capture
life.group=life.zone=life.sphere=life.flush=lambda *a,**kw:None
life.build()
members=[]
buf=io.BytesIO()
for obj in next(g for g in scene.collection.children if g.name[:2]=='60').objects:
    m=obj.data
    if obj.name not in people:print('skip',obj.name);continue
    items,pace,period=people[obj.name]
    parts=[]
    q=life._Batch(True)
    orig=q.profile;head=-1
    def profile(rings,mat):
        global head
        if mat in life._SKIN and len(rings)==5 and len(rings[0])==9:head=len(q.v)+18
        orig(rings,mat)
    q.profile=profile
    for item in items:
        life._person(q,item,0)
        x,y,z,yaw,mode,_,_,_=item
        parts.append([len(q.v),round(x,4),round(-y,4),round(z,3),mode,head])
    assert len(q.v)==len(m.vertices)
    n=len(m.loop_triangles)
    indices=np.empty((n,3),'i4');m.loop_triangles.foreach_get('vertices',indices.ravel())
    ids=np.empty((n,1),'i4');m.loop_triangles.foreach_get('material_index',ids.ravel())
    sortkeys=np.unique(indices*512+ids)//512
    for p in parts:p[0]=int(np.searchsorted(sortkeys,p[0]));p[5]=int(np.searchsorted(sortkeys,p[5]))
    vx,vz=0.,0.
    if pace:
        assert len(m.shape_keys.key_blocks)==8
        fs=obj.animation_data.action.layers[0].strips[0].channelbag(obj.animation_data.action_slot).fcurves
        vx=round((fs[0].evaluate(385)-fs[0].evaluate(1))*24/384,6)
        vz=round((fs[1].evaluate(1)-fs[1].evaluate(385))*24/384,6)
        assert abs(math.hypot(vx,vz)-pace)<.001,(obj.name,vx,vz,pace)
        poses=[]
        for k in m.shape_keys.key_blocks:
            p=np.empty((len(m.vertices),3),'f4');k.data.foreach_get('co',p.ravel())
            p=p[sortkeys][:,[0,2,1]];p[:,2]*=-1
            poses.append(p)
        delta=np.rint((np.array(poses[1:])-poses[0])*1000).astype('<i2')
        buf.write(delta.tobytes())
    print(obj.name,len(sortkeys),vx,vz,period,parts[0][1:4])
    members.append([obj.name,len(sortkeys),vx,vz,period,parts])
raw=gzip.compress(buf.getvalue(),6,mtime=0)
print('gzip',len(raw))
(here/'poses.gz').write_bytes(raw)
(here/'faceMotion.json').write_text(json.dumps(members,ensure_ascii=False,separators=(',',':')),encoding='utf8')
