"""Pack every primary branch, a stratified sample of real leaves plus the actual whitewashed tree bases."""
import bpy,numpy as np,math,struct
from pathlib import Path
here=Path(__file__).resolve().parent
ff=open(here/'geometry.bin','wb')
meshes=sorted([m for m in bpy.data.meshes if m.name.startswith('Plant.')],key=lambda m:m.name)
rng=np.random.default_rng(14)
for m in meshes:
    name=m.name.split('.')[1]
    n=len(m.polygons)
    v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    st=np.empty(n,np.int32);m.polygons.foreach_get('loop_start',st)
    ma=np.empty(n,np.int32);m.polygons.foreach_get('material_index',ma)
    tint=np.empty(n,np.float32);m.attributes['foliar'].data.foreach_get('value',tint)
    ind=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',ind)
    facecount=np.diff(np.r_[st,len(ind)])
    bark=np.where(ma!=2)[0];bl=bark[facecount[bark]==4]
    bv=v[ind[st[bl,None]+np.arange(4)]]
    widths=np.linalg.norm(bv[:,0]-bv[:,1],axis=1)
    keep=(ma[bl]==0)|(widths>={'bare':.0010,'broad':.002,'bush':.022,'dawn':.00155,'pine':.0022}[name])
    bt=bv[keep]
    btcolor=np.where(ma[bl[keep]]==0,-1.,-.5)
    lf=np.where(ma==2)[0]
    k=min(len(lf),{'bare':580,'broad':4100,'bush':1100,'dawn':6100,'pine':4650}[name])
    sel=lf[((np.arange(k)+rng.random(k))*len(lf)/k).astype(int)]
    f=cv=facecount[sel]
    base=st[sel]
    # quadrilateral proxy per sampled leaf
    p0=v[ind[base]]
    p1=v[ind[base+np.where(f==8,2,1)]]
    p3=v[ind[base+np.where(f==8,6,f-1)]]
    p2=v[ind[base+np.where(f==8,4,2)]]
    q=p3-p1;d=np.where((f==3)[:,None],(p3+p1)*.5,p2)-p0
    lfact={'bare':1.23,'broad':1.77,'bush':1.53,'dawn':2.23,'pine':1.97}[name]
    wfact={'bare':1.23,'broad':2.15,'bush':1.83,'dawn':3.87,'pine':3.08}[name]
    q*=wfact*.5;d*=lfact
    lt=np.stack([p0,p0+d*.43-q,p0+d,p0+d*.48+q],axis=1)
    leafcolor=.34+.72*tint[sel]+.46*np.average(lt[:,:,2],axis=1)
    allv=np.concatenate([bt,lt],0)
    tone=np.concatenate([btcolor,leafcolor])
    # axis transform Blender to WebGL
    hall=allv[:,:,[0,2,1]].copy();hall[:,:,2]*=-1
    raw=np.column_stack([hall.reshape(-1,12),tone])
    ff.write(struct.pack('<I',len(tone)))
    ff.write(np.rint(raw*13300).astype('<i2').tobytes())
    print(m.name,len(bt),len(lt),len(allv)*2)
ff.close()
