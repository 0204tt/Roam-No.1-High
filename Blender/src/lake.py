"""东湖、双木桥、艺术楼前庭与三孔桥。图像依据 5439、5440、5446、5449、5453、5460。

水面相对标高由桥拱及临水石阶反算；岸线、舟与杉木采用外观估计。
"""
from core import *
from landmarks import line
from flora import tree
from random import Random

rng=Random(5440)
W=-2.38
g=.074
wood=('#5a4231','#624333','#5b4236','#55372d','#70503a')
limestone=['湖石 · 斑驳灰','湖石 · 浅米','湖石 · 浅米','湖石 · 风化','湖石 · 冷灰']
geo_rng=Random(1387)


def rock(x,y,z,sx,sy,sz,mat,n=9):
    """共享环顶点的风化块石；长轴、节理相位、棱缘圆角、横向偏切各异。"""
    u=geo_rng.uniform
    n+=4
    k=7
    phase=u(0,tau)
    p=u(.583,.934)
    q=u(.656,.962)
    lean=u(-.382,.382)
    tilt=u(-.245,.245)
    dx,dy,dz=u(0,tau),u(0,tau),u(0,tau)
    def raised(a,b):
        return copysign(abs(a)**b,a)
    def coord(i,j):
        a=tau*i/n
        b=pi*j/k-pi/2
        radius=(max(0,cos(b))**p)*(1+.106*sin(3*a+dx+b*.54)+.073*sin(5*a+dy-b*.589))
        radx=raised(cos(a),q)*radius
        rady=raised(sin(a),q)*radius
        h=raised(sin(b),p)+radius*(.078*cos(2*a+dz)+tilt*rady)+u(-.042,.042)
        return (x+sx*(radx*cos(phase)-rady*sin(phase)+lean*h),y+sy*(rady*cos(phase)+radx*sin(phase)),z+sz*h)
    verts=[coord(0,0)]+[coord(i,j) for j in range(1,k) for i in range(n)]+[coord(0,k)]
    faces=[]
    for j in range(n):
        a=j+1
        b=1+(j+1)%n
        faces.append((0,b,a))
        for i in range(k-2):
            faces.append((a,b,b+n,a+n))
            a+=n;b+=n
        faces.append((a,b,len(verts)-1))
    put(verts,faces,mat)


def _finish_stones():
    ob=flush()
    if ob is None:return
    mesh=ob.data
    smooth=np.array([m.name.startswith('湖石') for m in mesh.materials],dtype=np.bool_)
    idx=np.empty(len(mesh.polygons),np.int32)
    mesh.polygons.foreach_get('material_index',idx)
    mesh.polygons.foreach_set('use_smooth',smooth[idx])
    mesh.update()


def _mineral_shaders():
    """按世界标高与水线计算浸润深色、藻斑及矿物细粒，硬边岩面不套用均匀底色。"""
    for key,c0,c1 in (
        ('湖石 · 斑驳灰','#635953','#b9b4a6'),
        ('湖石 · 浅米','#898378','#ded8c6'),
        ('湖石 · 风化','#706252','#c8b199'),
        ('湖石 · 冷灰','#615e5d','#b2b1ad'),
        ('拱桥 · 石灰岩','#b0a691','#e0dacd'),
        ('水杉栈桥木构','#2c1f1c','#704639')):
        if key in cache: continue
        palette[key]=c1
        m=material(key)
        nt=m.node_tree
        bs=nt.nodes.get('Principled BSDF')
        geo=node(nt,'ShaderNodeNewGeometry',-1610,265)
        co=geo.outputs['Position']
        sp=node(nt,'ShaderNodeSeparateXYZ',-1430,-210)
        connect(nt,co,sp.inputs[0])
        blot=noise(nt,co,2.52,-1240,525,5.11)
        detail=noise(nt,co,26.7,-1240,141,3.6)
        patch=mathnode(nt,'MULTIPLY',mathnode(nt,'SUBTRACT',blot,.24,-1010,625),1.844,-826,624,True)
        albedo=mix(nt,patch,c0,c1,-575,534)
        albedo=mix(nt,.37,albedo,detail,-409,475,'MULTIPLY')
        # 水线不做规则水平带
        stain=mathnode(nt,'ADD',sp.outputs[2],mathnode(nt,'MULTIPLY',blot,.781,-1208,-252),-1020,-216)
        stain=mathnode(nt,'SUBTRACT',W+.822,stain,-827,-183)
        stain=mathnode(nt,'MULTIPLY',stain,3.28,-606,-112,True)
        wet=mix(nt,stain,albedo,'#676040',-181,392,'MULTIPLY')
        connect(nt,wet,bs.inputs['Base Color'])
        connect(nt,mathnode(nt,'SUBTRACT',.796,mathnode(nt,'MULTIPLY',stain,.417,-488,-65),-185,117),bs.inputs['Roughness'])
        bump(nt,detail,.028 if key.startswith('湖') else .01,.59,bs)

def _pix(points):
    return [P(*p) for p in points]

def _land(p,mat='grass',height=g):
    seq=_pix(p)
    poly(seq,-3.53,3.387,'#68594a')
    poly(seq,-.146,height+.146,mat)

def _coast(path,sign=1,count=1.):
    """从不规则折线生成岸坡、碎石和大块风化石。sign=1为东岸。"""
    points=_pix(path)
    for a,b in zip(points,points[1:]):
        n=max(1,round(hypot(b[0]-a[0],b[1]-a[1])*count/1.05))
        q=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
        top=lambda v:(v[0]+.018*sign,v[1],g-.025)
        reduction=.298 if sign<0 and Y(1436)<a[1]<Y(1388) else 1.
        base=lambda v:(v[0]-1.33*sign*reduction,v[1],W-.329)
        face([top(a),base(a),base(b),top(b)],'soil')
        for k in range(n):
            x,y=q((k+rng.uniform(.05,.97))/n)
            # 三孔拱桥西侧靠近边孔处收坡，不挡视线与水流。
            small=(sign<0 and Y(1432)<y<Y(1392))
            if small:
                x-=.389
            r=rng.uniform(.291,.879)*(.556 if small else 1.)
            rock(x-.111*sign,y,-.441+rng.uniform(-.28,.161),r,r*rng.uniform(.63,1.428),r*.992,rng.choice(limestone),8)
            sz=rng.uniform(.316,.908)*(.487 if small else 1.)
            rock(x-.793*sign,y+rng.uniform(-.41,.459),-1.642+rng.uniform(-.346,.224),
                 sz,sz*1.21,sz*1.23,rng.choice(limestone),9)
            if rng.random()<.65:
                rock(x-1.461*sign,y-.14,W+.036,sz*1.037,sz*.934,sz*.701,rng.choice(limestone),8)
            if rng.random()<.27:
                _reeds(x-sign*1.52,y,rng.uniform(-1.87,-1.268))
            if sign>0 and rng.random()<.417:
                _reeds(x-sign*.227,y,-.25)
            if sign>0 and rng.random()<.592:
                r=rng.uniform(.221,.451)
                rock(x-1.658,y+rng.uniform(-.242,.49),W+.095,r,r*1.281,r*.804,rng.choice(limestone),6)

def _reeds(x,y,z):
    for i in range(11):
        a=rng.random()*tau
        l=rng.uniform(.3,1.251)
        u,v=rng.uniform(.13,.37)*cos(a),rng.uniform(.13,.37)*sin(a)
        b=(x+u,y+v,z-.243)
        c=(x+u*1.843,y+v*1.843,z+l*.65)
        d=(x+u*3.127,y+v*3.127,z+l*.822)
        r=(.044*sin(a),-.044*cos(a))
        p=(c[0]+r[0],c[1]+r[1],c[2])
        face([b,c,p],rng.choice(('#766036','#9e7831','#6b662b')))
        face([p,c,d],rng.choice(('#c99334','#ab7831','#a39b49')))

def _banks():
    group('水面 · 北塘与东湖')
    face([(*P(u,v),W) for u,v in ((1127,1874),(1272,1874),(1272,1010),(1127,1010))],'water')
    group('北塘 · 曲岸和过水廊')
    # 北塘与通往主湖的窄水道
    nw=[(1140,1010),(1130,1030),(1136,1052),(1134,1094),(1128,1137),(1128,1172),
        (1129,1240),(1128,1295),(1129,1368),(1128,1402)]
    ne=[(1198,1010),(1226,1015),(1243,1037),(1254,1066),(1258,1103),(1245,1125),
        (1224,1139),(1195,1134),(1162,1139),(1146,1146),(1140,1170),(1139,1207),
        (1142,1228),(1137,1266),(1138,1324),(1138,1347),(1142,1371),(1153,1404)]
    _land([(1127,1010)]+nw+[(1127,1402)],'dry')
    _land(ne+[(1272,1404),(1272,1010)],'dry')
    _coast(nw,-1,.81)
    _coast(ne,1,.918)
    for i in range(11):
        x,y=P(1144+5*i,1011)
        rock(x,y,W+.956,.863,1.018,1.412,rng.choice(limestone))
    _finish_stones()
    # 艺术楼前各色石板及后院细砖
    group('艺术楼 · 临湖铺装')
    poly(_pix([(1143,1159),(1252,1159),(1254,1361),(1234,1380),(1151,1380),
              (1148,1358),(1140,1350),(1140,1275),(1145,1255)]),.055,.034,'pavers')
    plaza=[(1149,1342),(1238,1330),(1248,1365),(1235,1386),(1228,1414),
           (1152,1414),(1152,1401),(1149,1389)]
    _land(plaza,'pave',.094)
    for k in range(7):
        v=1353+8.9*k
        line(P(1151,v),P(1231,v),.084,.093,.011,'stone')
    for k in range(5):
        u=1161+14.03*k
        line(P(u,1347),P(u,1411),.099,.094,.012,'stone')
    # 水景岸线，东岸以块石和水杉为主。
    group('东湖 · 太湖石与水生植物')
    se=[(1198,1414),(1198,1460),(1208,1466),(1212,1476),(1210,1497),
        (1219,1514),(1237,1536),(1246,1540),(1254,1547),(1258,1577),
        (1259,1601),(1261,1620),(1259,1651),(1266,1692),(1264,1732),
        (1258,1765),(1257,1802),(1259,1820),(1253,1844),(1248,1856),(1245,1874)]
    _land([(1198,1404)]+se+[(1272,1874),(1272,1404)],'dry')
    _coast(se[1:],1,1.223)
    for i in range(13):
        x,y=P(1200+rng.uniform(-.74,1.6),1415+i*3.5)
        rock(x,y,-.53-i*.127,1.51,1.283,1.313,rng.choice(limestone),7)
        if i%2:
            _reeds(x+.55,y,-.58)
    # 西岸过桥至木栈道
    sw=[(1127.27,1414),(1127.376,1421),(1128,1438),(1130,1448),(1129,1456),
        (1131,1469),(1129,1472)]
    _land([(1127,1414)]+sw+[(1127,1473)],'soil')
    _coast(sw,-1,1.262)
    # 矮岸背衬岩面，避免桥边出现裸露的一整块土层。
    for i in range(21):
        x,y=P(1127.416+.055*i,1414.62+i*1.384)
        shift=1 if i>10 else .664
        for h in range(3):
            sz=geo_rng.uniform(.543,.87)
            rock(x+shift*.19*h,y-geo_rng.uniform(-.186,.203),
                 -.303-h*.897,shift*sz*.711,sz*1.092,sz,geo_rng.choice(limestone),7)
        if i%3==0:_reeds(x+shift*.675,y,-.508)
    _land([(1127,1842),(1134,1848),(1152,1853),(1159,1861),(1211,1866),
           (1247,1864),(1261,1841),(1262,1874),(1127,1874)],'grass')
    for i in range(44):
        x,y=P(1135+2.548*i,1858+7.185*sin(i/13))
        rock(x,y,-1.261,1.083,.961,1.517,rng.choice(limestone),6)
    _finish_stones()


def _bridge():
    """桥腹开孔，独立楔石、压顶、桥栏与抱鼓形望柱。"""
    group('湖畔 · 三孔石拱桥')
    x,y=P(1140,1408.6)
    half=S(13.35)
    width=S(10.8)
    def deck(t):
        return .091+.736*(1-(t/half)**2)
    def side_face(t0,t1,lo,hi,m):
        y0=y-width/2
        y1=y+width/2
        def rect(t,bot):
            return [(x+t,a,b) for a,b in ((y0,bot),(y0,deck(t)-.128),(y1,deck(t)-.128),(y1,bot))]
        a,b=rect(t0,lo),rect(t1,hi)
        for i in range(4):
            j=(i+1)%4
            face([a[i],b[i],b[j],a[j]],m)
        return a,b
    last=-half
    for mid,r,low,rise in ((-3.49,.866,-1.844,1.024),(0,1.916,-1.829,1.973),(3.49,.866,-1.844,1.024)):
        a,b=side_face(last,mid-r,W-.41,W-.41,'拱桥 · 石灰岩')
        face(a,'stone')
        face(b[::-1],'stone')
        n=21 if mid==0 else 13
        def arc(t):
            return mid-r*cos(t),low+rise*sin(t)
        for i in range(n):
            t0=i*pi/n
            t1=(i+1)*pi/n
            xa,za=arc(t0)
            xb,zb=arc(t1)
            side_face(xa,xb,za,zb,'拱桥 · 石灰岩')
            for s in (-1,1):
                def edge(t,dr):
                    return x+mid-(r+dr)*cos(t),y+s*(width/2+.071),low+(rise+dr)*sin(t)
                skew=.389 if i==n//2 else .272
                p=[edge(t0+.007,-.008),edge(t1-.007,-.008),edge(t1-.007,skew),edge(t0+.007,skew)]
                if s<0:p.reverse()
                face(p,'cream' if not i%4 else 'sill')
                for j in range(4):
                    u,v=p[j-1],p[j]
                    face([u,v,(v[0],v[1]-.077*s,v[2]),(u[0],u[1]-.077*s,u[2])],'stone')
        for q in (-1,1):
            xx=x+mid+q*r
            for s in (-1,1):
                box(xx+.132*q,y+s*(width/2+.003),(low+W-.04)/2,.278,.174,low-W+.081,'cream')
        last=mid+r
    a,b=side_face(last,half,W-.41,W-.41,'拱桥 · 石灰岩')
    face(a,'stone')
    face(b[::-1],'stone')
    for lo,hi in ((-half,-4.356),(-2.624,-1.916),(1.916,2.624),(4.356,half)):
        for s in (-1,1):
            xx=x+(lo+hi)*.5
            box(xx,y+s*width*.5,W+.136,hi-lo+.11,.37,.321,'stone')
    # 连续错缝石砌挡墙，穿过桥台与步道地板的接缝。
    first=x+4.571
    span=X(1198)-first
    for j in range(8):
        n=13+(j%2)
        for k in range(n):
            height=.093-(j+.5)*.345
            box(first+(k+.5)*span/n,y-width*.5-.028,height,
                span/n-.011,.107,.336,'拱桥 · 石灰岩' if rng.random()<.82 else 'sill')
    # 桥面沿曲线逐段铺板
    for i in range(36):
        a,b=half*(i/18-1),half*((i+1)/18-1)
        p=[(x+t,y+s*width/2.0,deck(t)) for t,s in ((a,-1),(b,-1),(b,1),(a,1))]
        face(p,'pave')
        for s in (-1,1):
            aa=(x+a,y+s*width*.506,deck(a))
            bb=(x+b,y+s*width*.506,deck(b))
            face([aa,bb,(bb[0],bb[1],bb[2]-.153),(aa[0],aa[1],aa[2]-.153)],'cream')
            beam(aa,bb,.075,'sill',6)
        beam(p[0],p[3],.009,'stone',5)
    for s in (-1,1):
        yy=y+s*(width*.5-.103)
        for k in range(8):
            a=half*(2*k/7-1)
            z=deck(a)
            box(x+a,yy,z+.483,.227,.245,.978,'sill')
            box(x+a,yy,z+.117,.315,.323,.236,'cream')
            box(x+a,yy,z+.94,.318,.318,.096,'sill')
            cyl(x+a,yy,z+1.04,.107,.16,'sill',8,.143)
            sphere(x+a,yy,z+1.146,.123,.123,.129,'cream')
            if k==7:continue
            b=a+2*half/7
            for up in (.309,.779):
                beam((x+a,yy,deck(a)+up),(x+b,yy,deck(b)+up),.085,'cream',8)
            for j in (1,2,3):
                q=a+(b-a)*j/4
                box(x+q,yy,deck(q)+.538,.075,.099,.474,'sill')
    # 切向延伸至台顶的白色短栏
    for j in range(10):
        xx=x+half+1.386*j
        yy=y-width*.5+.102
        block(xx,yy,.094,.19,.194,.738,'sill')
        box(xx,yy,.822,.227,.267,.095,'cream')
        sphere(xx,yy,.97,.103,.103,.125,'sill',8)
        if j:
            for z in (.376,.724):
                box(xx-.693,yy,z,1.392,.137,.124,'cream')


def _steps():
    group('亲水石阶 · 扇形剧场')
    x,y=P(1198,1414)
    outer=S(44.286)
    n=13
    inner=2.425
    dr=(outer-inner)/n
    mat=['pave','pave','sill','pave','pave','pave']
    def pt(t,r,z):
        return (x-r*cos(t*pi/2),y-r*sin(t*pi/2),z)
    N=48
    for i in range(n+1):
        ra=0 if not i else inner+(i-1)*dr
        rb=inner+i*dr
        z=.094-.1763*i
        for k in range(N):
            u,v=k/N,(k+1)/N
            a,b=pt(u,ra,z),pt(v,ra,z)
            c,d=pt(v,rb,z),pt(u,rb,z)
            floor=[a,d,c,b] if i else [a,d,c]
            face(floor,rng.choice(mat))
            face([d,(d[0],d[1],z-.25), (c[0],c[1],z-.25),c],'stone')
            beam(c,d,.028,'sill',5)
            if i and (k+i//3)%4==0:
                beam(a,d,.012,'stone',5)
        for t in (0,1):
            a,b=pt(t,ra,z),pt(t,rb,z)
            face([a,b,(b[0],b[1],W-.27),(a[0],a[1],W-.27)],'stone')
        if i:
            for j in range(3):
                r=rb-j*.372
                p,q,_=pt(min(.98,.499/r),r,z)
                sphere(p,q,z+.194,rng.uniform(.26,.34),.35,rng.uniform(.248,.38),'hedge',12)
                for k in range(3):
                    sphere(p+rng.uniform(-.229,.214),q+rng.uniform(-.229,.236),
                           z+.382,.147,.126,.154,'privet' if k==1 else 'hedge',7)


def _deck(a,b,width,z,rail=(1,),planks=.203):
    length=hypot(b[0]-a[0],b[1]-a[1])
    t=atan2(b[1]-a[1],b[0]-a[0])
    def pos(s,u,h):
        return (a[0]+s*cos(t)-u*sin(t),a[1]+s*sin(t)+u*cos(t),z+h)
    line(a,b,width-.118,z-.18,.11,'#33261e')
    n=round(length/planks)
    for i in range(n):
        box(*pos((i+.5)*length/n,0,-.039),length/n-.008,width,.083,rng.choice(wood),t)
    n=max(1,round(length/1.638))
    for i in range(n+1):
        for s in (-1,1):
            y=s*(width/2-.093)
            u=i*length/n
            if not i%2:
                box(*pos(u,y*.857,(W-z-.39)/2),.22,.22,z-W+.334,'#452e21',t)
            if s not in rail: continue
            box(*pos(u,y,.48),.125,.125,1.159,rng.choice(wood),t)
            box(*pos(u,y,1.052),.151,.151,.065,'#735239',t)
            if i:
                v=u-length/n
                for h in (.128,.898):
                    box(*pos((u+v)/2,y,h),u-v,.076,.098,'水杉栈桥木构',t)
                for k in (0,1):
                    beam(pos(u,y+.027*k,.134+.721*k),pos(v,y+.027*k,.855-.721*k),.043,'#5c402f',5)


def _boardwalk():
    group('水岸栈道 · 木格栏杆与观景挑台')
    _deck(P(1126.4,1144),P(1156,1144),2.243,.127,(-1,1))
    _deck(P(1126.7,1274),P(1141,1274),2.672,.132,(-1,1))
    # 西岸长栈道，靠水侧为交叉木栏杆；转角平台按 5446 分段。
    z=-1.143
    u=1130.21
    v0=1461
    for v in (1483,1558,1652,1747,1832):
        _deck(P(u,v0),P(u,v-6),2.463,z)
        _deck(P(u+2.112,v-6),P(u+2.112,v+6),4.088,z)
        for end in (v-6,v+6):
            line(P(u+3.07,end),P(u+7.435,end),.088,z+.87,.093,'#513a2d')
            line(P(u+3.07,end),P(u+7.435,end),.088,z+.12,.093,'#513a2d')
            for k in (-1,1):
                beam((*P(u+3.07,end),z+.492+.366*k),(*P(u+7.435,end),z+.492-.366*k),.045,'#55362c')
        v0=v+6
    _deck(P(u,v0),P(u,1854),2.463,z)
    line(P(1127.1,1467),P(1127.1,1846),.34,-2.52,2.61,'stone')
    for v in (1459,1847):
        for k in range(8):
            y=Y(v)+(1 if v==1459 else -1)*(.371*k-1.313)
            box(X(1130.21),y,z+.077+k*.15,2.597,.383,.162,'stone')


def _boat():
    """参考 5440 照片右下角，贴着东岸停泊的深色小船。"""
    group('秋水 · 乌篷舟')
    x,y=P(1247.4,1799)
    ang=.268
    def point(u,v,z):
        return x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),W+z
    def piece(u,v,z,w,d,h,m):
        box(*point(u,v,z),w,d,h,m,ang)
    def hull(t,out=1):
        return point(out*(.985-.748*t**4),t*3.861,.399+.227*t**4)
    N=32
    for i in range(N):
        a=i*2/N-1
        b=(i+1)*2/N-1
        wa=.985-.748*a**4
        wb=.985-.748*b**4
        for s in (-1,1):
            q,r=hull(a,s),hull(b,s)
            lowa=point(s*.789*wa,a*3.579,-.182)
            lowb=point(s*.789*wb,b*3.579,-.182)
            face([lowa,lowb,r,q],'#2f251e')
            beam(q,r,.059,'#422b20',7)
            beam(point(s*.979*wa,a*3.817,.226+.217*a**4),
                 point(s*.979*wb,b*3.817,.226+.217*b**4),.025,'#766348',5)
        z=.317+.197*a**4
        piece(0,3.82*(a+b)*.5,z,wa+wb-.043,7.641/N-.009,.059,rng.choice(wood))
    for s in (-1,1):
        face([hull(s,-1),hull(s,1),point(.188,s*3.579,-.182),point(-.188,s*3.579,-.182)],'#322922')
        piece(0,3.786*s,.534,.564,.138,.237,'#633c29')
        piece(.727*s,.783, .524,.129,4.133,.297,'#3a3329')
        # 竹编篷布边帘与细横纹
        piece(.76*s,.946,1.01,.052,2.366,.908,'#564435')
        piece(.76*s,-.977,1.018,.054,1.413,.911,'#585357')
        for i in range(14):
            piece(.795*s,.946,.614+.061*i,.022,2.371,.014,'#786754')
    # 拱形前篷与后搭棚，深仓内矮凳
    def roof(j,v):
        a=pi*j/21
        return point(.797*cos(a),v,1.435+.388*sin(a))
    for j in range(21):
        for u,v,m in ((-1.75,.013,'#625d5a'),(.013,2.188,'#4c4239')):
            face([roof(j,u),roof(j,v),roof(j+1,v),roof(j+1,u)],m)
        for v in (-1.751,-.866,.013,.991,2.189):
            beam(roof(j,v),roof(j+1,v),.022,'#292222',6)
    for j in (-1.75,-.04,2.184):
        for s in (-1,1):
            piece(.779*s,j,.851,.055,.069,1.179,'#2e261f')
        piece(0,j+.219,.521,1.396,.338,.139,'#342b24')
    piece(0,1.134,1.897,1.673,2.358,.073,'#413832')
    for s in (-1,1):
        for u in (-2.086,1.063,2.507):
            for k in range(14):
                def rubber(t):
                    return point(s*1.013,u+.189*cos(t),.37+.189*sin(t))
                beam(rubber(k*pi/7),rubber((k+1)*pi/7),.055,'black',6)
    vessel=flush()
    # 微弱浮沉；单一整体运动，避免各段船壳分离。
    if vessel:
        oz=vessel.location.z
        for i in range(17):
            a=tau*i/16
            vessel.location.z=oz+.026*sin(a)+.009*sin(2*a)
            vessel.rotation_euler.x=.0041*sin(2*a+.52)
            vessel.rotation_euler.y=.0135*sin(a+.327)
            vessel.keyframe_insert(data_path='location',frame=1+i*7)
            vessel.keyframe_insert(data_path='rotation_euler',frame=1+i*7)
        for fc in vessel.animation_data.action.fcurves:
            fc.modifiers.new('CYCLES')
    group('临岸 · 系舟绳')
    for s in (-1,1):
        a=point(.171,s*3.821,.582)
        b=point(2.794,s*3.648,1.375)
        c=((a[0]+b[0])*.5,(a[1]+b[1])*.5,(a[2]+b[2])*.5-.231)
        beam(a,c,.017,'#75592d',5)
        beam(c,b,.017,'#75592d',5)


def _litter():
    """落叶沿流线形成不均匀的浅浮带。"""
    group('湖面 · 水杉漂叶')
    colors=('#915427','#8f5927','#622e1b','#61351d','#a96829','#47321b','#b37543')
    for i in range(239):
        u=rng.uniform(1135,1255)
        v=rng.uniform(1480,1861) if i<128 else rng.uniform(1763,1861)
        if v<1543 and u>1211: continue
        cx,cy=P(u,v)
        a=rng.uniform(-.466,.31)
        length=rng.uniform(.33,2.712)
        for j in range(rng.randint(7,25)):
            r=(rng.random()-.5)*length
            x=cx+r*cos(a)+rng.gauss(0,.128)
            y=cy+r*sin(a)+rng.gauss(0,.109)
            h=W+rng.uniform(.001,.009)
            t=rng.uniform(0,tau)
            w=rng.uniform(.019,.088)
            l=rng.uniform(.514,1.086)
            def pt(a):
                return (x+cos(t)*cos(a)*w-sin(t)*sin(a)*w*l,
                        y+sin(t)*cos(a)*w+cos(t)*sin(a)*w*l,h+.004*sin(2*a))
            face([pt(a*pi/3) for a in range(6)],rng.choice(colors))
    floating=flush()
    if floating:
        v=floating.location.copy()
        for j in range(17):
            phase=tau*j/16
            floating.location.x=v.x+.179*sin(phase)
            floating.location.y=v.y+.083*cos(phase)
            floating.keyframe_insert(data_path='location',frame=1+30*j)


def _trees():
    # 水杉沿湖东侧，艺术楼圆厅前留出视廊。高度与 5440 右岸轮廓比对。
    for v in range(1019,1858,10):
        u=1263.6+rng.uniform(-1.15,1.28)
        if 1631<v<1743: u+=3.625
        if v>1630:u+=.72
        h=rng.uniform(12.265,19.31)
        tree(*P(u,v+rng.uniform(-1.02,1.12)),h,'dawn')
        if rng.random()<.47:
            tree(*P(1269.22,v+3.65),h*.883,rng.choice(('dawn','pine','gold','green')))
    for i in range(13):
        u=rng.uniform(1225,1254)
        v=rng.uniform(1370,1512)
        tree(*P(u,v),rng.uniform(4.66,11.8),rng.choice(('red','gold','green','bare')))
    for u,v,h,k in ((1141,1353,9.9,'gold'),(1128,1373,8.12,'green'),(1142,1365,5.06,'mix'),
                    (1218,1421,7.3,'red'),(1217,1441,9.82,'gold'),(1224,1408,8.194,'green'),
                    (1143,1224,7.17,'green'),(1142,1277,8.8,'gold'),(1173,1273,7.55,'mix'),
                    (1199,1247,8.1,'green'),(1186,1224,7.69,'red')):
        tree(*P(u,v),h,k)
    for v in range(1360,1498,5):
        tree(*P(rng.uniform(1222,1254),v),rng.uniform(1.07,2.694),'bush')
    for j in range(24):
        tree(*P(rng.uniform(1203,1229),rng.uniform(1416,1457)),rng.uniform(.827,2.305),'bush')
    for v in range(1532,1842,5):
        u=1268 if 1632<v<1761 else 1262
        tree(*P(u+rng.uniform(-.938,.974),v),rng.uniform(.691,1.859),'bush')
    for u in range(1141,1257,9):
        tree(*P(u,rng.uniform(1142,1157)),rng.uniform(7.104,13.413),'mix')
        tree(*P(u,rng.uniform(1868,1873)),rng.uniform(4.815,13.671),'mix')
    for v in range(1159,1352,8):
        tree(*P(rng.uniform(1254,1258),v),rng.uniform(1.281,2.493),'bush')


def build():
    zone('50 · 水岸')
    rng.seed(5440)
    geo_rng.seed(1387)
    _mineral_shaders()
    _banks()
    _bridge()
    _steps()
    _boardwalk()
    _boat()
    _litter()
    _trees()
    flush()
