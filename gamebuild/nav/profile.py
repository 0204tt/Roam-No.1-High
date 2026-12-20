from paths import *
h=np.fromfile('alt.bin','f4').reshape(g.shape)
k=np.fromfile('hard.bin','u1').reshape(g.shape)
def sect(y,y1,x=164,x1=166.9):
 i,j=A(x,y);b,c=A(x1,y1)
 print('       '+' '.join('%6.2f'%((a+.5)/8-226) for a in range(j,c,2)))
 for v in range(b,i,-1):
  print('%6.2f '%((v+.5)/8-102)+' '.join('%s%5.2f'%('x' if k[v,u] else ' ',h[v,u]) if h[v,u]>-50 else '     *' for u in range(j,c,2)))
if __name__=='__main__':sect(61.5,69);sect(-84,-79)
