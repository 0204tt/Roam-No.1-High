"""Oblique viewing calibration; solve deltas around a manually framed camera."""
import numpy as np
from pathlib import Path
def P(u,v):return (u-700)/2.6,(1635-v)/2.6
src=Path(__file__).with_name('match.py').read_text(encoding='utf-8-sig')
exec(src[src.index('tower='):src.index('lines=[')])
def render(parameters,pts):
    x,y,z,u,v,w,lens,sy=parameters
    D=np.array([x,y,z]);t=np.array([u,v,w])-D
    t/=np.linalg.norm(t);r=np.cross(t,(0,0,1));r/=np.linalg.norm(r)
    top=np.cross(r,t);x,y,d=np.array([r,top,t])@(pts-D).T
    return np.stack([603+1206*lens/36*x/d,339.5+1206*(sy-lens/36*y/d)],1)
settings={
 '01':([-2,-248,111,-2,0,5.4,28,0],[4,13,8,10,3,8,1.9,.008]),
 '03':([-.23,-120.5,8.18,-.23,7,5.1,33,-.077],[.7,1.3,.45,2.6,1.,1.7,1.12,.011]),
 '28':([208.6,-73.95,80.5,93.5,89.6,14.2,24.22,0],[5,5,4,5,5,3,1.,.01])}
for ref,i,tests in checks:
    original,delta=map(np.asarray,settings[i]);p=np.array([t[1] for t in tests]);xy=np.array([[t[2],t[3]-137] for t in tests])
    def res(X):
        d=(render(original+delta*X,p)-xy)
        if i=='03':d[4:]*=.53
        return np.r_[d.flatten(),7*X]
    X=original*0.
    for _ in range(14):
        J=np.stack([(res(X+d*.00001)-res(X))/.00001 for d in np.eye(8)],1)
        X+=np.linalg.lstsq(J,-res(X),rcond=None)[0]
    new=original+delta*X
    print(i,','.join('%.6g'%f for f in new));print('residuals',np.round(render(new,p)-xy,1))
