"""平度一中 / 北区外观。米制，IMG_5460 WEBP 像素只用于确定平面。

5452/53/54/55 互校塔楼正立面，241B 控制高塔玻璃、窗楣及西墙；
5443、5446 分别提供前排的东、北向构造，5444 为东北老校舍。
隐蔽的北向细部、设备及楼间附房为估计；不推断室内平面。
"""
from core import *
from math import sin, cos, pi, atan2, sqrt, hypot
from random import Random

_rng = Random(1958)
_F = .47                       # 室内地坪
_H = 3.6                       # 公寓层高估计
_WIN = ('glass', 'glass', 'glass', 'glass', 'glass1', 'glass2', 'glass2', 'curtain')


def _site(u1, v1, u2, v2):
    return X((u1+u2)*.5), Y((v1+v2)*.5), S(u2-u1), S(v2-v1)


class Wall:
    """局部立面坐标：u 沿立面，t 为外法向，z 相对地面。"""
    def __init__(self, x, y, span, side):
        self.x, self.y, self.span = x, y, span
        self.i, self.j = ((1, 0), (0, 1), (-1, 0), (0, -1))[side]
        self.rot = pi/2*side
    def pos(self, u, t, z):
        return (self.x+u*self.i+t*self.j, self.y+u*self.j-t*self.i, z)
    def b(self, u, t, z, w, d, h, m):
        box(*self.pos(u,t,z), w,d,h,m,self.rot)
    def fill(self, u0, u1, z0, z1, mat='brick'):
        if u1-u0>.001 and z1-z0>.001:
            self.b((u0+u1)/2,-.166,(z0+z1)/2,u1-u0,.332,z1-z0,mat)
    def door(self, u, z, w, h):
        b=self.b
        self.pane(u,z,w,h,2 if w<2.3 else 4,'glass2','steel',t=-.1)
        for side in (-1,1):
            b(u+.105*side,.015,z+1.03,.03,.052,.74,'frame')
            b(u+side*(w*.5+.08),.018,z+h*.5,.135,.11,h+.1,'sill')
        b(u,.003,z+1.3,w,.034,.046,'red')
        b(u,.88,z+h+.19,w+1.06,1.84,.117,'steel')
        b(u,.91,z+h+.27,w+1.1,1.86,.054,'sill')
        for k in (-.39,0,.39):
            b(u+w*k,.81,z+h+.09,.069,1.72,.088,'steel')
            if k:
                beam(self.pos(u+k*w,.01,z+h+.76),self.pos(u+k*w,1.62,z+h+.3),.022,'steel')
        for i in range(3):
            depth=2.02-i*.34
            b(u,depth*.5,z-.078-i*(-.13)-.26,w+1.34-.09*i,depth,.145,'stone')
    def pane(self,u,z,w,h,n=2,glass=None,frame='frame',t=-.157):
        b=self.b
        g=glass or _rng.choice(_WIN)
        b(u,t-.012,z+h/2,w,.048,h,g)
        # 半拉窗帘、阴影各异的上悬小窗，避免统一反射。
        if glass is None and g!='curtain':
            r=_rng.random()
            if r<.22:
                q=w*_rng.uniform(.1,.4)
                b(u+_rng.choice((-1,1))*(w-q)/2,t+.016,z+h*.39,q,.015,h*.74,'curtain')
            if .21<r<.41:
                b(u,t+.027,z+.87*h,w-.04,.02,.214*h,'glass2')
        for i in range(n+1):
            b(u+(i/n-.5)*w,t+.042,z+h*.5,.072 if i in (0,n) else .056,.096,h+.031,frame)
        for j in (0,.752,1):
            b(u,t+.046,z+h*j,w+.04,.095,.062,frame)
        b(u,-.043,z-.042,w+.082,.194,.065,'sill')
    def unit(self,u,z):
        b=self.b
        b(u,.237,z,.84,.36,.568,'sill')
        b(u-.115,.42,z,.49,.023,.482,'steel')
        beam(self.pos(u-.115,.433,z),self.pos(u-.115,.459,z),.207,'dark',12)
        for j in range(5):
            b(u-.115,.462,z+.076*(j-2),.46,.018,.022,'sill')
        b(u+.262,.425,z+.135,.129,.018,.039,'red')
        for j in (-1,1):
            b(u+j*.28,.22,z-.315,.05,.484,.055,'steel')
    def pipe(self,u,z0,z1):
        x,y,_=self.pos(u,.081,0)
        cyl(x,y,(z0+z1)/2,.062,z1-z0,'#864938',8)
        for i in range(int((z1-z0)/3.6)):
            cyl(x,y,z0+.55+i*3.6,.076,.063,'steel',8)
        beam(self.pos(u,.08,z0),self.pos(u,.25,z0-.17),.064,'dark')
    def facade(self, floors, bays, step, style, door, lower, top, side, wing, units, fan):
        b=self.b
        half=self.span/2
        is_end=side in (1,3)
        body='brick'
        # 两端山墙少窗；集热器一侧公寓楼的白墙转角，见 5444、5450。
        bright=style=='res' and is_end and wing
        if bright: body='cream'
        if not bays:
            self.fill(-half,half,lower,top,body)
            return
        paired=style=='tower' and not is_end
        margin=.19 if paired else .54
        pitch=(self.span-2*margin)/bays
        if paired:
            xo=[(i+.5-bays/2)*pitch+(.074 if not i%2 else -.074)*pitch for i in range(bays)]
        elif is_end and bays==1:
            xo=[self.span*(.24 if side==3 else .117)]
        else:
            xo=[(i+.5-bays/2)*pitch for i in range(bays)]
        regular=1.42 if style=='tower' else (1.72 if style=='res' else 2.29)
        if bright: regular=min(pitch*.77,2.38)
        if is_end and bays==1: regular=1.84
        ww=min(regular,pitch*(.67 if paired else .77))
        if not is_end and style=='tower':
            for off in (-half+.12,half-.12):
                b(off,.017,(top+lower)*.5,.19,.073,top-lower,'brick')
        if not is_end and bays>=5 and style!='plain':
            self.pipe(-half+.324,max(.51,lower+.18),top+.016)
            self.pipe(half-.324,max(.51,lower+.18),top+.016)
        for f in range(floors):
            z=lower+f*step
            l=-half
            strip=paired and f==0 and lower<1
            arr=[((xo[i]+xo[i+1])*.5,pitch*1.268) for i in range(0,bays-1,2)] if strip else [(x,ww) for x in xo]
            for i,(u,w) in enumerate(arr):
                entry=f==0 and i==door and lower<1
                if entry and not strip: w=min(2.29,pitch*.76)
                z0=z if entry else z+(.67 if strip else .904)
                z1=z+step-(.81 if not entry else .67)
                a,b1=u-w/2,u+w/2
                self.fill(l,a,z,z+step,body)
                self.fill(a,b1,z,z0,body)
                self.fill(a,b1,z1,z+step,body)
                l=b1
                if entry:
                    self.door(u,z0,w,z1-z0)
                else:
                    self.pane(u,z0,w,z1-z0,4 if strip else (3 if w>2.15 else 2))
                    if style=='tower' and (f>0 or lower>1):
                        b(u,.004,z0-.586,w-.035,.041,.552,'sill')
                    if strip:
                        b(u,.143,z1+.32,w+.24,.4,.56,'cream')
                        b(u,.167,z1+.046,w+.31,.47,.067,'steel')
                        for k in (-1,1):
                            b(u+k*(w/2+.21),.017,z0+1.01,.275,.09,.162,'cream')
                    if style=='res' and f==floors-1 and not is_end and i in (1,2,bays-3,bays-2):
                        for t in (-1,1):
                            b(u+t*(pitch+w)/4,.013,z+step*.5,(pitch-w)/2,.065,step,'cream')
                        b(u,.013,z+.451,w,.066,.902,'cream')
                        b(u,.013,(z1+z+step)/2,w,.066,z+step-z1,'cream')
                    # 前排南墙空调外机位于每隔一至两组窗间，高楼相对稀少。
                    if units and style=='tower' and not is_end:
                        if strip and i%3==1:
                            self.unit(u+w/2+.54,z+.393)
                        elif not strip and f>0 and i%4==1 and i<bays-1 and _rng.random()<fan:
                            self.unit((u+xo[i+1])/2,z+.34)
                    if units and style=='res' and not is_end and _rng.random()<fan:
                        self.unit(u-w/2-.61,z+1.698)
            self.fill(l,half,z,z+step,body)
        self.fill(-half,half,lower+floors*step,top,body)
        if paired and bays>8:
            for i in range(1,bays-2,10):
                u=(xo[i]+xo[i+1])/2
                b(u,.033,(top+lower)*.5,.284,.101,top-lower,'brick')
                if bays>14: self.pipe(u,.58,top)
        if bright:
            for f in range(floors):
                b(0,.035,lower+step*f+.24,self.span+.27,.443,.146,'sill')
                for t in (-1,1):
                    b(t*(half-.087),.082,lower+step*(f+.5),.37,.394,step,'cream')


def _walls(x,y,w,d):
    return [Wall(x,y-d/2,w,0),Wall(x+w/2,y,d,1),
            Wall(x,y+d/2,w,2),Wall(x-w/2,y,d,3)]


def _cornice(x,y,w,d,z,orn=True):
    # 压顶、挑檐、浅色额枋、连续混凝土托齿
    for q,up,h,m in ((.072,-.275,.307,'cream'),(.451,-.064,.124,'sill'),
                     (.53,.053,.158,'cream'),(.475,.178,.118,'sill')):
        box(x,y,z+up,w+2*q,d+2*q,h,m)
    if orn:
        for side in _walls(x,y,w,d):
            count=max(1,round(side.span/.61))
            for k in range(count):
                side.b((k+.5-count*.5)*side.span/count,.195,z-.226,.176,.428,.19,'cream')
    return z+.234


def _flat(x,y,w,d,z,depth=.31):
    box(x,y,z+.033,w,d,.105,'roof')
    for f in _walls(x,y,w,d):
        f.b(0,-.085,z+depth*.5,f.span,.175,depth,'sill')
        f.b(0,-.083,z+depth+.036,f.span+.046,.247,.075,'cream')


def _building(a, n, windows, *, style='tower', entry=(None,)*4, roof_h=0,
              step=_H, z0=_F, wing=False, units=True, fan=.27, trim=True,
              cut=0, tile='tile'):
    x,y,w,d=_site(*a)
    top=z0+n*step+.19
    # 墙角搭接只留在实体内部，窗后退约 16 厘米。
    block(x,y,z0,w-.599,d-.599,top-z0,'dark')
    if z0<1:
        block(x,y,.061,w+.101,d+.102,z0-.061,'stone')
        box(x,y,z0-.032,w+.154,d+.154,.074,'sill')
    else:
        box(x,y,z0-.102,w+.116,d+.116,.212,'sill')
    ws=_walls(x,y,w,d)
    for side,f in enumerate(ws):
        # 纵墙避开前后墙的 332 mm 厚度。端头共面会在掠射光下形成黑线。
        if side in (1,3):
            f.span-=.665
        f.facade(n,windows[side],step,style,entry[side],z0,top,side,wing,units,fan)
    if roof_h:
        x1=x+S(cut)/2
        w1=w-S(cut)
        base=_cornice(x1,y,w1,d,top,orn=(style=='tower' and trim))
        hip(x1,y,base,w1+.89,d+.89,roof_h,tile)
        if cut:
            _flat(x-w/2+S(cut)/2,y,S(cut),d,top,.18)
        return x,y,w,d,base,ws
    _flat(x,y,w,d,top)
    return x,y,w,d,top,ws


def _tower():
    """三段式塔：绿玻璃竖缝、红砖卫墙、白色灯室与四坡尖顶。"""
    x,y=P(575.4,1165)
    w=7.12
    shaft=_F+8*3.96+2.8
    shoulder=shaft-7.2
    cap=shaft+7.08
    block(x,y,.068,w-.36,w-.36,cap-.068,'cream')
    block(x,y,.07,w+.055,w+.055,.35,'stone')
    for side,f in enumerate(_walls(x,y,w,w)):
        b=f.b
        # 宽两格的青绿玻璃幕墙一路延伸至首层。
        b(0,-.113,shaft/2+.18,2.18,.208,shaft-.36,'teal')
        for u in (-1.072,0,1.072):
            b(u,.009,shaft*.5+.177,.058,.093,shaft-.354,'dark')
        for k in range(29):
            b(0,.002,.433+(shaft-.494)*k/28,2.14,.092,.045,'dark')
        for s in (-1,1):
            for t0,t1,brickedge in ((.37,shoulder,1.837),(shoulder,shaft,2.899)):
                b(s*(brickedge+1.09)/2,-.067,(t1+t0)*.5,brickedge-1.09,.229,t1-t0,'brick')
                b(s*(brickedge+w*.5)/2,-.105,(t1+t0)*.5,w*.5-brickedge,.218,t1-t0,'cream')
            b(s*2.35,.011,shoulder,1.113,.091,.1,'brick')
        # 顶端框为四开间、两行深色玻璃，独立气窗。
        b(0,-.106,shaft+3.54,w,.151,7.08,'cream')
        b(0,-.006,shaft+2.39,3.472,.073,2.643,'teal')
        b(0,.006,shaft+4.59,3.483,.081,.376,'teal')
        for a in (-2,-1,0,1,2):
            b(a*.855,.049,shaft+2.37,.056,.084,2.652,'dark')
        for ht in (1.075,2.396,3.701):
            b(0,.045,shaft+ht,3.482,.087,.063,'dark')
        for s in (-1,1):
            b(s*1.962,.052,shaft+2.7,.443,.235,4.84,'cream')
        b(0,.076,shaft+.633,4.42,.291,.839,'cream')
        b(0,.099,shaft+4.064,3.481,.242,.671,'cream')
        b(0,.084,shaft+5.653,4.614,.206,1.708,'cream')
        b(0,.236,shaft+.154,5.68,.573,.225,'sill')
        for k in range(-4,5):
            b(k*.586,.145,shaft-.078,.232,.37,.301,'cream')
        if side==1:
            # 114.3 s：东侧塔身挑出屋面，带单扇平顶门。
            b(0,.061,33.572,w-.278,.122,2.563,'cream')
            b(0,.125,33.462,1.617,.116,2.21,'sill')
            b(0,.198,33.476,1.453,.053,2.084,'steel')
            b(0,.219,33.693,1.414,.032,.043,'dark')
            b(.58,.251,33.370,.113,.066,.043,'black')
            b(0,.299,34.623,2.16,.597,.097,'cream')
    z=_cornice(x,y,w,w,cap,True)
    hip(x,y,z,w+.864,w+.864,5.772,'tile')
    cyl(x,y,z+6.492,.033,1.754,'steel',10,.014)
    cyl(x,y,z+5.777,.092,.24,'steel',10,.054)


def _main():
    group('北区 01  ·  八层高楼')
    _,ym,_,dm,zm,_=_building((571,1113,723,1165),8,(24,1,24,1),step=3.96,roof_h=3.52,cut=24,
                             entry=(1,None,10,0),fan=.19)
    for u in (636,687):
        for i in range(1,12):
            slope=i/12
            ze=zm+3.52*slope
            yc=ym-(dm*.5+.445)*(1-slope)
            cyl(X(u),yc,ze+.125,.112,.362,'tileDark',8)
            cyl(X(u),yc,ze+.32,.145,.074,'sill',8)
    _building((723,1113.5,763,1164.5),6,(6,1,6,0),roof_h=2.94,
              entry=(None,None,None,None),fan=.11)
    _building((721,1166,758,1211),3,(6,1,0,1),roof_h=2.72,fan=.15)
    group('北区 02  ·  白塔与尖顶')
    _tower()
    group('北区 03  ·  公寓前翼')
    _building((518,1215,561,1250),5,(6,0,6,1),roof_h=2.62,entry=(None,None,1,0),fan=.33)
    _building((561,1229,581,1249.6),5,(3,0,3,0),fan=.38)
    _building((530,1250,581,1268),4,(8,0,0,1),entry=(1,None,None,None),fan=.74)
    _building((581,1234,661,1269),5,(12,1,12,0),roof_h=2.65,
              entry=(2,None,None,None),fan=.91)
    _building((640,1223,660.5,1234),5,(0,1,2,0),fan=.2)
    # 二三层架空连接；下方的人行通廊与前后庭院贯通。
    _building((661,1228,686,1265),2,(4,0,4,0),z0=_F+_H,fan=.82)
    for y in (Y(1230),Y(1263)):
        block(X(684.6),y,.088,.598,.598,4.115,'brick')
    *_,walls=_building((686,1228.3,760,1265.4),3,(12,1,12,0),roof_h=2.64,
                       entry=(0,None,4,None),fan=.83)
    # 东山墙立字的位置、密度参照 5443，树影下的字按可辨文字补齐。
    for i,s in enumerate(('坚持中国特色社会主义教','育发展道路，培养德智体美劳',
                          '全面发展的社会主义建设者和','接班人')):
        label(s,*walls[1].pos(-6.26+len(s)*.264,.056,6.223-i*.669),.53,'dark',pi/2)
    group('北区 04  ·  内院连屋')
    _building((559,1181,648,1206),2,(10,1,0,2),style='plain',step=4.03,entry=(3,None,None,None))
    _building((642,1165.1,713,1193),2,(7,2,0,0),style='plain',step=4.03)
    # 塔右一跨的二三层玻璃廊桥，底层通透。
    cx,cy,gw,gd=_site(585.48,1165,598,1181)
    high=_F+3*_H
    for story in (1,2,3):
        zz=_F+story*_H
        box(cx,cy,zz-.111,gw+.159,gd+.078,.231,'sill')
        if story==3:continue
        for s in (1,3):
            wall=_walls(cx,cy,gw,gd)[s]
            wall.pane(0,zz+.138,gd-.22,_H-.542,5,'glass1','steel',-.091)
            wall.b(0,-.075,zz+.061,gd,.264,.189,'concrete')
            for k in (-1,1):
                wall.b(k*(gd/2-.089),-.088,zz+_H*.5,.193,.273,_H,'cream')
    for i in (-1,1):
        block(cx+i*(gw/2-.278),cy-gd*.5+.217,.068,.472,.381,_F+_H,'brick')
    _flat(cx,cy,gw,gd,high,.194)
    _building((563,1206,626,1228.8),2,(7,2,0,1),style='plain',step=4.03)
    _building((619,1228.8,640,1234),2,(0,0,0,0),style='plain',step=4.03)
    _building((728,1211,754,1228),2,(0,1,0,1),style='tower',step=3.6)


def _solar(x,y,w,d,z,h):
    # 在向阳坡上微微抬起的分片集热器，框缘和支架为独立构件。
    rise=h/(d/2+.445)
    y0=y-d*.344
    y1=y-.031
    z0=z+(y0-y+d/2+.445)*rise+.21
    z1=z+h+.694
    span=w*.61
    n=round(span/1.671)
    for i in range(n):
        a=x+span*(i/n-.5)
        b=a+span/n-.08
        face([(a,y0,z0),(b,y0,z0),(b,y1,z1),(a,y1,z1)],'solar')
        beam((a,y0,z0),(a,y1,z1),.046,'frame',6)
        for j in (1,2,3):
            u=a+(b-a)*j/4
            beam((u,y0,z0),(u,y1,z1),.012,'steel',5)
        beam((a,y1,z+h-.08),(a,y1,z1),.046,'steel',6)
        if i%2==0:
            beam((a,y1,z+h),(a,y1-.96,z1-.628),.027,'steel',5)
    x0=x-span*.5
    x1=x+span*.5
    beam((x1,y0,z0),(x1,y1,z1),.053,'frame',6)
    for t in (0,.5,1):
        yl=y0+(y1-y0)*t
        zl=z0+(z1-z0)*t
        beam((x0,yl,zl),(x1,yl,zl),.044,'frame',6)
    beam((x0,y1+.083,z1-.043),(x1,y1+.083,z1-.043),.11,'steel',10)


def _residence():
    # 卫片由南向北，长 7 栋。近景两列白色集热板以 5450、5453 定位。
    data=(
        ((970,979,1090,1024),12,True),
        ((836,941,949,987),11,False),
        ((966,875,1083,921),11,False),
        ((997,775,1125,818),12,False),
        ((833,775,944,819),11,True),
        ((973,667,1136,714),16,False),
        ((834,671,944,715),11,False))
    for k,(r,n,solar) in enumerate(data):
        group('北区 05  ·  四层红砖公寓 / %02d'%(k+1))
        x,y,w,d,z,ws=_building(r,4,(n,5,n,5),style='res',step=3.47,
                              roof_h=3.34,wing=True,fan=.795 if k<2 else .29,
                              entry=(n//2,None,1,None))
        # 白色端廊，竖向框架，疏密变化的落地玻璃。
        for j in (1,3):
            f=ws[j]
            b=f.b
            width=d-.221
            for fl in range(4):
                low=_F+fl*3.47
                b(0,.474,low,width+.25,1.17,.168,'cream')
                b(0,.495,low+.231,width+.19,1.099,.313,'sill')
                for s in (-1,1):
                    b(s*width*.497,.59,low+1.817,.18,1.13,3.18,'cream')
                # 半通透效果由交错的深色反光格与白框营造
                for i in range(5):
                    u=(i-2)*width/5
                    if fl or i!=2:
                        b(u,1.014,low+1.659,width/5-.19,.038,2.512,_rng.choice(_WIN[:6]))
                        b(u,1.039,low+1.651,.072,.072,2.523,'frame')
                    b(u,1.033,low+2.578,width/5,.082,.063,'frame')
                    b(u,1.049,low+3.156,width/5+.002,.067,.569,'cream')
            for i in range(6):
                b((i/5-.5)*width,1.028,7.326,.192,.235,13.852,'cream')
            b(0,.466,z-.685,width+.389,1.431,.176,'cream')
        if solar:
            _solar(x,y,w,d,z,3.34)


def _canteen():
    """餐厅：前面为宽台阶与多扇钢门。入口比例取自片中 110.2 秒。"""
    group('北区 06  ·  餐厅与屋顶四坡')
    x,y,w,d=_site(599,809,770,894)
    z=.885
    top=7.04
    block(x,y,.07,w+.063,d+.078,z-.07,'stone')
    block(x,y,z,w-.6,d-.62,top-z,'dark')
    ws=_walls(x,y,w,d)
    f=ws[0]
    b=f.b
    for ff in ws[1:]:
        ff.facade(1,12 if ff.span>44 else 7,top-z,'plain',None,z,top,1,False,False,0)
    # 横向连续高侧窗
    b(0,-.128,top-.321,w,.15,.763,'glass1')
    for i in range(-23,24):
        b(i*w/46,-.051,top-.324,.056,.186,.799,'sill')
    for s in (-1,1):
        c=w*.25+6.95
        b(s*c,-.109,3.608,w*.5-13.87,.258,5.524,'brick')
        for a in range(4):
            center=s*(15.64+a*4.831)
            f.pane(center,1.43,3.58,3.336,4,'glass','steel',.045)
            b(center,.089,3.225,3.66,.117,.085,'frame')
            b(center,.188,5.321,4.692,.399,1.277,'brick')
        # 双层红砖门垛与局部凹槽
        for middle,width,depth in ((11.045,2.201,1.78),(12.614,1.048,1.562),(13.756,1.27,1.78)):
            b(s*middle,depth/2-.032,z+1.986,width,depth,3.999,'brick')
        b(s*12.288,.878,5.54,4.814,1.734,1.437,'brick')
    b(0,.804,5.538,20.357,1.876,1.437,'brick')
    b(0,.837,4.83,19.937,1.711,.075,'cream')
    b(0,.903,6.293,29.443,1.942,.116,'sill')
    for s,word in ((-1,'餐'),(1,'厅')):
        label(word,*f.pos(4.434*s,1.826,5.565),.874,'sill')
    # 通高的玻璃隔断及 6 组双扇门，门顶标示小牌。
    b(0,-.121,2.862,20.283,.152,3.991,'glass2')
    for i in range(-13,14):
        b(i*.762,.033,2.879,.058,.158,3.928,'steel')
    for j in range(6):
        b(0,.043,z+.781*j,20.026,.132,.055,'frame')
    for s in (-1,1):
        for a in (1,2,3):
            u=s*(a+.5)*1.524
            b(u,.109,3.65,.974,.089,.442,'gold')
            for j in (-1,1):
                c=u+j*.381
                b(c,.106,2.04,.745,.145,2.308,'steel')
                b(c,.191,2.12,.635,.021,1.954,'#575461')
                b(c,.207,2.154,.618,.031,.098,'red')
                b(c-.266*j,.245,2.11,.027,.054,.5,'frame')
        for up in (1.18,1.741):
            f.unit(s*9.267,up)
    for i in range(6):
        dep=2.434+(5-i)*.326
        b(0,dep/2,.146+.132*i,30.091,dep,.143,'sill')
        b(0,dep+.015,.199+.132*i,30.111,.055,.046,'stone')
    for m,offset,h,mat in ((1.46,.094,.224,'sill'),(1.697,.32,.273,'cream')):
        box(x,y,top+offset,w+m,d+m,h,mat)
    _flat(x,y,w+1.574,d+1.574,top+.41,.233)
    hip(x,y,top+.544,w-5.29,d-5.04,4.834,'tile')
    group('北区 07  ·  餐厅后勤与三个屋面小塔')
    xx,yy,ww,dd,zz,_=_building((600,764,769,809),1,(0,4,16,4),style='plain',
                             step=5.53,entry=(None,None,8,1))
    for u in (620,686,748):
        xx,yy=P(u,789)
        block(xx,yy,zz+.03,10.708,10.103,1.536,'brick')
        for fw in _walls(xx,yy,10.708,10.103):
            fw.b(0,.032,zz+.809,5.625,.062,.824,'dark')
            for j in range(6):
                fw.b(0,.082,zz+.447+j*.144,5.81,.124,.047,'steel')
        _cornice(xx,yy,10.708,10.103,zz+1.545,False)
        hip(xx,yy,zz+1.76,11.36,10.867,3.099)
    # 冷却风机与金属通风管在三个小塔的间隙可见。
    for u in (641,650,708,717):
        xx,yy=P(u,790)
        block(xx,yy,zz+.08,1.951,2.854,1.44,'steel')
        for a in (-.68,.68):
            cyl(xx,yy+a,zz+1.551,.536,.12,'dark',18)
            for j in range(-3,4):
                box(xx+j*.129,yy+a,zz+1.631,.042,.912,.048,'frame')
        box(xx,yy+2.444,zz+.638,.812,2.842,.833,'sill')
    # 西翼和有两条平行短翼的南侧餐厅。
    x,y,w,d,t,_=_building((513,805,594,873),1,(7,2,7,5),style='plain',step=6.173,
                         entry=(2,None,3,1))
    hip(x,y,t+.154,w-4.933,d-4.289,4.07)
    _building((531,873,592,908),1,(6,3,0,3),style='plain',step=5.53,entry=(1,None,None,2))
    _building((594,820,599,863),1,(0,0,0,0),style='plain',step=5.53)
    x,y,w,d,t,_=_building((548,930,616,1033),1,(6,10,6,5),style='plain',step=6.153,
                         entry=(3,4,3,None))
    hip(x-1.224,y,t+.133,w-6.62,d-3.338,3.899)
    for v in (944,986):
        _building((518,v,550,v+24),1,(3,0,3,2),style='plain',step=6.091,roof_h=1.702)
    # 北侧辅助翼，屋面高度在航拍中显著低于公寓。
    group('北区 08  ·  北侧配套建筑')
    _building((631,663,687,716),1,(5,0,5,4),style='plain',step=4.03,roof_h=3.555,entry=(2,None,None,None))
    _building((687,676,757,716.3),2,(7,2,7,0),style='plain',step=3.58,roof_h=2.785,entry=(1,None,4,None))
    _building((515,628,603,655),1,(6,2,6,2),style='plain',step=3.479,entry=(1,None,None,None))
    _building((509,681,536,711),1,(3,1,3,0),style='plain',step=3.136,entry=(1,None,None,None))
    _building((542,660,605,710),1,(5,3,4,2),style='plain',step=3.615,entry=(2,None,None,None))


def _star(f):
    """旧门楼外墙既有红色立体星徽。"""
    z=8.855
    circle=[f.pos(.652*cos(i*pi/16),.844,z+.652*sin(i*pi/16)) for i in range(32)]
    for a,b in zip(circle,circle[1:]+circle[:1]):
        beam(a,b,.029,'#793333',6)
    pts=[]
    for k in range(10):
        a=pi/2+pi*k/5
        r=.589 if k%2==0 else .222
        pts.append(f.pos(r*cos(a),.84,z+r*sin(a)))
    for i,(a,b) in enumerate(zip(pts,pts[1:]+pts[:1])):
        face([f.pos(0,.98,z),a,b],'#773335' if i%2 else '#9f4a43')


def _arch(f,ystart,yend,z0,r,spring,outer,mat):
    # 下部直边、上部浅弧的真实拱券，纵深处可透视。
    b=f.b
    for s in (-1,1):
        b(s*(outer+r)/2,(ystart+yend)/2,(z0+spring)*.5,outer-r,yend-ystart,spring-z0,mat)
        for j in range(1,9):
            b(s*(outer+r)/2,yend+.007,z0+j*(spring-z0)/9,outer-r,.02,.015,'stone')
    def p(i,y,z=0):
        t=i/20*2-1
        return f.pos(t*r,y,spring+r*.525*(1-t*t) if not z else z)
    stop=spring+.53*r+.21
    for i in range(20):
        a,b1=p(i,yend),p(i+1,yend)
        c,d=p(i+1,ystart),p(i,ystart)
        face([a,b1,p(i+1,yend,stop),p(i,yend,stop)],mat)
        face([d,c,b1,a],mat)
        face([c,d,p(i,ystart,stop),p(i+1,ystart,stop)],mat)
        beam(a,b1,.023,'stone',6)
    for s in (-1,1):
        u=s*(outer+r)/2
        f.b(u,(ystart+yend)/2,spring+(stop-spring)*.5,outer-r,yend-ystart,stop-spring,mat)


def _heritage():
    """东岸，前后两栋独立红瓦楼。参照 5444 与 66、70、74 秒。"""
    group('东岸 01  ·  旧址北楼')
    x,y,w,d=_site(1176,772,1219,825)
    block(x,y,.07,w,d,6.039,'marble')
    for i,f in enumerate(_walls(x,y,w,d)):
        for j in range(7):
            u=(j-3)*(f.span-2.079)/7
            if i==0 and abs(j-3)<=1: continue
            for z in (.87,3.574):
                f.pane(u,z,1.303,1.845,2,'glass2','sill',.026)
        f.b(0,.034,.316,f.span+.167,.163,.432,'stone')
        if not i:
            f.door(0,.465,3.84,2.788)
            # 后堂本体为实墙，门扇锚在前脸而非窗洞内。
            f.pane(0,.464,3.86,2.765,4,'glass2','steel',.129)
            f.b(0,.219,1.124,3.767,.051,1.207,'#35433e')
            for sign in (-1,1):
                f.b(sign*.103,.27,1.484,.039,.066,.629,'steel')
                f.b(sign*2.114,.196,2.03,.278,.587,3.382,'sill')
            f.b(0,.143,4.85,5.995,.385,2.171,'sill')
            f.b(0,.35,5.032,5.73,.08,1.654,'marble')
    z=_cornice(x,y,w,d,6.095,False)
    hip(x,y,z,w+1.04,d+1.085,4.322)
    # 南坡三角山花
    y0=y-d/2+3.205
    face([(x-4.13,y0,z+1.55),(x+4.13,y0,z+1.55),(x,y0,z+3.879)],'tileDark')
    for s in (-1,1):
        face([(x,y0,z+3.883),(x+s*4.238,y0,z+1.532),(x,y0+5.04,z+3.883)],'tile')
        beam((x,y0-.052,z+3.903),(x+s*4.238,y0-.052,z+1.526),.095,'cream')
    group('东岸 02  ·  星徽旧门楼')
    x,y=P(1197.5,900)
    w=12.63
    d=8.05
    f=Wall(x,y-d*.5,w,0)
    b=f.b
    block(x,y,.058,w+.35,d+.897,.25,'sill')
    # 通廊下端留空，形成从老门到后方礼堂的真实视线。
    for s in (-1,1):
        b(s*3.806,-4.848,2.078,5.058,6.394,3.606,'cream')
        b(s*5.975,-.777,2.094,.714,1.848,3.605,'concrete')
        b(s*4.021,-.812,.91,3.714,1.781,1.21,'sill')
        for j in (2.932,3.908,4.892):
            b(s*j,-1.592,2.485,.733,.188,2.055,'stone')
            f.pane(s*j,1.559,.633,1.886,2,'glass2','steel',-1.462)
    _arch(f,-d,.687,.29,1.282,3.463,2.684,'concrete')
    for t,h,yy,dd,m in ((3.784,.463,-.65,1.873,'concrete'),(4.104,.229,-.571,2.179,'stone'),
                         (4.326,.223,-.567,2.106,'marble'),(5.092,.151,-.155,.852,'stone')):
        if t<4.2:
            for s in (-1,1):
                b(s*(w*.25+.813),yy,t,w*.5-1.302,dd,h,m)
        else:
            b(0,yy,t,w+.32,dd,h,m)
    b(0,-d*.5,6.728,w-.515,d,4.616,'marble')
    b(0,.206,4.764,5.483,1.126,.96,'concrete')
    b(0,.212,4.431,5.811,1.274,.196,'sill')
    for s in (-1,1):
        for j in range(8):
            b(s*(2.944+j*.397),.145,4.711,.197,.435,.627,'concrete')
        for j in (2.336,5.801):
            b(s*j,.161,7.167,.471,.629,4.335,'concrete')
            for k in range(1,11):
                b(s*j,.483,5.027+k*.379,.489,.019,.022,'stone')
        for j,wid in ((3.204,.845),(4.68,1.068)):
            b(s*j,.065,6.084,wid+.226,.186,2.11,'stone')
            f.pane(s*j,5.196,wid,1.873,2,'glass1','frame',.152)
            for h in (5.574,6.194):
                b(s*j,.227,h,wid,.091,.048,'frame')
            b(s*j,.196,7.202,wid+.437,.507,.217,'concrete')
        # 两侧女儿墙层叠收分
        for k,(ww,ht) in enumerate(((3.878,9.109),(2.989,9.252),(1.93,9.41),(.85,9.587))):
            b(s*4.062,.015,ht,ww,.523,.18,'concrete')
        for j in (-1,1):
            b(s*4.062+j*.298,.239,9.075,.132,.151,.71,'sill')
        b(s*4.056,.263,9.433,.286,.222,.213,'stone')
        b(s*4.056,.267,9.106,.148,.229,.124,'concrete')
    for side in (1,2,3):
        wall=_walls(x,y,w,d)[side]
        for j in range(4):
            u=(j-1.5)*(wall.span-1.04)/4
            wall.pane(u,5.301,1.203,1.814,2,'glass','sill',-.193)
            if side!=2 or abs(j-1.5)>1:
                wall.pane(u,1.195,.979,1.985,2,'glass2','sill',.039)
        wall.b(0,-.075,4.238,wall.span,.512,.311,'stone')
    hip(x,y,8.966,w+.861,d+.393,2.255,'tile')
    # 中央凸部、细长三联窗、浮雕五星
    b(0,.281,7.529,4.594,.722,5.633,'marble')
    for s in (-1,1):
        b(s*2.068,.414,8.017,.465,1.054,5.874,'concrete')
        b(s*2.068,.427,10.893,.581,1.139,.366,'stone')
    for j in (-1,0,1):
        f.pane(j*1.079,5.442,.977 if not j else .476,1.968,1 if j else 2,'glass2','sill',.661)
        for k in range(3):
            b(j*1.079,.742,5.844+k*.444,.977 if not j else .476,.065,.047,'sill')
    b(0,.764,5.374,4.867,.537,.218,'sill')
    b(0,.734,7.628,3.761,.388,.342,'concrete')
    b(0,.922,5.519,1.394,.418,.326,'concrete')
    b(0,1.149,5.544,.898,.039,.132,'dark')
    for s in (-1,1):
        b(s*2.345,.726,5.159,.494,.231,.592,'concrete')
        b(s*2.345,.733,5.488,.568,.286,.146,'sill')
        b(s*2.353,.726,4.089,.928,.352,.308,'concrete')
    for j in (-1,0,1):
        b(j*1.076,.912,7.678,.305,.189,.366,'sill')
    for a in (9.813,10.313):
        def p(j):
            return f.pos(j*.18,.818,a+.42*(1-(j/10)**2))
        for j in range(-10,10):
            beam(p(j),p(j+1),.073,'sill')
    b(0,.712,8.802,3.619,.184,1.995,'white')
    _star(f)
    for j in range(5):
        b(0,.244,10.407+j*.18,3.714-j*.716,1.119,.192,'concrete' if j%2 else 'sill')
    cyl(x,y-d*.5-.222,12.224,.035,2.271,'steel',10)
    for j in range(2):
        b(0,.951,.147+.141*j,4.581-.281*j,1.229-j*.484,.174,'sill')


def _memorial():
    group('东岸 03  ·  纪念碑与弧墙老校门')
    x,y=P(1197.5,956)
    for k in range(3):
        cyl(x,y,.134+k*.141,2.942-k*.224,.149,'sill',52)
    for w,h,z,m in ((1.893,.576,.499,'stone'),(2.019,.214,1.068,'sill'),
                    (1.359,3.102,1.257,'concrete'),(1.831,.221,4.341,'sill'),
                    (1.572,.228,4.548,'concrete'),(1.157,.236,4.764,'stone'),
                    (.894,.232,4.988,'sill')):
        block(x,y,z,w,w,h,m)
    block(x,y-.693,1.832,.873,.092,1.824,'white')
    for s in (-1,1):
        block(x+s*.596,y-.617,1.315,.165,.237,3.082,'sill')
    x,y=P(1197.5,984)
    # 旧门与弧墙沿台阶顶，细密铁门打开九十度。
    for j in range(8):
        length=5.401-j*.376
        box(x,y-length/2+.814,.141+j*.126,16.022-.111*j,length,.137,'stone')
    # 门后缓降至花园步道
    for j in range(7):
        box(x,y+1.041+j*.347,.933-j*.122,7.575,.389,.149,'sill')
    top=1.086
    for s in (-1,1):
        for u,w,h in ((1.611,.815,3.899),(3.167,.461,3.314)):
            cx=x+s*u
            block(cx,y,top,w,w,h,'granite')
            block(cx,y,top,w+.132,w+.132,.686,'sill')
            for a in range(1,9):
                box(cx,y,top+h*a/9,w+.01,w+.01,.014,'stone')
            for k in (-1,1):
                block(cx+w*.412*k,y-.495*w,top,.063,.083,h-.044,'sill')
            box(cx,y,top+h,w-.153,w-.061,.085,'cream')
        for side in (0,1):
            if side:
                ff=Wall(x+s*1.14,y+1.194,2.251,1)
            else:
                ff=Wall(x+s*2.475,y-.059,.979,0)
            for j in range(round(ff.span/.129)+1):
                u=(j/round(ff.span/.129)-.5)*ff.span
                ff.b(u,0,top+1.34,.019,.034,2.574,'black')
                cyl(*ff.pos(u,0,top+2.674),.035,.127,'black',6,0)
            for z in (.098,1.182,1.596,2.596):
                ff.b(0,0,top+z,ff.span,.053,.057,'black')
        def point(j,r=0):
            a=pi*.415*j/20
            return (x+s*(3.333+(4.309+r)*sin(a)),y-4.509+(4.509+r)*cos(a))
        for j in range(20):
            for h,ww,z,m in ((1.836,.257,.114,'concrete'),(1.692,.252,1.935,'white'),
                             (.113,.3,3.621,'sill'),(.131,.361,3.713,'stone')):
                poly([point(j,-ww/2),point(j+1,-ww/2),point(j+1,ww/2),point(j,ww/2)],z,h,m)
        a,b=point(20)
        block(a,b,.078,.589,.569,3.724,'concrete')
    block(x+1.611,y-.457,2.343,.349,.066,2.363,'white')
    for j,char in enumerate('山东省平度第一中学'):
        label(char,x+1.611,y-.496,4.533-.251*j,.219,'black')


def build():
    _rng.seed(1958)
    _main()
    _residence()
    _canteen()
    _heritage()
    _memorial()
