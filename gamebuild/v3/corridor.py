"""Walk V3 · 三座教学楼首层与德源楼室内连廊。米制，南面 -Y，走道标高 0.60。
上跨部分继续沿用原模型。逐面开口而非整栋布尔，避免窗框、玻璃、退进墙和建筑实心内衬残留。
室内布局和门牌为交互动线示意。
"""
import bpy,bmesh
from core import *

# 裁掉首层的实体占位和立面构件；保留每个原面的材质、绕序及非开口区域。
def carve(obj, x0,x1,y0,y1,z0=.29,z1=4.073):
    bm=bmesh.new();bm.from_mesh(obj.data)
    M=obj.matrix_world;inv=M.inverted()
    ranges=[(x0,x1),(y0,y1),(z0,z1)]
    pending=[];gone=[]
    for f in bm.faces:
        verts=[M@v.co for v in f.verts]
        if any(max(t[k] for t in verts)<=a or min(t[k] for t in verts)>=b
               for k,(a,b) in enumerate(ranges)):continue
        gone.append(f)
        for k,(lo,hi) in enumerate(ranges):
            if not verts:break
            for edge,sign in ((lo,1),(hi,-1)):
                if not verts:break
                keep=[];extra=[]
                for a,b in zip(verts[-1:]+verts[:-1],verts):
                    da=(a[k]-edge)*sign;db=(b[k]-edge)*sign
                    if da*db<0:
                        p=a.lerp(b,da/(da-db));keep.append(p);extra.append(p)
                    if db>=0:keep.append(b)
                    if db<=0:extra.append(b)
                if len(extra)>2:pending.append((f.material_index,extra))
                verts=keep
    bmesh.ops.delete(bm,geom=gone,context='FACES')
    for mat,vs in pending:
        f=bm.faces.new([bm.verts.new(inv@p) for p in vs]);f.material_index=mat
    bm.to_mesh(obj.data);bm.free();obj.data.update()

WALL='#eee6d5';COVE='#a9bdba';BASE='#566662';WOOD='#aa6440';TRIM='#673b2b'
BLUE='#1c5263';BLUE2='#397789';GILT='#e8cfa0';ALU='#cdd4d1'
class Wall:
    """u 右向、v 外向，对墙面正视。"""
    def __init__(self,x,y,angle):
        self.x=x;self.y=y;self.a=angle;self.c=cos(angle);self.s=sin(angle)
    def p(self,u,v,z):return self.x+self.c*u+self.s*v,self.y+self.s*u-self.c*v,z
    def b(self,u,v,z,w,d,h,m):box(*self.p(u,v,z),w,d,h,m,self.a)
    def t(self,t,u,v,z,size,m='white'):
        o=label(t,*self.p(u,v,z),size,m,self.a,font='simhei.ttf',extrude=.003)
        o.data.bevel_depth=0;o.data.resolution_u=1
    def rail(self,u,v,z,u2,v2,z2,r=.017,m='steel'):
        beam(self.p(u,v,z),self.p(u2,v2,z2),r,m,8)

def steps(f,L):
    # 落脚平台、二级磨面石踏步；每一步只用一个真实标高。
    L=min(2.997,L-.3)
    B=f.b
    B(0,.285,.34,L+.42,.57,.52,'stone')
    B(0,.735,.284,L+.54,.33,.332,'concrete')
    B(0,1.075,.207,L+.66,.35,.206,'stone')
def flooring(x0,x1,y0,y1,ds,name):
    group(name+' · 室内地坪与门口踏步')
    box((x0+x1)*.5,(y0+y1)*.5,.353,x1-x0,y1-y0,.494,'#cecabe')
    for side in (-1,1):box((x0+x1)/2,(y0+y1)*.5+side*((y1-y0)*.5-.41),.603,x1-x0,.056,.009,BASE)
    for f,L in ds:steps(f,L)
    ob=flush();ob['nav']='steps'
def entrance(f,width,opening,word):
    B=f.b;h=opening*.5;w=width*.5
    # 门楣、退台门套、边窗及上亮。
    B(0,-.126,3.965,width,.30,.485,'brick')
    B(0,.046,3.98,width+.031,.153,.173,'cream')
    B(0,-.297,3.815,width-.032,.073,.412,WALL)
    B(0,-.125,3.464,width-.43,.046,.533,'glass1')
    for z in (3.189,3.723):B(0,-.109,z,width-.35,.147,.079,ALU)
    B(0,-.125,3.456,.071,.12,.468,'steel')
    for s in (-1,1):
        B(s*(w-.122),-.111,2.00,.244,.394,3.918,'brick')
        B(s*(w-.118),-.115,.41,.271,.408,.398,'stone')
        B(s*(h+.044),-.126,2.166,.088,.174,3.168,'frame')
        b=w-.244-h-.088;u=s*(w-.244-b*.5)
        if b>.012:
            B(u,-.114,.683,b,.295,1.148,'brick')
            B(u,-.125,1.256,b+.035,.36,.088,'sill')
            B(u,-.144,2.231,b,.039,1.872,'glass1')
            B(u,-.135,2.59,b,.122,.063,ALU)
            B(s*(w-.265),-.135,2.443,.065,.117,2.496,'frame')
            if b>.95:B(u,-.132,2.447,.054,.115,2.483,'frame')
        # 两扇向外开启 98 度，锁边和拉手位于净通道以外。
        xx,yy,_=f.p(s*h,-.092,0)
        leaf=Wall(xx,yy,f.a+s*1.703)
        D=leaf.b
        D(-s*h*.5,0,1.87,h,.039,2.36,'glass1')
        for z,ht in ((.718,.181),(1.751,.098),(3.065,.133)):
            D(-s*h*.5,0,z,h+.015,.081,ht,'steel')
        for c in (0,.97):D(-s*h*c,0,1.878,.072,.098,2.508,ALU)
        D(-s*h*.5,0,1.817,h,.054,.049,'red')
        for q in (-1,1):
            leaf.rail(-s*(h-.158),q*.096,1.324,-s*(h-.158),q*.096,2.003,.021,ALU)
            for z in (1.422,1.915):D(-s*(h-.158),q*.067,z,.033,.073,.039,'steel')
    # 柱上防雨檐、楣牌、内侧疏散指示灯。
    B(0,.383,3.816,width-.043,1.04,.092,'steel')
    B(0,.407,3.873,width-.022,1.062,.035,ALU)
    B(0,-.035,3.478,1.83,.077,.404,BLUE);f.t(word,0,.021,3.478,.237)
    B(0,-.36,3.507,.78,.12,.268,'#167d5d')
    xx,yy,_=f.p(0,-.43,0);Wall(xx,yy,f.a+pi).t('出口',0,.006,3.508,.177,'lamp')
    for x in (-.84,.84):B(x,.527,3.762,.443,.17,.025,'lamp')

def lining(f,L):
    b=f.b
    b(0,-.13,2.27,L,.26,3.746,WALL)
    b(0,.012,1.163,L,.033,1.132,COVE)
    b(0,.024,.696,L,.071,.198,BASE)
    b(0,.018,1.747,L,.05,.043,'#748987')
    b(0,.026,3.873,L,.073,.098,'cream')

def glazed(f,u,width):
    b=f.b
    b(u,.054,2.477,width,.041,1.237,'glass2')
    b(u,.074,1.827,width+.14,.16,.074,'sill')
    for i in range(5):b(u+width*(.25*i-.5),.092,2.473,.043,.054,1.255,ALU)
    for z in (1.893,2.776,3.084):b(u,.099,z,width+.03,.064,.052,ALU)

def classroom(f,title,number):
    b=f.b
    b(0,.046,1.982,1.528,.122,2.79,TRIM)
    b(0,.108,1.81,1.354,.054,2.374,'#4a302b')
    b(0,.143,1.808,1.264,.049,2.322,WOOD)
    b(0,.156,3.156,1.341,.022,.29,'glass2')
    b(0,.167,3.156,.051,.021,.286,'#dcc4a2')
    b(0,.168,2.37,.817,.042,.826,'#e6c895')
    b(0,.187,2.372,.734,.029,.741,'glass')
    b(0,.184,2.404,.051,.04,.752,'#d3b58a')
    for j in range(2):
        u=(j-.5)*.513
        b(u,.165,1.351,.457,.027,.848,'#8b4b2d')
        b(u,.177,1.351,.393,.025,.778,'#b87347')
    b(0,.183,.755,1.25,.038,.15,'steel')
    b(-.526,.189,1.615,.093,.047,.245,ALU)
    b(-.526,.243,1.65,.041,.083,.048,'steel')
    b(-.455,.286,1.65,.186,.035,.036,ALU)
    for z in (.947,2.45,2.79):b(.656,.189,z,.026,.049,.102,'brass')
    b(0,.084,3.593,1.64,.109,.365,BLUE)
    b(0,.144,3.436,1.61,.016,.024,GILT)
    f.t(title+'教室',0,.159,3.599,.212)
    b(-1.115,.058,2.376,.512,.08,.283,BLUE2)
    f.t(number,-1.115,.11,2.38,.203)
    for u in (-.21,.21):b(-1.115+u,.103,2.375,.018,.014,.018,ALU)

def board(f,L=2.76):
    B=f.b
    B(0,.086,2.251,L,.124,1.232,ALU)
    B(0,.149,2.25,L-.09,.031,1.12,'#326960')
    B(0,.173,2.701,L-.111,.016,.08,'#bb5134')
    for i in range(4):
        u=L*(i-1.5)*.217
        B(u,.19,2.214,.397,.024,.618,('white','#eedfc4','#efefda','#e3ddd5')[i])
        B(u,.211,2.454,.279,.022,.036,BLUE)
        B(u,.213,2.524,.041,.026,.031,'red')
        for j in range(5):B(u-.014*(j%2),.209,2.347-.074*j,.303-.03*(j%2),.015,.012,'#829491')
def ceiling(x,y,L,W):
    box(x,y,4.058,L,W,.20,'white')
    n=max(2,round(L/3.25))
    for j in range(n):
        xx=x+L*((j+.5)/n-.5)
        if j:box(xx-.5*L/n,y,3.878,.184,W-.04,.206,'cream')
        box(xx,y,3.883,1.289,.412,.16,ALU)
        for dy in (-.079,.079):box(xx,y+dy,3.791,1.176,.12,.039,'lamp')
        # Blender 物理灯独立于 WebGL 网格，灯面低于灯管；用有限衰减半径控制室外溢光。
        light=bpy.data.lights.new('连廊 · 吸顶灯','AREA')
        light.shape='RECTANGLE';light.size=1.09;light.size_y=.28
        light.energy=48;light.color=(1,.959,.877)
        light.use_custom_distance=True;light.cutoff_distance=5.8
        obj=bpy.data.objects.new('连廊 · 吸顶灯',light)
        obj.location=xx,y,3.755;layer('32 · 首层连廊与教室门').objects.link(obj)
    for s in (-1,1):
        box(x,y+s*(W*.5-.34),3.935,L,.05,.074,'#c5bfb2')



def school(index,west,east,y,title):
    x0=west-S(30.2);x1=east+3.30;m=(west+east)/2;cw=east-west
    a=bpy.data.objects['南区 · 0%d｜广场教学楼 %s'%(index,'西中'[index-1])]
    b=bpy.data.objects['南区 · 0%d｜广场教学楼 %s'%(index+1,'中东'[index-1])]
    for ob in (a,b):carve(ob,x0-.49,x1+.135,y-1.819,y+1.819)
    name=title+' · 教学楼首层连廊'
    doors=[(Wall(m,y-1.97,0),cw),(Wall(m,y+1.97,pi),cw),(Wall(x0,y,-pi*.5),3.94)]
    flooring(x0,x1,y-1.97,y+1.97,doors,name)
    group(name+' · 外墙与敞门')
    for f,w in doors:entrance(f,w,2.19,title+'连廊')
    group(name+' · 内装与灯具')
    ceiling((x0+x1)*.5,y,x1-x0,3.967)
    for u,v in ((x0+.21,west+.096),(east-.096,x1+.1)):
        for s in (-1,1):
            f=Wall((u+v)*.5,y+s*1.708,pi if s<0 else 0)
            lining(f,v-u)
    lining(Wall(x1,y,-pi*.5),3.584)
    board(Wall(x1,y,-pi*.5))
    board(Wall(west-3.942,y+1.708,0))
    for d in (2.08,5.417):
        glazed(Wall(x0+d,y+1.708,0),0,2.832)
        glazed(Wall(x0+d,y-1.708,pi),0,2.832)
    if index==1:
        board(Wall(east+1.61,y+1.708,0),2.43)
    group(name+' · 教室门与门牌')
    classroom(Wall((-57.10,-2.1)[index-1],y-1.708,pi),title,'101')
    if index==2:classroom(Wall(7.,y-1.708,pi),'东楼','101')
    else:glazed(Wall(east+1.635,y-1.708,pi),0,2.5)

def deyuandoor(f,title):
    b=f.b
    b(0,.091,1.931,2.437,.125,2.692,'#56564c')
    for s in (-1,1):
        u=s*.571
        b(u,.166,1.90,1.12,.068,2.509,'#9e5b37')
        b(u,.196,2.394,.81,.042,1.142,'#d3b28c')
        b(u,.22,2.394,.748,.021,1.074,'glass2')
        b(u,.224,.797,1.103,.065,.223,'steel')
        b(s*.155,.273,1.724,.039,.054,.574,ALU)
        for z in (1.507,1.963):b(s*.155,.229,z,.062,.139,.05,'steel')
    b(0,.144,3.474,1.259,.095,.321,BLUE)
    f.t(title,0,.209,3.48,.23)

def deyuan():
    old=bpy.data.objects.get('德源楼 · 东侧一层连廊')
    if old:bpy.data.objects.remove(old,do_unlink=True)
    a,b=10.81,16.83;m=(a+b)/2;y=159.94;d=6.252
    ds=[(Wall(a,y,-pi*.5),d),(Wall(b,y,pi*.5),d)]
    name='德源楼 · 东侧一层连廊'
    flooring(a,b,y-d*.5,y+d*.5,ds,name)
    group(name+' · 窗墙、双门与压顶')
    for f,w in ds:entrance(f,w,2.39,'德源楼')
    box(m,y,4.186,6.68,6.31,.171,'sill')
    box(m,y,4.291,6.512,6.289,.089,'roof')
    for xx in (a,b):box(xx,y,4.349,.38,6.296,.175,'cream')
    ceiling(m,y,b-a,d)
    for s in (-1,1):
        f=Wall(m,y+s*2.646,pi if s<0 else 0)
        lining(f,5.889);deyuandoor(f,'南 楼' if s<0 else '北 楼')
        for u in (-1.988,1.988):glazed(f,u,1.147)
    for x in (11.449,16.192):
        for yy in (157.631,162.248):
            cyl(x,yy,.819,.199,.434,'#a04d39',12,.267)
            cyl(x,yy,1.038,.269,.079,'#c16952',12)
            cyl(x,yy,1.08,.221,.018,'soil',12)
            for j in range(9):
                t=j*2.4
                q=(x+.316*cos(t),yy+.316*sin(t),1.42+.193*sin(t*4))
                beam((x,yy,1.037),q,.009,'#476332',6)
                sphere(*q,.092,.073,.178,'#537845' if j%2 else '#799744',6)
            sphere(x,yy,1.649,.117,.123,.206,'#48643c',7)
zone('32 · 首层连廊与教室门')
# 收短中楼东门向巷道内过深的原平台。保留原阶高和 .33m 踏步深，平台净深 .40m。
mid=bpy.data.objects['南区 · 02｜广场教学楼 中']
nose=X(705)
for vertex in mid.data.vertices:
    x,y,z=mid.matrix_world@vertex.co
    if 69.58<y<73.15 and .068<z<.60 and any(abs(x-nose-t)<.002 for t in (2.14,1.81,1.48,1.15)):
        vertex.co.x-=.745
mid.data.update()
school(1,X(562),X(574),Y(1468),'西楼')
school(2,X(705),X(714),Y(1436),'中楼')
deyuan()
flush();bake_labels()
