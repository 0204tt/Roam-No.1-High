"""Rebuild on V4: keep existing structural openings for the first row; replace their lining.
Brass-edged doors retain the original 101 positions. Coordinates in metres.
"""
from core import *
import north
from math import *
for o in list(layer('32 · 首层连廊与教室门').objects):
    bpy.data.objects.remove(o,do_unlink=True)
zone('32 · 首层连廊与教室门')
for n,colr,rough in [('hallStone','#b5ada6',.25),('hallCeiling','#eee6dc',.8),('clearHall','#cddede',.16)]:
    palette[n]=colr
    b=material(n).node_tree.nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value=rough
    if n=='clearHall':
        b.inputs['Transmission Weight'].default_value=.89
        b.inputs['IOR'].default_value=1.45
        b.inputs['Alpha'].default_value=.21
        try:material(n).surface_render_method='DITHERED'
        except:pass
panes=[]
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
    box((x0+x1)*.5,(y0+y1)*.5,.353,x1-x0,y1-y0,.494,'hallStone')

    for f,L in ds:steps(f,L)
    ob=flush();ob['nav']='steps'
def entrance(f,width,opening,word):
    B=f.b;h=opening*.5;w=width*.5
    # 门楣、退台门套、边窗及上亮。
    B(0,-.126,3.965,width,.30,.485,'brick')
    B(0,.046,3.98,width+.031,.153,.173,'cream')
    B(0,-.297,3.815,width-.032,.073,.412,WALL)
    panes.append((f,0,-.125,3.464,width-.43,.531))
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
            panes.append((f,u,-.144,2.231,b,1.872))
            B(u,-.14,1.827,b,.035,.091,'#b8242c')
            B(u,-.135,2.59,b,.122,.063,ALU)
            B(s*(w-.265),-.135,2.443,.065,.117,2.496,'frame')
            if b>.95:B(u,-.132,2.447,.054,.115,2.483,'frame')
        # 两扇向外开启 98 度，锁边和拉手位于净通道以外。
        xx,yy,_=f.p(s*h,-.092,0)
        leaf=Wall(xx,yy,f.a+s*1.703)
        D=leaf.b
        panes.append((leaf,-s*h*.5,0,2.125,h-.063,1.811))
        D(-s*h*.5,0,.941,h,.057,.577,'#9e958a')
        for j in range(1,16): D(-s*h*j/16,0,.956,.015,.063,.484,'#827c72')
        for z,ht in ((.718,.181),(1.229,.068),(3.065,.133)):
            D(-s*h*.5,0,z,h+.015,.081,ht,'steel')
        for c in (0,.97):D(-s*h*c,0,1.878,.072,.098,2.508,ALU)
        D(-s*h*.5,0,1.817,h,.035,.103,'#c22527')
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

def school(index,west,east,y,title):
    x0=west-S(30.2);x1=east+3.30;m=(west+east)/2;cw=east-west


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
    displays(west-3.24,y+1.335,3)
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


def lining(f,L):
    b=f.b
    b(0,-.13,2.245,L,.26,3.747,WALL)
    b(0,.012,.676,L,.046,.165,'#795d53')
    b(0,.005,3.821,L,.076,.115,'#faf4e7')
    b(0,.036,.764,L,.024,.022,'#b89a8b')

def board(f,L=2.7):
    B=f.b
    B(0,.066,2.225,L,.117,1.313,'#645049')
    B(0,.133,2.225,L-.075,.022,1.243,'#f1e0c2')
    B(0,.154,2.688,L-.12,.024,.242,'#9b3038')
    f.t('校 园 资 讯',0,.179,2.695,.157,'#fff3de')
    for i in range(4):
        u=L*(i-1.5)*.224
        B(u,.176,2.075,L*.189,.022,.849,'#fffaee')
        B(u,.196,2.36,L*.147,.014,.092,('#d8af76','#bf5954')[i%2])
        for j in range(8): B(u-.015*(j%2),.193,2.228-.072*j,L*.152-.041*(j%2),.014,.014,'#837570')

def displays(x,y,count):
    # Inclined placards, each with a kickstand, foot rails and separate print layer.
    for j in range(count):
        xx=x+(j-(count-1)*.5)*1.12
        c=['#853341','#b63936','#363b4a','#b37943'][j%4]
        def p(u,h,offset=0):return xx+u,y+.335*(h-.96)-offset,.60+h
        def sheet(u,h,w,d,colr,o):
            face([p(u+a*w,h+b*d,o) for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],colr)
        for s in (-.486,.486):
            for a,b in [((xx+s,y-.31,.642),p(s,1.565)),(p(s,1.272),(xx+s,y+.301,.645)),((xx+s,y-.316,.637),(xx+s,y+.309,.637))]:
                beam(a,b,.022,'steel',8)
            for v in (-.302,.291):cyl(xx+s,y+v,.619,.036,.032,BASE,8)
        for h in (.371,1.568):beam(p(-.506,h),p(.506,h),.024,ALU)
        beam((xx-.486,y+.295,.685),(xx+.486,y+.295,.685),.019,'steel')
        sheet(0,.961,.965,1.157,'#f7e6c6' if j==0 else '#fff7ef',.003)
        sheet(0,1.405,.924,.205,c,.016)
        sheet(0,.475,.938,.116,c,.017)
        for i in range(5):
            sheet((i-2)*.107,1.396,.068,.078,'#ffefe1',.022)
        if j==0:
            for i in range(3):
                sheet(-.297+i*.30,.905,.261,.608,'#f0cf9c',.022)
                sheet(-.297+i*.30,1.094,.217,.162,'#b45a3e',.028)
                for k in range(6): sheet(-.297+i*.30,.97-.047*k,.19,.013,'#613e35',.026)
        else:
            for i in range(6):
                for k in range(4):
                    shade=['#ba6360','#bd8e7f','#9a4754','#723d44','#876c64','#c98069'][(i+2*k+j)%6]
                    sheet((i-2.5)*.147,1.169-k*.174,.119,.118,shade,.024)
                    sheet((i-2.5)*.147,1.091-k*.174,.094,.016,'#61433e',.022)

def ceiling(x,y,L,W):
    nx,ny=round(L/.608),round(W/.608)
    box(x,y,4.014,L,W,.219,'hallCeiling')
    for i in range(nx+1):
        box(x+(i/nx-.5)*L,y,3.898,.016,W,.014,'#514740')
    for j in range(ny+1):
        box(x,y+(j/ny-.5)*W,3.896,L,.016,.014,'#514740')
    for i in range(5,nx,10):
        box(x+(i/nx-.5)*L,y,3.799,.254,W,.271,'#eee5da')
    for i in range(2,nx,5):
        xx=x+((i+.5)/nx-.5)*L
        for j in ([2,ny-3] if ny>8 else [ny//2]):
            yy=y+((j+.5)/ny-.5)*W
            cyl(xx,yy,3.862,.211,.061,'#99928c',24)
            cyl(xx,yy,3.828,.193,.047,'white',24)
            sphere(xx,yy,3.808,.184,.184,.068,'lamp',16)
            light=bpy.data.lights.new('连廊 · 吸顶灯','AREA')
            light.shape='DISK';light.size=.46;light.energy=42
            light.color=(1,.95,.88);light.use_custom_distance=True;light.cutoff_distance=5
            lamp=bpy.data.objects.new('连廊 · 吸顶灯',light)
            lamp.location=xx,yy,3.722;layer('32 · 首层连廊与教室门').objects.link(lamp)
    for i in range(4,nx,10):
        xx=x+((i+.5)/nx-.5)*L
        cyl(xx,y-.42,3.835,.064,.117,'white',12)
        cyl(xx,y-.42,3.783,.05,.025,'#786c62',12)

def chair(x,y,angle):
    f=Wall(x,y,angle)
    wood='#995c31';gold='#c48b51';light='#d99e68'
    cyl(x,y,1.04,.239,.07,wood,24)
    cyl(x,y,1.083,.222,.037,light,24)
    for i in (-1,1):
        for j in (-1,1):f.rail(i*.18,j*.172,.611,i*.133,j*.129,1.043,.019,wood)
        f.rail(i*.166,-.151,.813,i*.166,.151,.813,.012,gold)
        f.rail(i*.232,.145,1.047,i*.232,.135,1.266,.017,gold)
        f.rail(i*.232,.136,1.266,i*.22,-.068,1.333,.019,gold)
    for j in range(16):
        def q(k,h):
            a=k/16*pi
            return f.p(.229*cos(a),-.066-.185*sin(a),1.076+h*(.255+.208*sin(a)))
        for h in (.35,.46,.84,1):beam(q(j,h),q(j+1,h),.017 if h==1 else .009,gold,6)
        beam(q(j,0),q(j,1),.012 if j in [0,15] else .0085,wood if j%2 else light,6)

def coffee():
    group('德源楼 · 咖啡角与藤椅')
    # Walnut counter turns a rounded corner, inset on the south side of the passage.
    dark='#432a25';wood='#623a2e';cane='#b7835c';hi='#ddbd91'
    pl=[(10.89,157.07),(15.986,157.07),(15.986,157.926)]
    pl+=[(14.80+1.186*cos(i*pi/32),157.926+1.186*sin(i*pi/32)) for i in range(1,17)]
    pl.append((10.89,159.112))
    poly(pl,.601,.014,'#674939')
    for a,b in zip(pl[2:],pl[3:]):beam((*a,.617),(*b,.617),.012,hi)
    box(12.504,157.405,2.233,3.125,.72,3.256,dark)
    for i in range(5):
        x=11.28+i*.604
        box(x,157.772,2.316,.574,.045,2.974,wood)
        box(x,157.817,2.518,.544,.046,1.073,'#281d19')
        for k in range(2):
            z=2.02+k*.476
            box(x,157.924,z,.559,.211,.043,cane)
            for j in range(3):
                u=x+(j-1)*.151
                cyl(u,157.935,z+.119,.057,.194,[hi,'#965438','#73817a'][j],10)
                cyl(u,157.935,z+.221,.061,.022,dark,10)
    # service ledge with tongue-and-groove skirt
    path=[(10.99,158.602),(13.38,158.602)]
    path.extend([(13.38+.466*sin(i*pi/16),158.136+.466*cos(i*pi/16)) for i in range(1,9)])
    path.append((13.846,157.63))
    for a,b in zip(path,path[1:]):
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        length=dist(a,b);t=atan2(b[1]-a[1],b[0]-a[0])
        for z,h,th,m in [(1.096,.941,.166,wood),(.688,.136,.217,dark),(1.573,.113,.399,dark),(1.646,.035,.41,hi),(3.348,.487,.211,dark),(3.071,.071,.231,cane)]:
            box(*mid,z,length+.041,th,h,m,t)
        for j in range(ceil(length/.104)):
            u=j/ceil(length/.104)
            box(a[0]*(1-u)+b[0]*u,a[1]*(1-u)+b[1]*u,1.14,.019,.187,.727,dark,t)
    for x,y in [(11.02,158.61),(12.042,158.61),(13.383,158.61),(13.85,158.13)]:
        box(x,y,2.364,.069,.064,1.49,wood)
        box(x,y,2.981,.088,.088,.078,cane)
    sign=Wall(12.18,158.738,pi)
    sign.t('咖  啡',0,.014,3.373,.205,hi)
    sign.t('C O F F E E',0,.015,3.197,.075,hi)
    box(11.521,158.255,1.887,.526,.412,.592,'steel')
    box(11.521,158.473,1.826,.368,.03,.285,'#211d1b')
    for x in (11.422,11.608,12.875):
        cyl(x,158.665,1.724,.053,.122,'cream',16,.069)
        cyl(x,158.665,1.788,.055,.008,dark,16)
    x,y=14.85,158.247
    cyl(x,y,.652,.249,.067,wood,24);cyl(x,y,.992,.048,.712,dark,12)
    cyl(x,y,1.329,.399,.066,wood,32);cyl(x,y,1.367,.383,.017,cane,32)
    for j in range(2):
        cx=x+.16*(-1)**j
        cyl(cx,y,1.387,.088,.019,'cream',16)
        cyl(cx,y,1.443,.045,.095,'white',16,.062)
        cyl(cx,y,1.491,.054,.004,dark,16)
    for a in (0,1.92,3.79):
        chair(x+.681*cos(a),y+.681*sin(a),a-pi/2)


def deyuan():
    # Align the link with the outermost brick return. North block is 2 grid
    # units narrower; a short brick pier closes the remaining offset.
    a,b=X(721),X(760)
    y0,y1=Y(1228.3),Y(1211)
    m,y,d=(a+b)/2,(y0+y1)/2,y1-y0
    ds=[(Wall(a,y,-pi*.5),d),(Wall(b,y,pi*.5),d)]
    name='德源楼 · 东侧一层连廊'
    flooring(a,b,y0,y1,ds,name)
    group(name+' · 门窗、双门与压顶')
    for f,w in ds:entrance(f,w,2.49,'德源楼')
    box(b-.382,y1+.193,2.226,.764,.416,3.987,'brick')
    box(b-.382,y1+.194,.337,.84,.465,.522,'stone')
    box(m,y,4.186,b-a+.26,d+.082,.171,'sill')
    box(m,y,4.291,b-a+.15,d+.033,.089,'roof')
    for xx in (a,b):box(xx,y,4.349,.38,d+.076,.175,'cream')
    ceiling(m,y,b-a,d)
    for s in (-1,1):
        yy=y+s*2.73
        f=Wall(m,yy,pi if s<0 else 0)
        lining(f,b-a-.215)
        deyuandoor(Wall(17.861,yy,f.a),'南 楼' if s<0 else '北 楼')
        for xx in (10.868,16.346,19.295,22.343):
            box(xx,yy-s*.136,2.218,.361,.279,3.244,'#f4ebe0')
            box(xx,yy-s*.164,.672,.387,.277,.135,'#825f54')
        for xx in (9.595,20.839):glazed(Wall(xx,yy,f.a),0,2.40)
    displays(14.12,162.025,3)
    board(Wall(14.158,162.442,0),2.993)
    coffee()

def seal():
    # Recreate the missing ground storey under the two upper floors, using
    # the same window module and sills, without duplicating the roof.
    group('德源楼 · 南楼首层补砌与窗楣')
    cx,cy,w,d=north._site(661,1228,686,1265)
    block(cx,cy,.068,w+.11,d+.092,.401,'stone')
    box(cx,cy,.438,w+.142,d+.119,.074,'sill')
    block(cx,cy,.47,w-.6,d-.6,3.536,'dark')
    for i,f in enumerate(north._walls(cx,cy,w,d)):
        if i%2:
            f.fill(-d/2+.312,d/2-.312,.47,4.058)
        else:
            f.facade(1,4,3.49,'tower',None,.47,3.96,i,False,False,0.)
    flush()['nav']='solid'

school(1,X(562),X(574),Y(1468),'西楼')
school(2,X(705),X(714),Y(1436),'中楼')
deyuan()
# Single-sided glass kept separate: transparency only on this batch.
group('三处连廊 · 透光玻璃')
for f,u,v,z,w,h in panes:
    face([f.p(u+i*w,v,z+j*h) for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],'clearHall')
flush()
seal()
