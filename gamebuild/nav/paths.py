import numpy as np
g=np.fromfile('grid.bin','u1').reshape((3968,3584))
r=np.fromfile('raw.bin','u1').reshape(g.shape)
def A(x,y):return int(y*8+816),int(x*8+1808)
def inspect(x,y):
 i,j=A(x,y)
 a=g[i,j];b=r[i,j]
 print('%7.2f %7.2f'%(x,y), ('walkable h=%.2f'%((int(a)-126)/50) if a else 'blocked' if not b else 'unreachable'))
def ascii(x,y,x2,y2,m=8):
 i,j=A(x,y);b,c=A(x2,y2)
 for u in range(b,i,-m):
  print('%4d '%(u/8-102)+''.join('.' if g[u,k] else 'x' if r[u,k] else '#' for k in range(j,c,m)))
if __name__=='__main__':
 for x,y in [(12.8,-90.8),(0,-92),(0,-82),(0,-62.6),(13,-50),(0,-31),(0,0),(-137.53846,83.33846),(-145,274),(-147,0),(-147,-17),(-52,64),(3.65,75),(169.22,87.1),(165.46,0),(188,76),(185,100),(155,35),(0,132),(0,218),(0,248),(90,365),(191,280)]:inspect(x,y)
 ascii(-225,-94,218,386,32)
