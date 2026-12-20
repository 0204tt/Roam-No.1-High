from pathlib import Path
import base64,gzip,json,collections,numpy as np
s=(Path(__file__).parents[2]/'Walk/campus.js').read_text(encoding='utf-8-sig')
meta=json.loads(s.split('=',1)[1].split(';\n')[0]); b=gzip.decompress(base64.b64decode(s.split('SITE_PACK="')[1].split('"')[0]))
off=0
boxes=[]
for n,g,k,t,*_ in meta:
 pts=np.frombuffer(b,np.int32,k*3,off).reshape(3,-1).cumsum(axis=1).T/4000
 pts=pts[:,[0,2,1]];pts[:,1]*=-1
 colors=np.frombuffer(b,np.uint32,k,off+12*k)
 tri=np.frombuffer(b,np.int32,t,off+16*k).cumsum().reshape(-1,3)
 off+=k*16+t*4
 if g in ('60','70') or not len(pts):continue
 P=pts[tri]
 mi=P.min(axis=1);ma=P.max(axis=1)
 A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
 reg=(mi[:,0]<80)&(ma[:,0]>20)&(mi[:,1]<105)&(ma[:,1]>45)&(ma[:,2]>.035)
 for a in range(3):
  for i in np.nonzero(reg&(A>.13)&(ma[:,a]-mi[:,a]<1e-5))[0]:
    p=np.delete(mi[i],a);q=np.delete(ma[i],a)
    boxes.append([a,n,int(colors[tri[i,0]]).to_bytes(4,'little').hex(),mi[i,a],*p,*q,A[i]])
print('faces',len(boxes))
from collections import defaultdict
conf=defaultdict(lambda:[0,0,None]);seen=set()
for a in range(3):
 B=[s for s in boxes if s[0]==a];P=np.array([s[3:] for s in B])
 if not len(B): continue
 for i,line in enumerate(B):
  t=P[i];area=(np.minimum(P[:,3:5],t[3:5])-np.maximum(P[:,1:3],t[1:3])).clip(0).prod(axis=1)
  for j in np.nonzero((area>.18)&(abs(P[:,0]-t[0])<.003))[0]:
    if j<=i or line[2]==B[j][2]:continue
    key=(a,line[1][:14]+':'+line[2],B[j][1][:14]+':'+B[j][2],round(abs(t[0]-P[j,0]),5))
    v=conf[key];v[0]+=area[j];v[1]+=1;v[2]=np.round(t,3)
for k,v in sorted(conf.items(),key=lambda t:-t[1][0])[:18]:print(k,round(v[0],1),v[1],v[2])
