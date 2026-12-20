"""平度一中 · 教学区、东院与艺术楼。坐标取自 IMG_5460；檐口按 5446/5449/5452 校核。"""
from core import *
from math import sin,cos,atan2,hypot,pi
from random import Random

R = Random(906)
F = .59                       # 室内 ±0
H = 3.86                      # 层高（估）
G = ('glass','glass','glass','glass1','glass2','glass2','glass','glass1','glass2','glass','glass','curtain')

class Wall:
    """沿逆时针外轮廓行走：u 沿墙，v 向外。窗在墙面后 16cm，并非贴片。"""
    def __init__(self,a,b):
        self.x,self.y=a
        self.w=hypot(b[0]-a[0],b[1]-a[1])
        self.t=atan2(b[1]-a[1],b[0]-a[0])
        self.c,self.s=cos(self.t),sin(self.t)
    def at(self,u,v,z):
        return self.x+u*self.c+v*self.s,self.y+u*self.s-v*self.c,z
    def b(self,u,v,z,w,d,h,m):
        box(*self.at(u,v,z),w,d,h,m,self.t)
    def pane(self,u,z,w,h,m=None,n=2,v=-.162,border='frame',bars=True):
        # 玻璃与铝框、上悬气窗
        B=self.b
        if m is None:
            m=R.choice(G)
        B(u,v,z,w,.038,h,m)
        if bars and R.random()<.12 and w>1.35 and m!='curtain' and h<3.45 and m!='glass2':
            a=R.uniform(.13,.45)*w
            B(u+R.choice([-1,1])*(w-a)/2,v+.023,z,a,.014,h-.065,'curtain')
        for j in range(n+1):
            B(u+w*(j/n-.5),v+.032,z,.065 if j!=0 and j!=n else .084,.086,h+.04,border)
        for k in [-.5,.5,.235] if bars else [-.5,.5]:
            B(u,v+.033,z+h*k,w+.04,.088,.074,border)
        if h>=1.55:
            B(u,max(-.014,v+.035),z-h/2-.061,w+.09,.355,.085,'sill')
        if bars and R.random()<.22 and m!='curtain':
            B(u,v+.057,z+h*.365,w-.05,.01,h*.211,'glass2')
            B(u,v+.088,z+h*.374,.063,.04,h*.225,border)

    def entry(self,u,w=2.8):
        B=self.b
        self.pane(u,F+1.405,w,2.81,'glass2',4, -.126,'steel')
        for i in (-1,1):
            B(u+i*.12,.005,F+1.14,.036,.04,.79,'steel')
            B(u+i*(w/2+.13),.027,F+1.48,.245,.25,2.96,'cream')
        B(u,-.004,F+1.33,w,.025,.067,'red')
        B(u,.84,F+3.07,w+1.2,2.04,.135,'sill')
        B(u,.87,F+3.16,w+1.29,2.08,.07,'steel')
        for i in range(4):
            a=2.14-i*.33
            B(u,a*.5,.145+i*.126,w+1.55-.08*i,a,.134,'stone')
        for i in (-1,1):
            beam(self.at(u+i*w*.4,.06,F+3.73),self.at(u+i*w*.4,1.74,F+3.2),.026,'steel')

    def ac(self,u,z):
        B=self.b
        B(u,.226,z,.835,.395,.574,'sill')
        B(u-.12,.429,z,.476,.021,.45,'steel')
        beam(self.at(u-.12,.435,z),self.at(u-.12,.458,z),.197,'dark',10)
        for j in range(6):
            B(u-.12,.465,z-.183+.072*j,.465,.015,.017,'sill')
        for i in (-1,1):
            B(u+i*.305,.225,z-.314,.04,.476,.064,'steel')
        B(u+.26,.436,z+.188,.106,.018,.039,'red')

    def facade(self,N,count,style='bay',door=None,grouping=3,margin=.34,pipe=True):
        w=self.w
        B=self.b
        top=F+N*H
        B(w/2,-.147,.35,w,.455,.61,'stone')
        B(w/2,-.121,.688,w,.382,.092,'sill')
        # 暗箱背衬的短边退入转角，避免与邻墙共面、形成黑色竖缝。
        B(w/2,-.285,(top+.67)*.5,max(w-.8,.012),.19,top-.67,'dark')
        # 无窗山墙
        if not count:
            B(w/2,-.12,(top+.715)*.5,w,.24,top-.715,'brick')
        else:
            # 窗间墙与柱垛，窗洞净开口分层构造
            pitch=(w-2*margin)/count
            broad=style in ('bay','pairs','study')
            if style=='strip': ww=pitch-.17
            elif style=='end': ww=1.66
            elif style=='narrow': ww=min(pitch-.37,1.37)
            else: ww=min(pitch-.36,max(1.22,min(2.13,pitch*.645)))
            for i in range(count+1):
                u=margin+i*pitch
                l=0 if i==0 else u-(pitch-ww)*.5
                r=w if i==count else u+(pitch-ww)*.5
                if r-l>.003: B((l+r)*.5,-.117,(top+.69)*.5,r-l,.234,top-.69,'brick')
                if i!=0 and i!=count and i%grouping==0 and broad:
                    B(u,.038,(top+.7)*.5,min(.475,pitch-ww-.04),.133,top-.7,'brick')
                    B(u,.076,top-.29,.44,.137,.215,'cream')
                if i==count: break
                c=u+.5*pitch
                for j in range(N):
                    z0=F+j*H
                    a=z0 if j else .72
                    if i==door and not j:
                        self.entry(c,ww+.07)
                        B(c,-.112,z0+3.33,ww+.025,.225,1.06,'brick')
                        continue
                    bot=z0+(.83 if j else .78)
                    ht=2.14 if j else 2.26
                    if style=='strip': bot=z0+.82; ht=2.29
                    B(c,-.122,(bot+a)*.5,ww+.008,.244,bot-a,'brick')
                    hi=z0+H
                    B(c,-.122,(hi+bot+ht)*.5,ww+.008,.244,hi-bot-ht,'brick')
                    if j and style not in ('strip','plain','study'):
                        B(c,.007,bot-.435,ww-.091,.058,.494,'cream')
                    if j==0 and style not in ('plain','strip'):
                        B(c,.021,bot+ht+.32,ww+.115,.14,.55,'cream')
                    self.pane(c,bot+.5*ht,ww,ht,'glass1' if style=='strip' else None,
                              max(2,round(ww/1.04)),-.161,'frame')
                    if j==N-1 and style in ('bay','pairs'):
                        B(c,.011,top-.417,ww-.013,.042,.531,'sill')
                    if j==0 and style=='pairs':
                        for p in range(1,9):
                            B(c+ww*(p/9-.5),-.025,bot+.5*ht,.014,.026,ht,'steel')
                        B(c,-.022,bot+.45*ht,ww,.035,.028,'steel')
                    if style=='study' and j:
                        B(c,.012,bot-.48,ww-.07,.079,.515,'cream')
                    if style in ('end','plain','bay','narrow') and i%2==0 and R.random()<.064 and pitch-ww>.91:
                        self.ac(c+.5*pitch,bot+.44)
        if pipe and w>4:
            x,y,_=self.at(w-.258,.042,0)
            cyl(x,y,(top+.31)/2,.046,top-.31,'#925943',8)
            for i in range(N):
                cyl(x,y,F+H*i+.53,.068,.057,'steel',8)
            beam((x,y,.325),self.at(w-.258,.24,.164),.048,'steel')

    def cornice(self,z,teeth=True):
        B=self.b
        w=self.w
        B(w*.5,.042,z-.044,w+.45,.39,.17,'sill')
        B(w*.5,.166,z+.132,w+.65,.612,.21,'cream')
        B(w*.5,.205,z+.267,w+1.13,.716,.108,'sill')
        B(w*.5,.522,z+.339,w+1.13,.091,.092,'steel')
        if teeth:
            cnt=round(w/.515)
            for i in range(cnt):
                B(w*(i+.5)/cnt,.221,z-.119,.164,.35,.191,'cream')

def _ridge(a,b):
    beam(a,b,.102,'tileDark',8)

def _slope(vertices,m='tile'):
    # outward normals on all pitched surfaces
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(vertices,vertices[1:]+vertices[:1]))
    face(vertices if area>0 else vertices[::-1],m)

def _base(x0,y0,x1,y1,n):
    top=F+n*H
    block((x0+x1)/2,(y0+y1)/2,.08,x1-x0-.52,y1-y0-.52,top-.09,'brick')
    block((x0+x1)/2,(y0+y1)/2,top-.045,x1-x0+.36,y1-y0+.36,.252,'roof')

def _rect(u0,v0,u1,v1,n,counts,styles=('pairs','end','plain','end'),doors=(),rise=None,
          tile='tile',grouping=2,margin=.48,teeth=True):
    x,X1,y,Y1=X(u0),X(u1),Y(v1),Y(v0)
    z=F+H*n
    _base(x,y,X1,Y1,n)
    pp=[(x,y),(X1,y),(X1,Y1),(x,Y1)]
    for i,(a,b) in enumerate(zip(pp,pp[1:]+pp[:1])):
        wall=Wall(a,b)
        wall.facade(n,counts[i],styles[i],dict(doors).get(i),grouping,margin)
        wall.cornice(z,teeth)
    m=(x+X1)*.5; p=(y+Y1)*.5
    if rise==0:
        block(m,p,z+.215,X1-x+.91,Y1-y+.91,.12,'roof')
    else:
        hip(m,p,z+.335,X1-x+1.11,Y1-y+1.11,rise or (.204*min(X1-x,Y1-y)+.46),tile)

def _joined_roof(x,e,s,n,d,z,west=True,east=True,south=False,mat='tile'):
    """共用屋脊；显式屋谷和四条角脊，避免三个相交体积的屋面。"""
    u=.558
    l,r=x-u,e+u
    p,q=s-u,n+u
    t=d+2*u
    ar,br=l+t*.5,r-t*.5
    h=z+.218*t
    def V(xx,yy,hi=False):
        return xx,(s+n-yy if south else yy),(h if hi else z)
    A=V(l,p);B=V(r,p)
    L=V(ar,p+t*.5,True);R1=V(br,p+t*.5,True)
    _slope([A,B,R1,L],mat)
    _ridge(L,R1); _ridge(A,L); _ridge(B,R1)
    I,J=V(l+t if west else l,p+t),V(r-t if east else r,p+t)
    _slope([I,L,R1,J],mat)
    for b,ix,o,k,rr,ha in [(A,I,l,l+t,L,west),(B,J,r,r-t,R1,east)]:
        if ha:
            E=V(o,q);D=V(k,q);M=V((o+k)*.5,q-t*.5,True)
            _slope([E,b,rr,M],mat); _slope([E,D,M],mat); _slope([D,ix,rr,M],mat)
            _ridge(M,E); _ridge(M,D); _ridge(rr,M)
            beam(ix,rr,.042,'steel')
        else:
            _slope([b,ix,rr],mat); _ridge(ix,rr)

def _school(u,v,idx):
    """三座错阶 U 字教学楼；向北配连窗、向南 6 开间每间 3 窗。"""
    group('南区 · %02d｜广场教学楼 %s'%(idx,'西中东'[idx-1]))
    x,y=P(u,v); e=x+S(131); n=y+S(56.8)
    d=S(30.2); z=F+4*H
    _base(x,y,e,y+d,4)
    for a in [x,e-d]:
        _base(a,y+d-.63,a+d,n,4)
    pts=[(x,y),(e,y),(e,n),(e-d,n),(e-d,y+d),(x+d,y+d),(x+d,n),(x,n)]
    for i,(a,b) in enumerate(zip(pts,pts[1:]+pts[:1])):
        ww=Wall(a,b)
        if i==0:
            ww.facade(4,18,'bay',None,3,.5)
            pitch=(ww.w-1)/6
            for j in range(6):
                ww.b(.5+pitch*(j+.5),.093,F+3.34,pitch-.59,.11,.63,'sill')
        elif i in (1,7):
            # 端面朝南半部实墙，靠北五个窗列，门前单挑雨篷
            cut=d-.95
            p=(a[0],y+cut)
            blank=Wall(a,p) if i==1 else Wall(p,b)
            end=Wall(p,b) if i==1 else Wall(a,p)
            blank.facade(4,0,pipe=False)
            end.facade(4,5,'narrow',0 if i==1 else 4,2,margin=.44)
            for k in range(4):
                blank.b(blank.w*.5,.012,F+H*2.83+.468*k,.91,.033,.25,'#824037')
        elif i in [2,6]:
            ww.facade(4,0)
            ww.b(ww.w*.54,.073,2.14,5.67,.136,1.106,'steel')
            ww.b(ww.w*.54,.15,2.14,5.48,.041,.97,'#2b5551')
        elif i in [3,5]:
            ww.facade(4,5,'strip',None,margin=.16)
        else:
            ww.facade(4,10,'bay',4 if idx==2 else 5,2,margin=.17)
            ww.b(ww.w*.5,.027,z-.204,ww.w-.08,.29,.37,'sill')
        ww.cornice(z)
    _joined_roof(x,e,y,n,d,z+.335)

def _bridges():
    """北端翼楼间上跨的有顶走廊；首层保留通道，非落地实墙。"""
    group('南区 · 04｜错阶架空连廊')
    for u,v in [(562,1468),(705,1436)]:
        x,e=X(u)-.13,X(u+12 if u==562 else u+9)+.13
        y=Y(v)
        m=(x+e)/2;w=e-x;d=3.94
        top=F+4*H
        for j in range(1,4):
            z=F+H*j
            box(m,y,z-.132,w,d+.17,.31,'sill')
            box(m,y,z+1.794,w,d-.407,H-.015,'brick')
            for k in [-1,1]:
                f=Wall((m-k*w/2,y-k*d/2),(m+k*w/2,y-k*d/2))
                f.b(w/2,-.076,z+.386,w,.276,.719,'brick')
                f.b(w/2,-.076,z+3.385,w,.276,.617,'brick')
                f.b(w/2,.029,z+3.541,w,.154,.196,'cream')
                for t in [.104,w-.104]:
                    f.b(t,0,z+1.864,.236,.351,H-.176,'brick')
                f.pane(w/2,z+1.914,w-.426,2.343,'glass1',max(3,round(w/.893)),-.09)
                if j==3:f.cornice(top,False)
        box(m,y,F+H-.318,w*.73,.207,.045,'white')
        box(m,y,top+.142,w,d+.252,.286,'roof')
        hip(m,y,top+.324,w+.74,d+1.087,1.06,'tile')

def _ell(u0,v0,u1,v1,dpx,N,cnt,south=False):
    """东南两组庭院的 L 字楼：形状镜像，立面朝向不变。"""
    x,e=X(u0),X(u1)
    y,n=Y(v1),Y(v0)
    d=S(dpx);z=F+H*N
    a,b=(n-d,n) if south else (y,y+d)
    _base(x,a,e,b,N)
    _base(e-d,y if south else b-.74,e,a+.74 if south else n,N)
    pts=[(x,y),(e,y),(e,n),(e-d,n),(e-d,y+d),(x,y+d)]
    kind=[(cnt,'bay'),(9,'end'),(2,'end'),(4,'bay'),(cnt-4,'pairs'),(1,'end')]
    if south:
        pts=[(xx,y+n-yy) for xx,yy in pts][::-1]
        kind=[kind[4],kind[3],kind[2],kind[1],kind[0],kind[5]]
    for i,(a,b) in enumerate(zip(pts,pts[1:]+pts[:1])):
        ww=Wall(a,b)
        c,k=kind[i]
        ww.facade(N,c,k,door=c//2 if (i==0 and south) or (i==4 and not south) else None,
                  grouping=3 if k=='bay' else 2,margin=1.17 if c<=2 else .33)
        ww.cornice(z)
    _joined_roof(x,e,y,n,d,z+.335,False,True,south)

def _southeast():
    group('东院 · 01｜临湖长楼')
    _ell(906,1527,1077,1595,33.2,4,21)
    _rect(893,1538,926,1561,2,(0,0,3,2),doors=[(3,0)],rise=1.94)
    group('东院 · 02｜合院南北楼')
    _ell(917,1657,1074,1707,30.3,3,18,True)
    _rect(1041,1712,1074,1771,2,(4,7,1,6),doors=[(2,0)],rise=2.54)
    _rect(1041.6,1705,1073.2,1714,2,(0,1,0,1),rise=0)
    _rect(1016,1748,1041.2,1767,2,(3,0,3,0),rise=0)
    _rect(851,1739,962,1780,2,(12,0,12,1),doors=[(0,9)],rise=3.46,grouping=3)
    _rect(956,1745,1019,1784,2,(6,1,7,1),doors=[(1,0)],rise=3.04)
    _rect(926,1700,953,1726,1,(3,1,0,1),doors=[(0,1)],rise=1.89)

def _curved():
    """东院北楼内凹弧段；同心双立面、连续上弦，屋脊随弧线转向。"""
    cx,cy=P(1026,1301)
    ro,ri=S(61),S(26)
    z=F+H*3
    ang=[pi+.5*pi*i/6 for i in range(7)]
    def path(r):
        return [(cx-r,Y(1294))]+[(cx+r*cos(a),cy+r*sin(a)) for a in ang]+[(X(1080),cy-r)]
    outside=path(ro);inside=path(ri)
    for j in range(8):
        l,b=outside[j:j+2]
        c,d=inside[j:j+2]
        for out,wall in [(True,Wall(l,b)),(False,Wall(d,c))]:
            count=1 if j==0 else 6 if j==7 else 2 if out else 1
            wall.facade(3,count,'pairs',None,2,margin=.27 if j in (0,7) else .025,pipe=(j==7))
            wall.cornice(z)
            if j!=7:
                wall.b(wall.w,.035,(z+.574)/2,.425,.209,z-.574,'brick')
                for k in [1,2,3]:
                    wall.b(wall.w,.155,F+k*H-.61,.165,.041,.086,'cream')
        poly([l,b,d,c],z-.15,.39,'roof')
    a=Wall(outside[-1],inside[-1])
    a.facade(3,3,'end');a.cornice(z)
    b=Wall(inside[0],outside[0]);b.facade(3,0);b.cornice(z)
    # 曲面屋盖；正面和背面的两个弧顶边界均沿玻璃窗的实际半径生成。
    p=path(ro+.557);q=path(ri-.557);r=path((ro+ri)/2)
    rz=z+.332
    r[-1]=(r[-1][0]-(ro-ri)/2,r[-1][1])
    for j in range(8):
        a=(*r[j],rz+3.13);b=(*r[j+1],rz+3.13)
        _ridge(a,b)
        for points in [p,q]:
            _slope([(*points[j],rz),(*points[j+1],rz),b,a])
    _slope([(*p[-1],rz),(*q[-1],rz),(*r[-1],rz+3.13)])
    for points in p,q:
        _ridge((*r[-1],rz+3.13),(*points[-1],rz))
    # 北端脊顶收坡，以短坡檐取代垂直屋脊三角板。
    cap_y=r[0][1]+4.429
    cap=[(u[0][0],cap_y,rz) for u in (p,q)]
    tip=(*r[0],rz+3.13)
    _slope([cap[0],cap[1],tip])
    for j,item in enumerate((p,q)):
        _slope([(*item[0],rz),cap[j],tip]);_ridge(cap[j],tip)
    box(r[0][0],r[0][1]+2.215,z+.154,ro-ri+1.114,4.43,.359,'sill')
    block(r[0][0],r[0][1]+2.191,F+2*H,ro-ri-.042,4.426,H,'brick')
    _rect(963.5,1269,1000.5,1295,2,(0,3,4,3),rise=2.27)
    _rect(941,1269,964,1295,2,(3,0,3,0),rise=0)
    _rect(925,1283,941.2,1303,2,(2,0,2,0),rise=0)
    _rect(929.1,1270,941.15,1283.3,2,(0,0,2,0),rise=0)

def _stairs(a,b):
    """5445/5448：北面双跑外楼梯，薄挑板、暗色金属栏杆、休息台。"""
    w=Wall(a,b)
    z=F+H
    for i in [-1,1]:
        c=w.w*.5+i*(w.w*.5-1.12)
        w.b(c,1.03,z-.19,2.26,2.3,.388,'brick')
        w.b(c,1.03,z+.015,2.31,2.32,.078,'sill')
        w.b(c,1.86,z*.5,.28,.28,z,'brick')
        for j in range(23):
            u=c-i*(1.15+j*.29)
            level=z-(j+1)*H/23
            w.b(u,1.21,level-.305,.305,1.96,.54,'brick')
            w.b(u,1.21,level-.04,.325,2.02,.08,'stone')
            w.b(u,2.213,level+.47,.031,.031,.945,'dark')
            if j%6==0:
                w.b(u,2.213,level+.47,.079,.076,.949,'dark')
        for ht in [.32,.98]:
            beam(w.at(c-i*1.01,2.213,z+ht),w.at(c-i*7.67,2.213,z-H+ht),.041,'dark')
            w.b(c,2.213,z+ht,2.11,.071,.068,'dark')
            w.b(c+i*1.016,1.162,z+ht,.071,2.071,.065,'dark')
        for j in range(11):
            w.b(c+i*1.016,.17+j*.19,z+.5,.04,.04,.972,'dark')
            w.b(c+i*(.99-.19*j),2.21,z+.5,.039,.04,.972,'dark')

def _east_court():
    group('东院 · 03｜金顶与报告厅')
    _rect(910,1387,1082,1423,4,(21,3,21,0),doors=[(0,6),(2,17)],rise=3.02)
    _rect(879,1424,930,1475,2,(5,5,5,5),doors=[(0,2)],rise=4.15)
    _rect(899,1401,925,1426,2,(0,2,0,2),rise=0)
    # 深色琉璃四角攒尖
    _rect(897,1376,928,1407,5,(0,1,1,0),rise=4.63,tile='#876a49',margin=1.11)
    for u in [897,928]:
        for v in [1376,1407]:
            x,y=P(u,v)
            beam((x,y,F+H*5+.504),(*P(912.5,1391.5),F+H*5+5.01),.086,'#a98e61')
    for j in range(1,8):
        f=j/8
        dim=(S(31)+1.11)*(1-f)
        h=F+H*5+.34+4.63*f
        for k in [-1,1]:
            box(X(912.5)+k*dim/2,Y(1391.5),h,.072,dim,.077,'#a58a5f')
            box(X(912.5),Y(1391.5)+k*dim/2,h,dim,.072,.077,'#a58a5f')
    # 连接低楼及西侧报告厅
    _rect(878.5,1324,928,1376,2,(3,4,4,5),doors=[(3,3)],rise=4.04)
    _rect(891,1313,922,1325,2,(0,2,0,2),rise=0)
    _rect(878,1267,929,1316,2,(3,6,0,5),doors=[(3,1)],rise=4.12)
    _stairs(P(928.5,1267),P(878.5,1267))
    for u in [884,922]:
        facade=Wall(P(929,1267),P(878,1267))
        facade.pane(S(929-u),F+H+1.39,2.71,2.75,'glass2',3,.057,'steel')
    group('东院 · 04｜弧形阅览楼')
    _curved()

def _dome():
    """艺术楼东北角可见的银白色分缝半球。"""
    x,y=P(1229,1196)
    z=F+4*H
    radius=5.49
    cyl(x,y,z+.61,radius*.997,1.28,'steel',48)
    cyl(x,y,z+1.285,radius*1.02,.204,'sill',48)
    def v(i,j):
        az=i*pi/24;lat=j*pi/32
        r=radius*cos(lat)
        return x+r*cos(az),y+r*sin(az),z+1.31+radius*sin(lat)
    for i in range(48):
        for j in range(16):
            p=[v(i,j),v(i+1,j),v(i+1,j+1)]
            if j!=15:p.append(v(i,j+1))
            face(p,'frame' if i%12<10 else 'sill')
            if not i%4: beam(v(i,j),v(i,j+1),.031,'steel',6)
    for k in [-1,1]:
        for j in range(31):
            t0=j*pi/31;t1=(j+1)*pi/31
            def dome_edge(t):
                return x+.611*k,y+radius*cos(t),z+1.33+radius*sin(t)
            beam(dome_edge(t0),dome_edge(t1),.068,'frame')

def _music_tower():
    x,y=P(1151,1344);r=S(8.4);h=13.67
    block(x,y,.074,2*r,2*r,h,'brick')
    block(x,y,.074,2*r+.135,2*r+.136,.532,'stone')
    for t in [0,.5*pi,pi,1.5*pi]:
        vx,vy=cos(t),sin(t)
        a=(x+vy*r-vx*r,y-vx*r-vy*r);b=(x+vy*r+vx*r,y-vx*r+vy*r)
        f=Wall(a,b)
        f.b(r,0,h+.105,2*r,.26,.42,'brick')
        f.b(r,0,h+4.471,2*r,.489,.422,'brick')
        f.b(r,0,h+4.721,2*r+.06,.526,.088,'sill')
        f.b(.251,-.209,h+2.201,.536,.56,4.69,'brick')
        for j in range(13):f.b(r,-.099,h+.42+j*.306,2*r-.8,.087,.066,'frame')
        # 立体切板音符，斜椭圆符头，两面金属与卷边。见 5439。
        def cutout(verts):
            def points(dist):
                return [f.at(r+xx,dist,h+zz) for xx,zz in verts]
            p,q=points(.055),points(.155)
            face(q,'steel');face(p[::-1],'steel')
            for i in range(len(p)):
                face([p[i-1],p[i],q[i],q[i-1]],'steel')
        cutout([(-.04+.597*cos(k*pi/10),1.693+.456*sin(k*pi/10)+.137*cos(k*pi/10))
                for k in range(20)])
        f.b(r+.481,.108,h+2.883,.13,.102,2.227,'steel')
        cutout([(.435,3.68),(1.037,3.373),(1.268,3.22),(1.297,3.391),(.456,4.039)])
        for xx,zz in [(0,1.67),(.48,3.665)]:
            beam(f.at(r+xx,-.156,h+zz),f.at(r+xx,.087,h+zz),.059,'steel',7)
        if t==1.5*pi:
            f.pane(r,5.717,2*r-1.77,10.12,'glass',4,.065,'dark')
            for j in range(1,10):
                f.b(r,.101,.655+j*1.013,2*r-1.77,.11,.094,'dark')
        if t==0:
            # 5439：临广场一面是整片实砖，只有西侧有纵贯通窗。
            for k in range(2):
                f.b(r,.019,3.968+.063*k,2*r,.043,.026,'#813b2c')
            for k in range(38):
                f.b((k+.5)*2*r/38,.018,4.207,.021,.044,.331,'#a85b4a')

def _arts():
    group('水岸 · 01｜天文圆顶与后院')
    _rect(1157,1177,1226,1218,4,(8,3,8,3),doors=[(0,3)],rise=3.42)
    _rect(1140,1182,1158,1216,3,(2,0,2,4),rise=1.73)
    _rect(1141,1239,1172,1266,2,(3,3,3,3),rise=2.04)
    _rect(1216,1207,1248,1290,4,(2,10,1,10),rise=2.62)
    _rect(1215,1184,1246,1213,4,(0,1,1,0),rise=0)
    _dome()
    group('水岸 · 02｜艺术楼与音符塔')
    _rect(1150,1286,1239,1316,3,(11,2,11,2),rise=2.58)
    _rect(1140,1287,1160,1342,2,(0,3,1,6),rise=2.33)
    _rect(1227,1299,1250,1362,2,(1,7,1,6),rise=2.02)
    _music_tower()
    # 天光中厅与蓝色玻璃屋面
    x,e=X(1159),X(1231)
    y,n=Y(1347),Y(1314)
    m=(x+e)/2
    block(m,(y+n)/2,.082,e-x,n-y,9.323,'brick')
    glass='#549fb6'
    for j in range(14):
        dx=(e-x)/14
        p=x+j*dx
        _slope([(p,y,9.45),(p+dx,y,9.45),(p+dx,n,10.54),(p,n,10.54)],glass)
        if j==7:
            beam((p,y,9.471),(p,n,10.561),.135,'#214663',8)
        else:
            beam((p,y,9.471),(p,n,10.561),.049,'frame')
    for j in range(6):
        beam((x,y+(n-y)*j/5,9.495+1.09*j/5),(e,y+(n-y)*j/5,9.495+1.09*j/5),.046,'steel')
    face([(x,y,9.405),(x,n,9.405),(x,n,10.54),(x,y,9.45)],'brick')
    f=Wall((x,y),(e,y))
    for u in [3.66,13.93]:
        f.pane(u,1.954,5.216,2.554,'glass',3,.056,'frame')
    f.pane(8.781,1.963,4.942,2.67,'glass2',6,.062,'steel')
    f.b(8.781,.189,1.81,4.89,.043,.118,'red')
    f.pane(9,5.514,17.632,2.53,'glass',14,.073,'dark',False)
    f.b(8.78,.094,3.744,6.82,.501,.952,'brick')
    for i in [-1,1]:
        f.b(8.78+i*2.825,.076,1.952,.51,.433,2.604,'cream')
    label('艺 术 楼',x+8.78,y-.364,3.867,.449,'gold')
    label('Art Building',x+8.78,y-.365,3.496,.161,'gold')
    for i in range(4):
        d=2.734-.464*i
        f.b(9.23,d*.5,.151+.14*i,18.56-.218*i,d,.145,'stone')
    # 带弧边的金属挑檐与方格底板
    r=S(55)
    def front(t):
        return x+r*t,y-3.31-2.43*(1-(2*t-1)**2)
    for i in range(24):
        a,b=front(i/24),front((i+1)/24)
        poly([a,b,(b[0],y+.154),(a[0],y+.154)],7.697,.336,'steel')
        # 均匀横向法线的金属圆鼻与细拼缝；不在每段末端添加亮色端盖。
        def lip(t,k):
            xx,yy=front(t)
            theta=pi*(k/10-.5)
            return xx,yy-.191*cos(theta),7.864+.19*sin(theta)
        for k in range(10):
            face([lip(i/24,k),lip((i+1)/24,k),lip((i+1)/24,k+1),lip(i/24,k+1)],'steel')
        if i%2==1: f.b(a[0]-x,y-a[1]+.195,7.864,.016,.018,.237,'dark')
        if i%2==1: beam((*a,7.685),(a[0],y,7.685),.02,'dark')
        if i%4==2:
            for j in [1.47,3.13]:f.b(a[0]-x,j,7.669,.553,.55,.051,'sill')
    f.b(r*.5,1.4,7.687,r, .036,.04,'dark')
    f.b(r*.5,2.8,7.687,r, .036,.04,'dark')
    cyl(x+11.46,y-3.772,3.898,.305,7.692,'frame',20)
    for j in range(6):cyl(x+11.46,y-3.772,1.118+j*1.13,.317,.03,'steel',20)
    # 弧形砖筒体，南面上部一条深色高侧窗带
    cx,cy=P(1215,1342);rr=S(14.4)
    cyl(cx,cy,.375,rr+.086,.63,'stone',48)
    cyl(cx,cy,5.22,rr,9.37,'brick',48)
    cyl(cx,cy,9.94,rr+.073,.13,'steel',48)
    for i in range(12):
        a=pi+i*pi/12;b=a+pi/12
        v=lambda t:(cx+rr*cos(t),cy+rr*sin(t))
        wall=Wall(v(a),v(b))
        wall.pane(wall.w*.5,6.123,wall.w-.011,.65,'glass',1,.085,'steel',False)
        if i in (1,2,3,5,6,7,9,10,11):
            wall.pane(wall.w*.5,2.317,wall.w-.115,2.744,R.choice(('curtain','glass1','glass')),2,.076,'steel')
        if i in [3,7,11]:
            wall.pane(wall.w*.5,4.973,wall.w-.05,1.61,'glass1',1,.079,'steel')

def build():
    R.seed(906)
    for i,(u,v) in enumerate([(431,1512),(574,1481),(714,1449)],1):
        _school(u,v,i)
    _bridges()
    _southeast()
    _east_court()
    _arts()
