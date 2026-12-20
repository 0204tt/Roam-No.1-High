"""Extract vector contours for the red lettering, not a photograph pasted over the wall.
Run once via system Python + NumPy/Pillow. The portable output is assets/stone.json.
"""
from pathlib import Path
from PIL import Image
import numpy as np, json,sys
root=Path(__file__).resolve().parents[1]
f=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'refs'/'5452.png'
r,g,b=np.array(Image.open(f)).astype('f')[1277:1357,260:950,:3].transpose(2,0,1)
m=((r-g>46)&(r-b>33)&(g<147))
# collect grid boundary, projected onto a 15.1 x 2.05 metre granite slab
edges={}
def add(a,b):
    if (b,a) in edges: del edges[(b,a)]
    else: edges[(a,b)]=True
for j,i in zip(*np.where(m)):
    x,y=int(i),int(j)
    v=[(x,y),(x+1,y),(x+1,y+1),(x,y+1)]
    for a,b in zip(v,v[1:]+v[:1]):add(a,b)
starts={}
for a,b in edges:starts.setdefault(a,[]).append(b)
out=[]
while starts:
    p=next(iter(starts));cont=[p]
    while True:
        q=starts[p].pop()
        if not starts[p]:del starts[p]
        if q==cont[0]:break
        cont.append(q);p=q
    if len(cont)<8:continue
    a=np.array(cont,dtype='f')
    for _ in range(2):a=.46*a+.27*(np.roll(a,1,axis=0)+np.roll(a,-1,axis=0))
    coords=[(round(float((x-345)*.02175),4),round(float(2.0-y*.0217),4)) for x,y in a]
    out.append(coords)
(root/'assets'/'stone.json').write_text(json.dumps(out,separators=(',',':')))
print('Calligraphic contours',len(out),sum(map(len,out)))
