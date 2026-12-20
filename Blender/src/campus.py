"""Ground, roads and planting. Layout in photo coordinates from the 150 m scale on IMG_5460."""
from core import *
import flora, landmarks
from landmarks import rock,line,runline,annulus,oval
from random import Random
R=Random(473690)
U=R.uniform
def rect(a,b,c,d,m='grass',z=.117,h=.071):
    block(*P((a+c)/2,(b+d)/2),z-h,S(c-a),S(d-b),h,m)
def area(p,m='grass',z=.109,h=.068):poly([P(*a) for a in p],z-h,h,m)
def stroke(p,w,m,z=.138,h=.05):
    runline([P(*a) for a in p],w,z-h,h,m)
def stripe(p,w,m,z=.138,h=.05):
    for a,b in zip(p,p[1:]):
        line(P(*a),P(*b),w,z-h,h,m)
    for v in p[1:-1]:cyl(*P(*v),z-h/2,w/2,h,m,18)
def hedge(p,w=.95,m='hedge',h=.69):
    stripe(p,w,m,h,h-.106)
def row(a,b,spacing,lo,hi,kind='mix',jit=1.4,miss=0.):
    n=max(1,round(dist(a,b)/spacing))
    for j in range(n+1):
        if R.random()<miss:continue
        u=j/n;x=(1-u)*a[0]+u*b[0]+U(-jit,jit);y=(1-u)*a[1]+u*b[1]+U(-jit,jit)
        plant(x,y,lo,hi,kind)
def plant(u,v,lo=7,hi=12,kind='mix'):
    return flora.tree(*P(u,v),U(lo,hi),R.choice(kind) if isinstance(kind,list) else kind)
def grove(a,b,c,d,n,lo=7,hi=12,kind='mix',valid=None):
    for i in range(n):
        u,v=U(a,c),U(b,d)
        if valid and not valid(u,v):continue
        plant(u,v,lo,hi,kind)
def lamp(u,v,kind=0,ang=0):
    x,y=P(u,v)
    def p(a,b,z):return (x+cos(ang)*a-sin(ang)*b,y+sin(ang)*a+cos(ang)*b,z)
    h=[3.68,7.72,8.51,7.65][kind];r=[.054,.104,.086,.073][kind]
    cyl(x,y,.195,r*2.24,.23,'stone')
    cyl(x,y,h*.5+.104,r,h-.12,'white',12,r*.67)
    cyl(x,y,.433,r*1.51,.72,'white' if kind!=1 else 'gold',12,r*1.18)
    if kind==0:
        cyl(x,y,h+.14,.094,.275,'lamp',10,.198)
        cyl(x,y,h+.32,.316,.132,'dark',12,.048)
        cyl(x,y,h+.01,.206,.055,'steel')
        for i,j in circ(4):beam((x+i*.08,y+j*.08,h),(x+i*.17,y+j*.17,h+.29),.009,'dark',5)
    if kind==1:
        for z,r1,hh,r2 in [(h-.76,.12,.55,.26),(h-.31,.325,.095,.325),(h-.19,.29,.37,.24),(h+.012,.33,.063,.332),(h+.168,.26,.21,.107),(h+.39,.059,.37,.055)]:
            cyl(x,y,z,r1,hh,'brass',14,r2)
        sphere(x,y,h+.632,.117,.117,.139,'gold')
        for i,j in circ(8,ang):
            pts=[(x+i*a,y+j*a,z) for a,z in [(.19,h-.29),(.56,h-.685),(.739,h-.732),(.88,h-.605),(.976,h-.24),(.968,h-.09)]]
            for a,b in zip(pts,pts[1:]):beam(a,b,.026,'brass',7)
            cyl(*pts[-1],.08,.17,'gold',8,.107)
            sphere(pts[-1][0],pts[-1][1],h+.081,.174,.174,.179,'lamp')
        for s in [1,-1]:
            a,b,z=p(.44*s,0,4.56);box(a,b,z,.53,.085,.53,'red',ang+pi/4)
            sphere(a,b,z,.198,.199,.202,'gold',8);cyl(a,b,3.98,.018,.79,'red',6)
    if kind==2:
        box(x,y,h,1.32,.098,.854,'frame',ang)
        for i in [1,-1]:
            a,b,z=p(i*.316,-.051,h)
            box(a,b,z,.586,.023,.78,'solar',ang)
            for j in [-.14,.14]:box(*p(i*.316,-.068,h+j),.58,.012,.009,'frame',ang)
        beam((x,y,h-.6),p(0,-1.14,h-1.54),.039,'steel')
        a,b,z=p(0,-1.14,h-1.54);sphere(a,b,z,.168,.389,.087,'frame');box(a,b,z-.063,.24,.5,.044,'lamp')
    if kind==3:
        for i in range(7):
            a=i/7;b=(i+1)/7
            beam(p(0,-a*2.06,h+a-.58*a*a),p(0,-b*2.06,h+b-.58*b*b),.047,'frame',8)
        a,b,z=p(0,-2.27,h+.42)
        box(a,b,z,.39,.941,.132,'frame',ang);box(a,b,z-.076,.31,.746,.048,'lamp',ang)
def walk(p,w=3):
    stripe(p,w+.21,'sill',.164,.10)
    stripe(p,w,'pavers',.176,.089)
def road(a,b,width,skip=(),solid=True,tone=.0):
    x1,y1=P(*a);x2,y2=P(*b);L=hypot(x2-x1,y2-y1);r=atan2(y2-y1,x2-x1)
    z=.092+tone
    def pt(u,v):return (x1+u*cos(r)-v*sin(r),y1+u*sin(r)+v*cos(r))
    line((x1,y1),(x2,y2),width,.031,z-.031,'road')
    def test(i):return not any(j<i<k for j,k in skip)
    for j in [-1,1]:
        for i in range(ceil(L/1.52)):
            if not test((i+.5)*1.52):continue
            block(*pt((i+.5)*1.52,j*width*.5),z-.021,1.512,.202,.155,'stone',r)
            if solid:block(*pt((i+.5)*1.52,j*(width*.5-1.43)),z,1.523,.098,.005,'mark',r)
    if solid:
        for i in range(0,int(L)-2,7):
            if test(i+1):block(*pt(i+1.43,0),z,2.9,.109,.008,'amber',r)
def zebra(u,v,n=9,rot=0):
    for i in range(n):
        dx=.863*(i-(n-1)*.5)
        block(X(u)+dx*cos(rot),Y(v)+dx*sin(rot),.097,.43,3.,.009,'mark',rot)
def base():
    zone('11 · 铺地与道路')
    group('广场与道路底板')
    rect(115,620,1127,1878,'pavers',.045,.62)
    rect(1127,620,1272,1010,'grass',.069,.88)
    rect(1127,1874,1272,1878,'grass',.07,.3)
    rect(602,1878,795,1955,'road',.055,.58)
    rect(602,1871,795,1881,'road',.065,.33)
    rect(493,629,1127,1079,'concrete',.051)
    rect(506,1086,774,1279,'pavers',.061)
    rect(402,1320,1092,1810,'pavers',.05)
    area([(492,1310),(856,1310),(857,1449),(723,1483),(563,1519),(412,1554),(384,1452)],'road',.065)
    rect(613,1703,794,1878,'pave',.084)
    rect(829,1550,902,1813,'pave',.069)
    rect(800,1360,871,1682,'pave',.065)
    rect(609,1861,793,1886,'pave',.061)
    oval(0,0,63.,43.66,.055,.024,'pave',202)
    area([(369,1504),(414,1482),(609,1688),(612,1739),(537,1710)],'pave',.077)
    for a,b in [(566,1494),(711,1461),(854,1414)]:rect(a-10,b,a+10,1582,'pave',.075)
    # West-side diagonal between the ball courts and teaching blocks
    road((485,644),(485,1302),11.6,[(23,48),(101,123),(155,183),(192,210),(241,260)],True)
    road((484,1290),(377,1442),11.1,[(0,8),(62,76)],True,-.004)
    road((377,1442),(389,1508),9.64,[(0,4),(21,28)],True,-.005)
    road((485,1295),(853,1295),12.4,[(0,9),(112,128),(131,146)],True,.001)
    road((790,620),(790,1295),12.5,[(0,6),(35,52),(77,97),(109,126),(147,155),(170,196),(251,265)],True)
    road((485,1085),(790,1085),10.25,[(0,6),(112,128)],True,-.003)
    road((485,740),(1144,740),8.5,[(0,8),(109,128),(176,188),(241,263)],True,-.006)
    road((485,916),(790,916),6.4,[(0,7),(47,58),(108,122)],False,-.005)
    road((790,840),(1140,840),7.3,[(0,7),(55,72),(130,145)],True,-.003)
    road((790,908),(954,908),6.1,[(0,7),(56,65)],False,-.004)
    road((790,1006),(958,1006),6.3,[(0,7),(59,75)],False,-.003)
    road((957,706),(958,1012),5.58,[(0,3),(8,20),(40,58),(72,83),(109,120)],False,-.004)
    road((1104,1818),(1104,1180),7.8,[(0,7),(48,56),(119,136),(155,173),(214,235),(237,255)],False)
    road((1104,1180),(1154,630),7.6,[(0,6),(67,77),(126,135),(167,176)],False,-.002)
    road((864,1295),(851,1543),7.21,[(0,5),(84,102)],False)
    road((853,1295),(790,1295),8.0,[(0,35)],False,-.001)
    road((137,1172),(485,1172),6.05,[(4,21),(126,136)],False)
    for u,v,t in [(508,1295,pi/2),(485,1267,0),(512,1085,pi/2),(485,1063,0),(485,1107,0),(767,1295,pi/2),(790,1269,0),(790,1111,0),(790,1062,0),(766,1085,pi/2),(790,768,0),(790,715,0),(810,840,pi/2),(790,866,0),(790,980,0),(815,740,pi/2),(790,930,0),(1104,1445,0)]:
        zebra(u,v,10 if u<805 else 7,t)
    # drains/manhole covers
    for u in [641,758]:
        for v in [1765,1801,1837]:
            cyl(*P(u,v),.088,.256,.006,'dark',16)
            cyl(*P(u,v),.092,.22,.004,'steel',16)
    for u in range(509,752,30):
        rect(u,1307,u+2,1308,'dark',.099,.014)
        for k in range(9):rect(u+.2*k,1307,u+.2*k+.09,1308,'steel',.102,.01)
    for u,v in [(485,967),(485,1203),(790,1033),(790,1175),(1104,1622),(1104,1679)]:
        cyl(*P(u+6,v),.097,.326,.013,'dark',16);cyl(*P(u+6,v),.106,.293,.007,'steel',16)
def west():
    zone('12 · 绿地与小径')
    group('西南林园 · 退让广场')
    area([(117,1501),(386,1501),(548,1669),(584,1719),(623,1733),(622,1856),(593,1875),(117,1875)],'dry')
    area([(134,1456),(370,1456),(373,1515),(134,1515)],'grass',.113)
    area([(790,1736),(845,1734),(846,1787),(1095,1788),(1093,1876),(789,1875)],'grass')
    for sign in (-1,1):
        def mir(u,v):return (700+sign*u,v)
        p=[mir(79,1867),mir(79,1759),mir(87,1731),mir(108,1724),mir(116,1735),mir(102,1850)]
        area(p,'grass',.145)
        stripe(p[:4],.26,'sill',.213,.123)
        hedge(p[:4],1.34,'privet',.68)
        for v in [1825,1760]:lamp(*mir(76,v),1,pi/2)
        row(mir(87,1742),mir(87,1849),17,9.6,15.5,['green','mix','red','gold','green'],2)
        row(mir(86,1742),mir(86,1843),5,.74,1.63,'bush',1.5)
        for v in [1760,1807,1835]:
            plant(*mir(98,v),9.8,14.4,'pine')
        for j in range(3):rock(*P(*mir(84,1751+j*22)),.42,.94,.62,.78,'stone')
    hedge([(417,1541),(462,1589),(526,1656),(558,1691),(586,1712),(611,1723)],1.02,'hedge',.83)
    walk([(125,1491),(368,1490),(413,1569),(464,1648),(493,1720),(530,1786),(609,1825)],4.3)
    walk([(142,1848),(227,1830),(331,1835),(448,1841),(522,1825),(583,1814),(616,1799)],3.22)
    walk([(172,1524),(197,1579),(273,1605),(314,1652),(339,1724),(379,1763),(464,1776),(504,1799)],2.4)
    walk([(312,1516),(344,1554),(389,1635),(366,1688),(283,1734),(240,1806),(215,1834)],2.8)
    for v in [1533,1626,1685,1757,1793]:lamp(399+(v-1530)*.49,v)
    # woodland: central footpaths kept clear
    def valid(u,v):
        return u<min(592,358+(v-1500)*.88) and abs(u-(390+(v-1510)*.5))>8 and abs(v-1835)>9
    grove(136,1516,593,1862,394,8.9,18.9,['mix','mix','gold','red','green','green','pine','pine','bare'],valid)
    grove(125,1521,598,1862,248,2,5.9,['bush','bush','pine','red'],valid)
    grove(497,1706,596,1859,39,9,17,['green','gold','red','pine','green'])
    grove(813,1795,1089,1864,78,7.5,15.5,['mix','gold','pine','green'])
    row((136,1522),(136,1865),15.,7,13,'pine')
    row((397,1559),(542,1712),19,8.8,14,'gold')
    row((173,1861),(588,1861),15,12,16,'green')
    row((805,1864),(1101,1864),15,10,16,['green','gold','pine'])
    group('园中六角亭')
    x,y=P(317,1644)
    oval(x,y,6.,6.,.12,.083,'pavers',48)
    for i in range(3):cyl(x,y,.243+i*.124,3.65-i*.31,.134,'stone',6)
    for i,j in circ(6):
        cyl(x+i*2.6,y+j*2.6,2.28,.156,3.72,'lacquer',12)
        cyl(x+i*2.6,y+j*2.6,.592,.221,.29,'tileDark',12)
    for j in range(6):
        def pos(k,d,z):return x+d*cos(k*tau/6),y+d*sin(k*tau/6),z
        a=pos(j,2.62,.91);b=pos(j+1,2.62,.91)
        if j%3:
            line(a[:2],b[:2],.366,.89,.13,'lacquer')
            for k in range(9):
                q=Vector(a).lerp(Vector(b),k/9);cyl(q.x,q.y,1.25,.034,.71,'lacquer',6)
            beam((*a[:2],1.6),(*b[:2],1.6),.074,'lacquer')
        beam(pos(j,2.62,3.52),pos(j+1,2.62,3.52),.132,'lacquer')
        for i in range(9):
            def lip(t):return tuple(Vector(pos(j,3.66,3.82)).lerp(Vector(pos(j+1,3.66,3.82)),t)+Vector((0,0,.28*abs(2*t-1)**4)))
            p,q=lip(i/9),lip((i+1)/9)
            face([p,q,(x,y,5.41)],'tileDark')
            beam(p,(x,y,5.41),.087 if i else .136,'tile',7)
    cyl(x,y,5.44,.19,.59,'tileDark',10,0)
    for i,j in circ(12):plant(317+16*i,1644+16*j,1.,1.95,'bush')
def forecourts():
    group('三栋教学楼前 · 花木与太阳能柱灯')
    # Narrow planted wedges clipped by the plaza's outer ellipse
    for i,(u,v,shape) in enumerate([
      (431,1512,[(435,1527),(555,1527),(556,1574),(546,1590),(532,1619),(434,1528)]),
      (574,1481,[(578,1497),(698,1497),(698,1520),(652,1523),(612,1531),(575,1542)]),
      (714,1449,[(719,1465),(840,1465),(840,1555),(794,1535),(762,1527),(718,1520)])]):
        area(shape,'grass',.148)
        stripe(shape+[shape[0]],.244,'sill',.219,.139)
        hedge(shape[1:],.876,'hedge',.682)
        for j in range(7):
            xx=u+12+j*16.8
            if i==0 and j<1:continue
            plant(xx,v+21+R.random()*5,9.8,15.62,['green','gold','mix','bare'])
            if i!=0 or j>2:
                plant(xx+U(-2,2),v+33,5.2,11.1,['pine','mix','red','green'])
                plant(xx-3,v+32,1.33,2.64,'bush')
            if i<1 and j>2 or i==2:
                plant(xx-1,shape[-2][1]-7 if i==2 else v+49,7.9,12.1,['green','gold','mix','red'])
        row((u+7,v+13),(u+125,v+13),6.,.69,1.34,'bush',1.1,.18)
        for j in (18,82,110):
            xx=u+j;vv=v+25
            if i==0:vv+=max(0,(j-21)*.72-17)
            if i==1:vv+=max(0,(100-j)*.2)
            if i==2:vv+=max(0,(j-26)*.36)
            if not (i==0 and j==18):lamp(xx,vv,2)
        rock(*P(u+75,v+28),.535,1.34,.76,.852,'granite')
    # hedge on west edges, lawn shade along courts
    for j in range(3):
        u,v=((431,1512),(574,1481),(714,1449))[j]
        hedge([(u+4,v+13),(u+119,v+13)],.82,'hedge',.796)
        for a in [0,1]:lamp(u+8+111*a,v+8)
    for u,v in [(700,1523),(572,1546),(795,1540),(530,1611)]:plant(u,v,7.9,11.4,'red')
    for u,v in [(386,1507),(396,1519),(408,1530),(546,1601),(580,1552)]:
        plant(u,v,4.,7.9,'green')
    for a,b in [(468,1461),(604,1420),(745,1398)]:
        row((a,b+3),(a+57,b+3),14,5.5,7.2,'mix')
    # Paved, gridded tree court and covered noticeboards north of the three wings
    group('树阵广场 · 方形树池、橱窗、座凳')
    for j in range(6):
        for i in range(18):
            u,v=422+i*24.6+U(-.65,.65),1321+j*22
            if u<502-(v-1296)*.64 or v>1454-(u-418)*.214:continue
            x,y=P(u,v)
            block(x,y,.062,2.15,2.15,.162,'concrete')
            block(x,y,.217,1.82,1.82,.041,'soil')
            plant(u,v,7.,11.,['mix','gold','green','bare','bare','red'])
            if j==0 and i%3==1:lamp(u+7,v+1,0)
    for i in range(12):
        u=483+i*29;v=1418-(u-463)*.194
        x,y=P(u,v)
        for s in (-1,1):cyl(x+s*1.66,y,1.21,.059,2.36,'red',8)
        box(x,y,1.52,3.26,.094,1.276,'red')
        for l in [-1,1]:
            box(x,y+l*.052,1.52,3.12,.014,1.136,'cream')
            for m in [-1,1]:
                box(x+.796*m,y+l*.073,1.56,1.24,.016,.717,R.choice(['#a47653','#93a8b5','#976049','#957a67']))
        hip(x,y,2.35,3.97,1.68,.38,'tileDark')

def build():
    base();landmarks.build();west();forecourts();east();sportsedge();north();detail();garden()
    import memory
    memory.west()
    flush()


def east():
    zone('12 · 绿地与小径')
    group('东岸 · 水杉路')
    # paved 6.5m full-width path with paired metasequoia allees
    rect(1086,1300,1127,1825,'grass',.095)
    rect(1095,1205,1114,1820,'concrete',.123)
    for u in [1091.9,1116.1]:
        row((u,1808),(u,1369),12.8,16.8,21.8,'dawn',.68)
        row((u,1347),(u,1217),13.1,14.6,20.6,'dawn',.76)
        row((u,1822),(u,1860),12.8,12.5,17.8,'dawn',.8)
        for v,v1 in [(1372,1615),(1627,1753),(1768,1813),(1244,1340)]:
            uu=u+(-2.74 if u<1103 else 2.74)
            hedge([(uu,v),(uu,v1)],.89,'hedge',.626)
            uuu=1094.84 if u<1103 else 1114.16
            stripe([(uuu,v),(uuu,v1)],.126,'cream',.192)
    row((1122,1812),(1123,1458),18.,7,12,['dawn','dawn','dawn','bare','red'],1.9,.18)
    # Row sampling is deterministic from here on.
    for v in range(1395,1823,57):lamp(1117,v)
    for v in range(1244,1343,53):lamp(1090,v)
    for u,v in [(1092,1708),(1118,1708),(1122,1680),(1088,1499),(1087,1572),(1117,1248),(1094,1364)]:
        plant(u,v,10.7,15.3,'gold')
    for u,v in [(1115,1550),(1118,1411),(1117,1695),(1093,1467),(1094,1793)]:
        rock(*P(u,v),.635,.85,.652,.98,'stone')
    rect(873,1438,1088,1541,'grass',.104)
    rect(868,1608,1087,1644,'grass',.115)
    rect(783,1674,866,1787,'grass',.119)
    rect(864,1666,906,1714,'grass',.114)
    rect(976,1323,1068,1383,'pavers',.077)
    rect(866,1537,899,1596,'grass',.139)
    # garden loops around the L-shaped classroom buildings
    for a,b in [(984,1484),(1055,1484)]:annulus(*P(a,b),S(47),S(26),2.1,1.98,.126,.044,'pave',n=64)
    walk([(864,1499),(916,1501),(971,1475),(1020,1479),(1050,1493),(1087,1491)],2.04)
    walk([(852,1649),(939,1629),(981,1626),(1051,1632),(1091,1626)],2.65)
    for u1,v1,u2,v2,step in [(884,1429,1079,1429,17),(939,1509,1072,1509,15),(886,1607,1075,1607,18),(893,1642,1073,1642,16),(882,1789,1083,1789,23),(869,1479,871,1648,21),(799,1721,895,1722,16),(868,1311,870,1468,17)]:
        row((u1,v1),(u2,v2),step,7.6,12.7,['green','bare','green','gold','mix','mix','red'],1.68,.1)
        row((u1,v1+3),(u2,v2+3),6,.8,1.78,'bush',2.,.22)
        hedge([(u1,v1),(u2,v2)],.782,'hedge',.645)
    for v in [1377,1432,1490,1561,1626,1689]:
        lamp(864,v,1 if v==1626 else 0)
    for u,v in [(895,1516),(883,1561),(949,1478),(1031,1494),(997,1527),(914,1633),(974,1618),(1068,1635),(1032,1372),(816,1702),(857,1712),(869,1729)]:
        plant(u,v,7.5,13.7,'pine')
        for _ in range(5):plant(u+U(-7.5,7.5),v+U(-7.5,7.5),.7,2.,'bush')
    for u,v,c,d in [(807,1690,855,1777),(942,1441,1080,1469),(945,1516,1031,1534),(865,1581,890,1638),(960,1613,1082,1640)]:
        grove(u,v,c,d,17,3.4,9.42,['green','mix','mix','bare','red','gold','pine'])
    row((811,1737),(811,1851),13,6.,11.7,['green','mix'])
    for u in (834,878,920,987,1044):lamp(u,1826,1)
    row((819,1707),(885,1707),15.,8.2,11.,'green')
    for v in [1329,1387,1543,1692,1740,1811]:
        for u in [1091,1117]:plant(u,v,1.6,2.3,'bush')
    group('林道 · 自然落叶')
    for i in range(6400):
        u=U(1094.6,1113.4) if R.random()<.31 else R.choice([1095.3,1112.2])+U(-2.2,1.9)
        x,y=P(u,U(1278,1806));z=.129+U(0,.006)
        w=U(.043,.096);a=U(-pi,pi);d=cos(a)*w;e=sin(a)*w
        m=R.choice(['#955b2a','#a67d34','#bc8c42','#9e5d25','#633f26','#c99951'])
        face([(x-d,y-e,z),(x+.53*e,y-.53*d,z+U(.003,.021)),(x+d,y+e,z+.009),(x-.53*e,y+.53*d,z+.015)],m)
def sportsedge():
    group('操场外缘绿带')
    rect(120,1138,459,1163,'grass',.123)
    rect(119,632,146,1875,'grass',.092)
    rect(466,638,471,1114,'grass',.121)
    for u1,u2 in [(139,287),(320,454)]:
        row((u1,1152),(u2,1152),9.5,4.2,7.4,['pine','pine','green'],2.1)
        hedge([(u1,1150),(u2,1150)],1.77,'hedge',1.1)
    for v1,v2 in [(666,916),(957,1066),(1101,1123)]:
        row((469,v1),(469,v2),12.,6.,10.,['green','mix','bare'],.97)
        hedge([(469,v1),(469,v2)],1.1)
    for a,b in [((146,1186),(449,1186)),((138,1451),(352,1451)),((131,1196),(131,1440)),((465,1275),(361,1436)),((139,633),(473,633)),((119,645),(119,1134))]:
        row(a,b,16,9.5,13.88,['green','mix','bare','mix'],1.,.13)
        hedge([a,b],.91,'hedge',.664)
    row((186,1481),(363,1481),12,9.2,13.8,'green')
    row((119,1183),(119,1462),17,9.,13.,'green')
    for y in (686,799,876,959,1042,1140,1210,1263):lamp(501,y,3,pi*1.5)
    for x in range(166,440,92):lamp(x,1181,3)
    for x in range(165,349,54):lamp(x,1474)
def north():
    group('北区 · 林带、边庭与交通岛')
    for a,b,c,d in [
        (804,628,1146,657),(806,756,1129,770),(804,850,948,900),(821,922,940,939),
        (965,864,1113,875),(966,935,1100,972),(829,997,948,998),(798,1022,1104,1253),
        (497,751,587,798),(495,1012,513,1071),(505,934,518,1037),(497,1100,555,1208),
        (567,1099,769,1106),(675,1204,708,1218),(516,1275,769,1278),
        (550,853,584,889),(647,926,773,1066),(1158,634,1262,1006)]:
        if a==497 and b==1100:
            area([(500,1104),(533,1104),(555,1165),(549,1198),(504,1198)],'grass',.139)
        elif a==798:
            area([(808,1026),(947,1026),(970,1048),(1099,1048),(1086,1248),(807,1245)],'grass',.123)
        else:rect(a,b,c,d,'grass',.113)
    for a,b,step in [
        ((812,640),(1128,640),16),((814,725),(1132,725),18),((811,758),(1117,758),16.2),
        ((820,829),(1126,829),16),((808,860),(944,860),14),((982,930),(1092,930),12),
        ((965,957),(1087,957),16),((811,924),(938,924),14),((812,994),(941,994),15),
        ((970,1035),(1090,1035),15),((773,780),(773,1051),15),((811,773),(811,1052),15),
        ((771,1106),(771,1266),14),((811,1125),(809,1260),16),((501,771),(501,894),17),
        ((502,937),(501,1054),17),((627,927),(628,1065),14),((517,1102),(758,1102),17),
        ((513,1068),(764,1068),15),((594,731),(759,731),17),((1093,1191),(1141,655),14),
        ((1166,1001),(1249,1001),14),((1235,645),(1246,986),17),((1155,633),(1208,630),14)]:
        for k in range(round(dist(a,b)/step)+1):
            t=k/round(dist(a,b)/step)
            u=a[0]+(b[0]-a[0])*t;v=a[1]+(b[1]-a[1])*t
            if 1180<u<1217 and 800<v<1010 or 763<u<823 and (895<v<923 or 995<v<1024):continue
            plant(u+U(-1.6,1.6),v+U(-1.4,1.4),7.3,12.66,['green','bare','green','gold','mix','green','red'])
            if not k%2:plant(u+4,v+U(-2,2),.88,1.84,'bush')
        if a!=(1166,1001):hedge([a,b],.93,'hedge',.72)
    # tower garden in the foreground of high-res 241B
    hedge([(505,1101),(505,1201),(548,1201),(555,1180)],1.04,'hedge',.726)
    for u,v in [(518,1124),(519,1157),(541,1176),(512,1183)]:plant(u,v,5.2,7.4,'pine')
    for u,v in [(505,1129),(534,1195),(517,1175),(534,1143),(546,1167),(527,1144)]:
        plant(u,v,4.,7.,'bare')
        rock(*P(u,v),.69,.89,.68,1.31,'granite')
        grove(u-6,v-6,u+7,v+7,6,.95,2.38,'bush')
    for u,v in [(512,1166),(547,1201),(531,1201),(566,1180),(656,1208),(716,1215),(532,1273),(602,1274),(703,1271),(749,1273)]:lamp(u,v)
    for v in (667,717,789,884,954,1051,1123,1197,1260):lamp(806,v,3,-pi/2)
    for u in (539,633,728,833):lamp(u,1276,3)
    for u in (631,703,921,1025):lamp(u,756,3,pi)
    for a,b in [(523,587),(623,652),(699,759)]:
        hedge([(a,1276),(b,1276)],1.19)
        row((a,1276),(b,1276),14,2.1,4.,'bush')
    for u in [516,602,718,855,932,988,1022,1074]:
        for j in range(6):rect(u-2.5+j*6.45,718,u-2.21+j*6.45,729,'mark',.08,.016)
    # old school courtyard, paths and peony planting
    walk([(1197,824),(1197,885)],3.7)
    walk([(1197,911),(1197,996)],3.55)
    walk([(1145,1006),(1198,1006),(1261,1006)],4.)
    for sign in [-1,1]:
        row((1197+sign*10,916),(1197+sign*10,982),6.5,.75,1.4,'bush',1.25)
        for i in range(14):
            u,v=1197+sign*U(8,31),U(917,974)
            plant(u,v,1,2.55,'bush')
            for j in range(8):sphere(*P(u+U(-2,2),v+U(-2,2)),U(.52,.95),.116,.113,.116,R.choice(['#b3324b','#b13767','#c26676','#b64345','#efd9cc']),6)
        row((1197+sign*34,817),(1197+sign*34,982),19,7,10.8,['pine','bare','green','gold'])
    grove(1161,658,1238,757,16,6.9,11.,'mix')
    grove(1163,837,1238,876,20,5.8,9.5,'mix',lambda u,v:abs(u-1197)>8)
    group('北苑 · 放射庭院')
    rect(647,932,766,1062,'pavers',.138)
    x,y=P(718,1007)
    oval(x,y,15.75,15.75,.139,.023,'pave',128)
    for r in [7.69,14.48,15.74]:
        annulus(x,y,r,r,.18,.18,.161,.025,'sill',n=120)
    for k,(i,j) in enumerate(circ(16,pi/16)):
        a,b=x+13.57*i,y+13.57*j
        line((x+7.7*i,y+7.7*j),(a,b),.55 if k%2 else .19,.16,.035,'stone' if k%2 else 'cream')
        block(a,b,.165,1.8,1.8,.15,'granite',atan2(j,i));block(a,b,.314,1.61,1.61,.021,'soil',atan2(j,i))
        flora.tree(a,b,U(6.1,10.22),'green' if k%4 else 'bare')
        if k%2:
            for w in (-1,1):
                block(x+16.52*i-j*w*.7,y+16.52*j+i*w*.7,.13,.28,.45,.4,'dark',atan2(j,i)+pi/2)
            for w in (-1,0,1):
                block(x+(16.52+w*.176)*i,y+(16.52+w*.176)*j,.53,2.2,.165,.058,'lacquer',atan2(j,i)+pi/2)
    oval(x,y,7.48,7.48,.164,.125,'sill',128)
    for k in range(12):
        def sector(r,a):
            t=(k+a)*pi/6+.074*sin(r*.36)+.036*r
            return (x+r*cos(t),y+r*sin(t))
        m=('privet','russet','hedge','privet','russet','privet')[k%6]
        pts=([sector(1.+j*.631,0) for j in range(10)]+[sector(7.31,i/10) for i in range(10)]+
            [sector(7.31-j*.631,1) for j in range(10)]+[sector(1.,1-i/6) for i in range(6)])
        poly(pts,.285,.36+.057*(k%3),m)
        if k%3==1:
            a=sector(7.4,.54);b=sector(13.77,.54)
            line(a,b,.81,.182,.33,m)
    oval(x,y,1.12,1.12,.244,.25,'soil',40)
    plant(718,1007,4.2,4.8,'pine')
    grove(643,944,677,1050,12,6.57,11.,['pine','gold','green'])
    for u in (658,755):
        for v in (951,1049):lamp(u,v,0)
    group('东园 · 纪念景观')
    # paths with stone margins, gathering area and garden statuary
    walk([(810,1085),(877,1082),(931,1134),(960,1244)],3.)
    walk([(855,1245),(884,1197),(955,1137),(1029,1123),(1081,1102)],3.26)
    walk([(922,1028),(906,1065),(927,1098),(1028,1187),(1056,1221),(1079,1236)],2.33)
    oval(*P(1010,1154),13,14.4,.18,.048,'pave')
    annulus(*P(1010,1154),12,13.45,.26,.32,.228,.048,'stone')
    xx,yy=P(1010,1154)
    import memory
    memory.east(xx,yy)
    def keep(a,b):
        return hypot(a-1010,b-1154)>41 and abs(a-b*.4-433)>8 and not (a<843 and b>1140)
    grove(824,1040,1077,1239,151,7.,14.,['mix','mix','green','pine','green','bare','gold'],keep)
    grove(824,1040,1077,1239,147,.92,3.6,'bush',keep)
    for u,v in [(894,1077),(865,1091),(879,1184),(1063,1112),(1005,1208),(1043,1211),(901,1126)]:
        rock(*P(u,v),.76,1.29,.87,1.53,'granite');lamp(u+5,v)
    for u in [833,858,881,904]:
        rect(u-5,1152,u+5,1194,'privet',.472,.36)
    row((1097,1122),(1086,1247),12,13.9,20.,'dawn')
    row((1122,1141),(1117,1231),12.3,13.5,20.4,'dawn')
    row((921,1260),(1075,1259),15,8.5,13.,'green')
def detail():
    group('门外石墩 · 校内自行车')
    # The stone bollards are included with the street model.
    for u,v,cnt in [(629,1280,15),(881,1679,13),(727,1422,7),(757,718,9),(682,907,15),(488,1520,7),(531,1178,6),(910,1511,7)]:
        for j in range(cnt):
            x=X(u)+.71*j;y=Y(v)+U(-.18,.17)
            r=U(-.4,.4)
            def p(a,b,z):return x+a*cos(r)+b*sin(r),y-a*sin(r)+b*cos(r),z
            m=R.choice(['steel','#67564e','#4a575e','#54464c','red','dark'])
            for s in (-1,1):
                pts=[p(0,s*.52+i*.316,.412+k*.316) for i,k in circ(12)]
                for a,b in zip(pts,pts[1:]+pts[:1]):beam(a,b,.03,'black',5)
                beam(p(0,s*.52,.416),p(0,.021,.46),.043,m,5)
                beam(p(0,s*.52,.416),p(0,.39*s,1.04),.034,m,5)
            beam(p(0,-.36,.886),p(0,.32,.715),.049,m,5)
            beam(p(-.27,.38,1.066),p(.27,.38,1.066),.029,'dark')
            sphere(*p(0,-.36,1.029),.15,.213,.061,'black',8)
    # ceramic potted evergreens, two rows of cars by the office courtyard
    import town
    if hasattr(town,'_car'):
        for u,v,n in [(865,1795,6),(957,1797,7),(1008,1610,5),(685,909,8),(517,715,5),(975,1735,4)]:
            for j in range(n):
                if R.random()>.24:town._car(*P(u+8.5*j,v+U(-1.2,1.2)),pi/2+U(-.07,.07))
    group('校园围栏与细部')
    for a,b in [((128,1875),(608,1875)),((793,1875),(1126,1875)),((122,630),(775,630)),((805,630),(1265,630)),((117,630),(117,1875)),((1265,630),(1265,1002))]:
        p,q=P(*a),P(*b);count=round(dist(p,q)/4.7)
        line(p,q,.339,.036,.427,'brick')
        for z in (.616,1.632,1.774):line(p,q,.066,z,.064,'mesh')
        for j in range(count+1):
            x,y=Vector(p).lerp(Vector(q),j/count)
            block(x,y,.062,.426,.436,1.967,'brick');block(x,y,2.022,.576,.575,.163,'cream')
            if j<count:
                for k in range(1,17):
                    xx,yy=Vector(p).lerp(Vector(q),(j+k/17)/count)
                    block(xx,yy,.44,.036,.036,1.474,'mesh')
    # More height and depth against the classroom front
    for a,b,c,d in [(462,1538,546,1554),(587,1504,681,1524),(724,1470,834,1508)]:
        for i in range(14):
            u=U(a,c);v=U(b,d)
            if c==546 and v>1521+(u-434):continue
            if c==681 and v>1521+(681-u)*.21:continue
            plant(u,v,8.5,14.92,['green','bare','mix','gold','bare','green','green'])
        for i in range(21):plant(U(a,c),U(b,d),.96,2.4,'bush')
    row((837,1499),(838,1552),15,8.5,13.8,['gold','green'])
    row((826,1709),(867,1711),13,7.6,11.8,['gold','green','bare'])
    for u,v in [(853,1595),(853,1652),(793,1808),(594,1808),(604,1716),(850,1687),(842,1578),(802,1722)]:
        plant(u,v,8.5,12.3,'green')


def garden():
    # IMG video 00:53.5 — white garden screen, stone ring, wave-ridge tiles.
    # Location relative to the wooded pavilion is an estimate.
    zone('12 · 绿地与小径')
    group('馨园 · 园路')
    x,y=P(316,1680)
    for o in list(layer('林木 · 秋色').all_objects):
        a,b=o.location.x-x,o.location.y-y
        border=5.74 if abs(b)<1.63 else 3.76 if -13.9<b<6.3 else 2.52
        if (abs(a)<border and -15<b<12.15) or hypot(a-.4,b-13.8)<4.18:
            o.location.x=x+(1 if a>0 else -1)*(border+2.3+abs(a)*1.18)
    walk([(317,1644),(316,1673),(316,1696),(338,1724)],2.21)
    for k in (-1,1):
        xx=x+k*3.92
        block(xx,y-1.7,.113,2.54,1.11,.098,'pave')
        for a in (-.83,.83):block(xx+a,y-1.7,.21,.16,.44,.38,'dark')
        for a in range(5):block(xx,y-1.93+a*.119,.587,2.3,.102,.059,'lacquer')
        for i in range(11):
            flora.tree(x+k*(1.6+.15*sin(i)),y+2.1+.7*i,.65+.232*sin(i*.74),'bush')
    group('馨园 · 月洞门与波形瓦当')
    def h(t):
        return 2.97+(.89*(.5+.5*cos(pi*t/2.52)) if abs(t)<2.52 else 0)
    def section(pts,mi,ma,mt):
        p=[(x+u,y+ma,z) for u,z in pts]
        q=[(x+u,y+mi,z) for u,z in pts]
        tube(p,q,mt)
    def wall(a,b,lo1,lo2):
        section([(a,lo1),(b,lo2),(b,h(b)),(a,h(a))],-.223,.223,'cream')
    R=1.39;Z=1.536;w=5.06
    for s in [-1,1]:
        for i in range(32):
            a,b=R+(w-R)*i/32,R+(w-R)*(i+1)/32
            wall(s*a,s*b,.14,.14)
        length=w-R+.09
        for z,thick,depth,mt in [(.12,.81,.566,'granite'),(.86,.089,.638,'stone')]:
            block(x+s*(w-.5*length),y,z,length,depth,thick,mt)
        for j in range(5):
            block(x+s*3.34,y-.287,.27+.127*j,3.35,.016,.012,'sill')
        for i in range(17):
            a,b=.39*(i/17*2-1),.39*((i+1)/17*2-1)
            section([(s*3.25+r*sin(t),-.512+r*cos(t)) for r,t in [(2.21,a),(2.21,b),(2.81,b),(2.81,a)]],-.275,-.204,'stone')
        section([(s*1.,.149),(s*R,.149),(s*R,Z),(s*1.,Z-sqrt(R*R-1))],-.215,.215,'granite')
        block(x+s*1.181,y,.156,.408,.64,.507,'granite')
    for i in range(72):
        a,b=pi*i/72,pi*(i+1)/72
        wall(R*cos(b),R*cos(a),Z+R*sin(b),Z+R*sin(a))
    a0=-acos(1/R)
    for i in range(108):
        a=a0+(pi-2*a0)*i/108;b=a+(pi-2*a0)/108
        section([(r*cos(t),Z+r*sin(t)) for r,t in [(R,a),(R,b),(R+.33,b),(R+.33,a)]],-.305,.305,'granite')
        for d in (-.31,.31):
            beam((x+R*cos(a),y+d,Z+R*sin(a)),(x+R*cos(b),y+d,Z+R*sin(b)),.03,'sill',6)
    for i in range(62):
        a=-5.15+i*10.3/62;b=a+10.3/62
        for s in (-1,1):
            p=(x+a,y,h(a)+.26);q=(x+a,y+s*.457,h(a)+.033)
            face([q,(x+b,q[1],h(b)+.033),(x+b,y,h(b)+.26),p],'#505056')
            beam(p,q,.063,'#323138',10);beam(q,(q[0],q[1],q[2]-.106),.056,'#3b3838',9)
        beam((x+a,y,h(a)+.284),(x+b,y,h(b)+.284),.082,'#474448',10)
    group('馨园 · 题名石')
    a,b=x-2.36,y-6.28
    sphere(a,b,.625,1.56,.832,.964,'granite',32)
    # fine inset against the front of the stone; letters follow its curvature
    for i,ch in enumerate('馨园'):
        z=1.194-i*.416
        ob=label(ch,a,b-.832*sqrt(1-((z-.625)/.964)**2)-.018,z,.411,'inscription',extrude=.015)
        ob.rotation_euler.x=pi/2-atan((z-.625)/1.06)
    for i in range(24):
        flora.tree(a+1.64*cos(tau*i/24),b+.87*sin(tau*i/24),.499+.143*sin(i*1.8),'bush')
    for j in range(15):
        flora.tree(x+3.25+sin(j*.43),y-j*.96,.51+.134*sin(2*j),'bush')
    flush()
