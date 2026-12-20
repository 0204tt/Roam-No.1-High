"""Small-scale campus life. Generic figures with no facial details.

Lengths are in metres. White-sleeved, dark track suits are taken from the
50 s and 121 s views; positions, groups and actions are illustrative.
"""
from core import *
from random import Random

R = Random(47371)
_RINGS = {n:circ(n) for n in (5,6,7,8,9,10,12,18)}
_WHITE = ('#e6e6df','#d6dbe0','#dedad1','#eff0ec')
_JACKET = ('#233732','#21352e','#283737','#243c38','#243133','#33423b')
_PANTS = ('#1e2e2c','#202a2a','#212f2a','#272c31')
_SKIN = ('#c89572','#ca9472','#b88262','#d4a580')
_HAIR = ('#201e1c','#191919','#29221f','#221e1e')
_BAGS = ('#182534','#383e44','#5d3c3a','#706965','#31454e')
_COUNT = 0


class _Batch:
    """Joined mesh per group; pose keys can reuse the same index topology."""
    def __init__(self,points_only=False):
        self.v=[]; self.f=[]; self.mi=[]; self.mats={}
        self.points_only=points_only

    def profile(self,rings,color):
        j=len(self.v);n=len(rings[0])
        for ring in rings:
            self.v.extend([self.place(*p) for p in ring])
        if self.points_only:return
        start=len(self.f)
        self.f.append(tuple(j+i for i in reversed(range(n))))
        for k in range(1,len(rings)):
            for i in range(n):
                p=j+i; q=j+(i+1)%n
                self.f.append((p,q,q+n,p+n))
            j+=n
        self.f.append(tuple(j+i for i in range(n)))
        self.mi.extend([self.mats.setdefault(color,len(self.mats))]*(len(self.f)-start))

    def upright(self,shape,m,n=8):
        self.profile([[(x+a*rx,y+b*ry,z) for a,b in _RINGS[n]]
                      for x,y,z,rx,ry in shape],m)

    def rod(self,p,q,r,m,n=6,rt=None,full=False):
        a=Vector(p); delta=Vector(q)-a
        w=delta.normalized()
        up=Vector((0,1,0)) if abs(w.y)<.98 else Vector((0,0,1))
        u=up.cross(w).normalized();v=w.cross(u)
        section=[u*cx+v*cy for cx,cy in _RINGS[n]]
        rt=r if rt is None else rt
        sizes=[(0,r),(1,rt)]
        if full:sizes=[(0,r*.86),(.14,r),(.70,r*.39+rt*.75),(.95,rt*1.02),(1,rt*.89)]
        self.profile([[a+delta*t+d*size for d in section] for t,size in sizes],m)

    def oval(self,x,y,z,a,b,c,m,n=8):
        self.upright([(x,y,z+c*sin(t),a*cos(t),b*cos(t))
                     for t in (-1.45,-.8,0,.8,1.45)],m,n)

    def object(self,title):
        verts=np.asarray(self.v,dtype=np.float32)
        center=(verts.min(axis=0)+verts.max(axis=0))*.5
        data=bpy.data.meshes.new(title)
        data.from_pydata(verts-center,[],self.f)
        for m in self.mats:data.materials.append(material(m))
        data.polygons.foreach_set('material_index',np.asarray(self.mi,np.int32))
        data.polygons.foreach_set('use_smooth',np.ones(len(self.f),np.bool_))
        data.update()
        obj=bpy.data.objects.new(title,data)
        layer('60 · 课间点景').objects.link(obj)
        obj.location=center
        return obj,center


def _cycle(batch,col):
    # Frame in the local sagittal plane; the two moving riders are visible
    # at the far end of the lower campus boulevard.
    rod=batch.rod
    for s in (-1,1):
        hub=s*.525
        for i,(a,b) in enumerate(_RINGS[18]):
            c,d=_RINGS[18][(i+1)%18]
            p=(hub+.329*a,0,.344+.329*b)
            q=(hub+.329*c,0,.344+.329*d)
            rod(p,q,.021,'#27282a',5)
            if i%2==0:rod((hub,0,.344),p,.0062,'steel',5)
    for a,b in [((-.525,.344),(-.18,.93)),((-.18,.93),(-.028,.31)),
                ((-.028,.31),(-.525,.344)),((-.028,.31),(.37,.84)),
                ((-.147,.765),(.37,.79)),((.525,.344),(.32,1.105))]:
        rod((a[0],0,a[1]),(b[0],0,b[1]),.024,col)
    rod((.32,-.275,1.105),(.32,.275,1.105),.019,'dark')
    batch.oval(-.199,0,.934,.143,.098,.033,'black')


def _person(batch,item,phase):
    x,y,z,yaw,mode,seed,offset,accent=item
    q=Random(seed); u=q.uniform
    h=u(1.57,1.84)/1.73
    cy,sy=cos(yaw)*h,sin(yaw)*h
    batch.place=lambda a,b,c:(x+cy*a-sy*b,y+sy*a+cy*b,z+c*h)
    jacket=accent or q.choice(_JACKET)
    pants=q.choice(_PANTS);skin=q.choice(_SKIN)
    white=q.choice(_WHITE);hair=q.choice(_HAIR)
    shoes=q.choice(('#efece2','#d1d0c6','#3e4140','#dad9d1','#313237'))
    pony=q.random()<.28; pack=q.random()<.42
    bag=q.choice(_BAGS)
    rod=batch.rod; tube=batch.upright
    t=(phase+offset)%1
    jog=mode in ('run','foot')
    ride=mode=='ride'; moves=mode in ('walk','run','foot')
    play=mode in ('guard','shoot','pass','catch')
    if ride:_cycle(batch,q.choice(('#3c535c','#7b4239','steel')))
    # Settle the hips a little during the stance phase. A two-bone leg
    # solve below keeps the soles at ground level in planted poses.
    hipx=-.187 if ride else 0.
    hipz=.994 if ride else (.825 if play else .898)
    if moves:hipz-=(.038 if jog else .016)*cos(4*pi*(t-.162))
    lean=(.308 if ride else .125 if jog else .095 if play else u(.018,.048))
    sway=.012*sin(t*tau) if moves else u(-.01,.01)
    waist=hipz+.023
    shoulder=hipz+(.415 if ride else .529)
    w=u(.927,1.068)
    def body(delta):
        return (hipx+lean*delta,sway*delta,waist+(shoulder-waist)*delta)
    def ring(delta,a,b):
        return (*body(delta),a*w,b*w)
    tube([(hipx,0,hipz-.105,.104,.143*w),(hipx,0,hipz-.04,.128,.168*w),
          (hipx,0,hipz+.12,.11,.14*w)],pants,10)
    tube([ring(-.055,.119,.152),ring(.04,.133,.169),ring(.135,.144,.174),
          ring(.32,.123,.164),ring(.68,.127,.181),ring(.876,.125,.195),
          ring(.991,.095,.170),ring(1.069,.065,.091)],jacket,10)
    tube([ring(.956,.09,.128),ring(1.092,.081,.103)],jacket,8)
    for s in (-1,1):
        # Narrow V-neck and pale raglan piping, visible above the collar.
        rod((hipx+lean+.028,s*.071+sway,shoulder+.042),
            (hipx+lean+.102,0,shoulder-.103),.0091,white,5)
    if accent is None:
        rod((hipx+lean+.109,0,shoulder-.10),(hipx+.134,0,waist+.03),.005,'#a9a69d',5)
        batch.oval(hipx+lean+.099,.069,shoulder-.104,.008,.016,.016,white,6)
    # No facial features: silhouettes and varied hair outlines only.
    hx=hipx+lean+(.076 if ride else .044)
    hz=shoulder+(.156 if ride else .178)
    rod((hipx+lean,0,shoulder+.014),(hx,sway,hz-.061),.056,skin,7)
    tube([(hx+.022,sway,hz-.105,.044,.048),(hx+.014,sway,hz-.072,.075,.069),
          (hx+.013,sway,hz,.088,.081),(hx,sway,hz+.064,.088,.075),
          (hx,sway,hz+.1,.029,.052)],skin,9)
    tube([(hx-.053,sway,hz-.071,.037,.054),(hx-.036,sway,hz-.015,.071,.087),
          (hx-.002,sway,hz+.031,.105,.093),(hx-.003,sway,hz+.082,.092,.085),
          (hx-.009,sway,hz+.116,.058,.066),(hx-.018,sway,hz+.124,.022,.023)],hair,9)
    if pony:
        batch.oval(hx-.107,sway,hz+.014,.058,.048,.067,hair,7)
        rod((hx-.116,sway,hz+.023),(hx-.178,sway-.029,hz-.153),.042,hair,7,.018,True)
    if pack and mode in ('walk','talk','listen','ride'):
        bx=hipx+lean*.49-.169
        tube([(bx,0,waist+.014,.071,.116),(bx-.016,0,waist+.064,.099,.143),
              (bx+.018,0,waist+.287,.102,.136),(bx+.066,0,shoulder-.028,.066,.111)],bag)
        for s in (-1,1):
            rod((hipx+lean-.09,s*.119,shoulder-.018),
                (hipx+lean+.071,s*.121,shoulder),.019,bag,6)
    for s in (-1,1):
        p=(t+(.5 if s<0 else 0))%1
        if moves:
            contact,step=(.362,.332) if jog else (.58,.315)
            swing=max(0,(p-contact)/(1-contact))
            stride=1.-2*p/contact if p<contact else -cos(pi*swing)
            fx=step*stride-(.064 if jog else .023)*sin(tau*swing)
            fz=.073+(.302 if jog else .114)*sin(pi*swing)**1.23
            fy=.094*s
        elif ride:
            fx=-.059+.173*cos(p*tau);fz=.401+.173*sin(p*tau);fy=.133*s
            stride=cos(p*tau)
            rod((-.029,0,.31),(fx+.025,fy,fz-.041),.016,'steel',5)
        else:
            fx=s*u(.076,.177) if play else s*u(-.102,.097)
            fz=.073;fy=s*(u(.227,.311) if play else u(.115,.174));stride=u(-.27,.32)
        ax=fx-hipx;az=fz-hipz;ll=max(.01,hypot(ax,az))
        bend=sqrt(max(.001,.437**2-.25*ll**2))
        knee=(hipx+ax*.5-az*bend/ll,(fy+.112*s)*.5,hipz+az*.5+ax*bend/ll)
        joint=(hipx,s*.082,hipz+.01);ankle=(fx,fy,fz)
        rod(joint,knee,.096*w,pants,8,.075*w,True)
        rod(knee,ankle,.08*w,pants,8,.063*w,True)
        ext=lambda p,r:(p[0],p[1]+r*s*w,p[2])
        rod(ext(joint,.085),ext(knee,.071),.012,white,5)
        rod(ext(knee,.072),ext(ankle,.058),.011,white,5)
        tube([(fx+.058,fy,fz-.068,.137,.052),(fx+.059,fy,fz-.045,.143,.061),
              (fx+.053,fy,fz-.019,.115,.058),(fx-.002,fy,fz+.027,.071,.052)],shoes)
        tube([(fx+.058,fy,fz-.072,.135,.059),(fx+.059,fy,fz-.053,.144,.062)],white)
        upper=(hipx+lean*.92,s*.176*w+sway,shoulder-.035)
        ux,uy,uz=upper
        elbow=(ux-.07-.118*stride,.227*s,uz-.27+.036*abs(stride))
        hand=(ux+.065-.207*stride,.204*s,uz-.53+.062*abs(stride))
        if jog:
            elbow=(ux-.125-.16*stride,.244*s,uz-.222+.068*stride*stride)
            hand=(elbow[0]+.254,.177*s,elbow[2]+.088-.15*stride)
        elif ride:
            elbow=(ux+.038,.272*s,uz-.254)
            hand=(.32,.212*s,1.104)
        elif mode=='talk' and s>0:
            hand=(ux+.273,.21,uz-.14)
        elif mode=='listen' and s<0:
            hand=(ux+.066,-.159,uz-.365)
        elif mode=='shoot':
            elbow=(ux+.26,s*.182,uz+.13)
            hand=(ux+.312,.095*s,uz+.436)
        elif mode=='guard':
            elbow=(ux+.071,s*.446,uz-.046)
            hand=(ux+.228,s*.681,uz+.025)
        elif mode in ('pass','catch'):
            elbow=(ux+.149,s*.231,uz-.226)
            hand=(ux+.386,.135*s,uz-.074 if mode=='catch' else uz-.346)
        rod(upper,elbow,.073*w,white,7,.059*w,True)
        batch.oval(*upper,.081,.065,.074,white,7)
        wrist=tuple(Vector(elbow).lerp(Vector(hand),.89))
        rod(elbow,wrist,.061*w,white,7,.048*w,True)
        rod(tuple(Vector(elbow).lerp(Vector(hand),.774)),wrist,.048*w,jacket,6,.044)
        batch.oval(*hand,.046,.038,.054,skin,6)


def _student(x,y,z,angle,mode='walk',accent=None):
    global _COUNT
    _COUNT+=1
    return x,y,z,angle,mode,R.randrange(1<<30),R.random(),accent


def _section(title,items,pace=0.,period=24,angle=None):
    """An eight-pose cyclic action, repeated along the 16 s tracking shots."""
    def geometry(t):
        batch=_Batch(t!=0)
        for item in items:_person(batch,item,t)
        return batch
    mesh=geometry(0)
    obj,center=mesh.object(title)
    obj['人数']=len(items)
    if not pace:return
    obj.shape_key_add(name='起步')
    count=8
    for i in range(1,count):
        k=obj.shape_key_add(name='步态 %d'%i)
        verts=np.asarray(geometry(i/count).v,np.float32)
        k.data.foreach_set('co',(verts-center).ravel())
        for j in sorted({0,i-1,i,i+1,count}):
            k.value=float(j==i);k.keyframe_insert(data_path='value',frame=1+j*period/count)
    keys=obj.data.shape_keys.animation_data.action
    keys.name=title+' · 循环'
    for fc in keys.fcurves:
        for point in fc.keyframe_points:point.interpolation='LINEAR'
        fc.modifiers.new('CYCLES')
    angle=items[0][3] if angle is None else angle
    for frame in (1,385):
        d=pace*(frame-1)/24
        obj.delta_location=(d*cos(angle),d*sin(angle),0)
        obj.keyframe_insert(data_path='delta_location',frame=frame)
    action=obj.animation_data.action;action.name=title+' · 路线'
    for fc in action.fcurves:
        for point in fc.keyframe_points:point.interpolation='LINEAR'
    obj.delta_location=(0,0,0)


def _pair(title,u,v,z,angle,pace=1.18,mode='walk',distance=.96):
    a=radians(angle);x,y=P(u,v)
    out=[]
    for s in (-1,1):
        off=.5*distance*s
        yaw=a-.096*s if mode=='walk' else a
        out.append(_student(x-off*sin(a)+.095*s*cos(a),y+off*cos(a)+.095*s*sin(a),
                            z,yaw,mode))
    _section(title,out,pace,34 if mode=='walk' else 28,a)


def _chat(title,u,v,z,n=3):
    x,y=P(u,v);start=R.uniform(0,tau);items=[]
    for i in range(n):
        a=start+i*tau/n
        items.append(_student(x+.74*cos(a),y+.74*sin(a),z,a+pi+R.uniform(-.19,.23),
                              'talk' if i==0 else 'listen'))
    _section(title,items)


def _track():
    cx,cy=P(316.5,895)
    for s in (-1,1):
        runners=[]
        for j in range(7 if s==1 else 5):
            xx=cx+s*(37.2+(j%2)*1.22+R.uniform(-.13,.13))
            yy=cy-s*(20.8+1.98*(j//2)+R.uniform(-.45,.41))
            runners.append(_student(xx,yy,.132,s*pi/2,'run','#a92829' if s==1 and j==0 else None))
        _section('田径 · '+('东侧小队' if s==1 else '西侧小队'),runners,2.49 if s==1 else 2.34,18 if s==1 else 19)
    team=[]
    for j,(dx,dy,ang) in enumerate([(-13.,7.,-43),(-6.,5.,-36),(-1.3,-.3,-8),(3.7,2.,202),
                (9.,-3.,168),(12.,10.,229),(18.6,-9.2,117),(-6.3,-4.,32),
                (1.4,20.5,278),(7.6,25.,204),(-15.1,-20.,27),(-21.,-24.,46)]):
        team.append(_student(cx+dx,cy+dy,.147,radians(ang),'foot' if j%3 else 'guard',
                             '#e6e4dd' if j in (2,3,5,7,9,10) else None))
    _section('草场 · 分组传球',team)
    group('草场 · 练习球')
    for dx,dy in ((-.83,-.46),(4.3,23.6),(-18.,-21.5)):
        sphere(cx+dx,cy+dy,.261,.116,.116,.116,'white',8)
    flush()
    _chat('看台 · 休息',186,958,.129)
    _chat('场边 · 交谈',452,979,.129,2)


def _courts():
    group('球场 · 篮球与排球')
    players=[]
    for idx,(i,j,s) in enumerate(((0,0,1),(2,0,-1),(3,1,1),(1,2,-1),(4,2,1))):
        x,y=P(161.6+45.2*i,1233+82*j)
        for k,(dx,dy,deg,mode) in enumerate(((-1.84,6.9,72,'shoot'),(-.49,8.96,230,'guard'),
                        (3.88,6.02,144,'catch'),(3.07,3.36,90,'pass'),(-4.20,11.6,-12,'guard'))):
            if k>=3+idx%3:break
            players.append(_student(x+dx*s,y+dy*s,.14,radians(deg)+(pi if s<0 else 0),
                                    mode,'#e1e2dd' if k%3==1 else None))
        sphere(x-s*1.63,y+s*7.423,2.32,.126,.126,.126,'#a85d30',8)
    vx,vy=P(417.2,1226)
    for i,j in ((1.6,3.3),(-1.5,5.2),(.55,-3.56),(-1.82,-4.)):
        players.append(_student(vx+i,vy+j,.15,atan2(-j,-i),'guard' if j>0 else 'catch'))
    sphere(vx+.864,vy-.39,3.12,.113,.113,.113,'#e6d398',8)
    flush()
    _section('篮排 · 练习',players)


def build():
    global _COUNT
    _COUNT=0;R.seed(47371)
    zone('60 · 课间点景')
    _track();_courts()
    _pair('北环 · 骑行',535,1301,.095,0,2.53,'ride',1.52)
    _pair('树阵 · 从西到东',540,1332,.064,0,1.11)
    _chat('树阵 · 橱窗前',622,1380,.065)
    _pair('树阵 · 窗下',655,1354,.065,180,1.03)
    _pair('球场 · 林间步行',335,1172,.092,180,1.22)
    _pair('主路 · 结伴',481,964,.092,-90,1.10)
    _pair('北苑 · 行道',797,912,.092,90,1.08)
    _pair('北苑 · 放学',888,844,.089,0,1.14)
    _chat('北苑 · 树下',741,997,.166)
    _chat('西教学楼 · 课间',451,1519,.065)
    _pair('东教学楼 · 下课',744,1456,.067,0,1.08)
    _chat('东教学楼 · 课间',824,1456,.066)
    _pair('东院 · 两人同行',857,1422,.093,-90,1.03)
    _pair('水杉道 · 背影',1103,1586,.123,90,1.16)
    _pair('步道 · 东南侧',976,1475.4,.175,-4.67,.95)
    _chat('小径 · 交谈',569,1544,.079,2)
    _pair('广场 · 西侧',572,1574,.079,34,.90)
    _pair('广场 · 东侧',817,1572,.079,-58,1.08)
    _pair('广场 · 楼前',646,1548,.079,4,.98)
    _chat('广场 · 课间',828,1612,.079)
    scene.frame_set(scene.frame_current)
    layer('60 · 课间点景')['人物总数']=_COUNT
    print('LIFE',_COUNT,flush=True)
