"""The school axis: model the forms of the monument, national flag and clipped planting in 3D."""
from core import *
import json
from random import Random
rng=Random(2774)
def oval(x,y,a,b,z,h,mat,n=96):
    poly([(x+u*a,y+v*b) for u,v in circ(n)],z,h,mat)
def annulus(x,y,rx,ry,dx,dy,z,h,mat,t0=0,t1=tau,n=140):
    def pts(i):
        t=t0+(t1-t0)*i/n;return [(x+(rx-j*dx)*cos(t),y+(ry-j*dy)*sin(t)) for j in (0,1)]
    a=pts(0)
    for k in range(1,n+1):
        b=pts(k)
        poly([a[0],b[0],b[1],a[1]],z,h,mat)
        a=b
def line(a,b,w,z,h,mat):
    x1,y1=a;x2,y2=b
    block((x1+x2)/2,(y1+y2)/2,z,hypot(x2-x1,y2-y1)+.002,w,h,mat,atan2(y2-y1,x2-x1))
def runline(pts,w,z,h,mat):
    for a,b in zip(pts,pts[1:]):line(a,b,w,z,h,mat)
def star(x,y,r,angle=pi/2):
    return [(x+r*(1 if i%2==0 else .382)*cos(angle+pi*i/5),y+r*(1 if i%2==0 else .382)*sin(angle+pi*i/5)) for i in range(10)]
def rock(x,y,z,sx,sy,sz,mat='stone',n=9):
    a=rng.random()*pi;b=rng.uniform(-.25,.25)
    rings=[]
    for d,r in [(-.77,.78),(-.27,1),(.42,.89),(.91,.51)]:
        rings.append([(x+sx*(u*r*rng.uniform(.77,1.12)+b*d),y+sy*(v*r*rng.uniform(.74,1.21)),z+sz*(d+rng.uniform(-.14,.14))) for u,v in circ(n,a+rng.uniform(0,.2))])
    for p,q in zip(rings,rings[1:]):
        for i in range(n):
            j=(i+1)%n;face([p[i],p[j],q[j]],mat);face([p[i],q[j],q[i]],mat)
    face(rings[-1],mat);face(rings[0][::-1],mat)
def flag():
    y=-47.45
    group('五星花坛 · 旗台')
    block(0,-62.6,.085,19.75,36.8,.125,'sill')
    block(0,-62.6,.2,19.39,36.44,.18,'privet')
    block(0,-78.15,.27,19.42,5.22,.32,'hedge')
    block(0,y,.21,19.48,6.44,.26,'hedge')
    poly(star(0,-62.6,8.65),.36,.22,'russet')
    # low sculpted pale panels on the south rim
    for k in (-1,0,1):
        if k==0:block(0,-78.4,.56,1.,1.9,.61,'cream');continue
        for i in range(14):
            block(k*(.93+.15*i),-78.4,.55,.159,1.9,.62*sqrt(1-(i/14)**2),'cream')
    block(0,y,.24,6.6,6.3,.25,'#775960')
    for j in range(4):
        block(0,y,.42+j*.146,4.16-j*.47,4.02-.52*j,.155,'#b69686')
        block(0,y,.55+j*.146,4.20-j*.47,4.06-.52*j,.033,'#ceb39f')
    for s in (-1,1):
        block(1.7*s,y,.52,.53,3.4,.52,'#92655a')
        block(1.7*s,y,1.04,.59,3.48,.07,'#d6b9a4')
    cyl(0,y,1.14,.24,.31,'steel',24,.14)
    cyl(0,y,10.44,.106,18.66,'steel',24,.056)
    sphere(0,y,19.84,.13,.13,.13,'gold')
    beam((.14,y,1.1),(.087,y,19.67),.009,'cream')
    # A shared wave surface for both the cloth and sewn-in stars
    group('升旗台 · 旗面')
    def pt(u,v,t,dy=0):
        a=tau*(1.45*u-.23*v)-t
        return (-.04-2.93*u+.085*sin(a*1.3)*u,y+dy+(.06+u*.29)*sin(a)+.057*sin(2*a+.4*t)+.2*u,
                19.58-1.97*v-.28*u+.14*sin(a-.6)*u+.035*sin(a*3.1)*u)
    uv=[]
    def p(u,v,d=0):
        uv.append((u,v,d));return pt(u,v,0,d)
    for i in range(46):
        for j in range(21):face([p((i+a)/46,(j+b)/21) for a,b in [(0,0),(1,0),(1,1),(0,1)]],'flag')
    for cx,cy,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        for d in (-.012,.012):
            outline=star(cx,cy,r,-pi/2 if cx==5 else atan2(5-cy,5-cx))
            for a,b in zip(outline,outline[1:]+outline[:1]):
                face([p(cx/30,cy/20,d),p(a[0]/30,a[1]/20,d),p(b[0]/30,b[1]/20,d)],'star')
    ob=flush();ob.shape_key_add(name='基准')
    for i in range(1,8):
        k=ob.shape_key_add(name='风相 %d'%i)
        for v,(x,w,d) in zip(k.data,uv):v.co=Vector(pt(x,w,tau*i/8,d))-ob.location
        for j in (0,i-1,i,i+1,8):
            k.value=float(i==j);k.keyframe_insert(data_path='value',frame=1+j*4)
    for f in ob.data.shape_keys.animation_data.action.fcurves:f.modifiers.new('CYCLES')
def nameplate():
    y=-95.95
    group('校门 · 花岗石题字')
    block(0,y,.065,15.22,1.12,.165,'#724538')
    block(0,y,.185,15.10,1.0,1.987,'granite')
    block(0,y,2.17,15.026,.931,.079,'granite')
    block(0,y-.51,.18,15.12,.026,.051,'#8a4035')
    # actual inscription contours extruded as a single independent relief
    cv=bpy.data.curves.new('校名 · 题字轮廓','CURVE')
    cv.dimensions='2D';cv.fill_mode='BOTH';cv.extrude=.023;cv.materials.append(material('inscription'))
    for path in json.loads((ROOT/'assets/stone.json').read_text()):
        spl=cv.splines.new('POLY');spl.points.add(len(path)-1)
        for p,(i,j) in zip(spl.points,path):p.co=(i,j,0.,1.)
        spl.use_cyclic_u=True
    ob=bpy.data.objects.new(cv.name,cv);ob.rotation_euler.x=pi/2;ob.location=(0,y-.517,.22);layer('10 · 南门与中心广场').objects.link(ob)
    block(0,y-3.96,.052,16.65,6.91,.11,'sill')
    block(0,y-3.96,.16,16.29,6.7,.078,'grass')
    for u,v in [(-6,-2.9),(-3.2,-1.9),(-1.9,-5.87),(1.75,-5.9),(4.3,-5.3),(6.8,-3.4),(-6.4,-5.4)]:
        rock(u,y+v,.177,rng.uniform(.19,.39),rng.uniform(.21,.42),rng.uniform(.19,.29),'cream')
    for s in [-1,1]:
        # fitted retractable lattice
        for j in range(56):
            x=s*(7.73+j*.302)
            for a in (-1,1):beam((x-.156,y,.21 if a<0 else 1.39),(x+.156,y,1.39 if a<0 else .21),.028,'black')
            beam((x,y,.16),(x,y,1.58),.033,'dark');cyl(x,y,1.57,.055,.19,'black',6,0)
            if j%2==0:sphere(x,y,.155,.092,.108,.094,'black',8)
        for z in (.29,.97):box(s*16.1,y,z,17.1,.042,.049,'dark')
        # informational display boards flanking stone
        x=s*9.27
        width,height,slant=(2.11,1.08,.59) if s<0 else (1.51,.81,.44)
        def pt(u,v,b=.0):
            return x+(u-.5)*width,y-1.41+slant*v-b,.347+v*height
        def sheet(a,b,c,d,mat,z=.007):
            face([pt(a,b,z),pt(c,b,z),pt(c,d,z),pt(a,d,z)],mat)
        sheet(0,0,1,1,'white',0)
        for u in (0,1):
            beam(pt(u,0),pt(u,1),.036,'steel')
            for off in (-1.47,-.67):beam((pt(u,0)[0],y+off,.092),pt(u,.85),.024,'dark')
            beam((pt(u,0)[0],y-1.47,.101),(pt(u,0)[0],y-.67,.101),.029,'black')
        for v in (0,1):beam(pt(0,v),pt(1,v),.033,'steel')
        if s<0:
            for a in range(3):
                for j in range(3):
                    b=.051+a*.32;c=.05+j*.31
                    sheet(b,c,b+.263,c+.286,'#f3ede6',.002)
                    sheet(b+.054,c+.199,b+.19,c+.235,'#b4302a')
                    for k in range(4):
                        l=c+.025+.041*k
                        sheet(b+.021,l,b+.202+.023*sin(13*k+3*a+j),l+.013,'#775b59')
        else:
            sheet(.02,.03,.98,.95,'red')
            face([pt(.031,.27,.013),pt(.959,.073,.013),pt(.954,.792,.013),pt(.052,.897,.013)],'#f5ebd8')
            for k in range(5):
                l=.332+.084*k
                sheet(.27,l,.68+.046*cos(k),l+.029,'#927a69',.018)
            sheet(.22,.861,.782,.912,'cream',.018)
        # curved gatehouses, dark horizontal glazing
        x=s*28.2
        for z,r,h,mat in [(.072,3.86,.27,'stone'),(.34,3.69,.76,'dark'),(1.1,3.68,2.4,'glass2'),(3.49,3.89,.26,'frame'),(3.75,3.96,.28,'steel'),(4,3.58,.08,'roof')]:
            cyl(x,y,z+h/2,r,h,mat,48)
        for u,v in circ(22):cyl(x+u*3.67,y+v*3.67,2.25,.056,2.57,'steel',8)
        for z in [1.1,2.76,3.32]:cyl(x,y,z,3.7,.07,'steel',48)
        block(s*39.6,y+.36,.07,19,6.3,3.66,'dark')
        block(s*39.6,y+.36,3.73,19.8,7,.29,'frame')
        for j in range(8):
            box(s*(32+2.1*j),y-2.82,2,1.78,.17,1.8,'glass')
    group('校门 · 文化栏')
    for s,txt in ((-1,'生态教育立德树人'),(1,'砺志求真感恩报国')):
        a=s*24.2
        for d in (.35,1.31):box(a,-71.8,d,.054,12.7,.063,'red')
        for j,ch in enumerate(txt):
            yy=-77.35+j*1.58
            for dx,total in [(0,.798),(-s*.016,.697)]:
                pts=[(a+dx,yy+total*cos(i*pi/2),.936+total*sin(i*pi/2)) for i in range(5)]
                for p,q in zip(pts,pts[1:]):beam(p,q,.037,'red',6)
            box(a,yy,.93,.067,.777,.777,'inscription')
            label(ch,a-s*.048,yy,.94,.474,'white',-s*pi/2,extrude=.008)
        for yy in (-78.23,-65.41):cyl(a,yy,.994,.085,1.895,'red')
def horse(x,y,z,size,tilt=0):
    # stylised carved figures on the rough-hewn base, individually posed
    def p(i,j,k):return (x+size*(i*cos(tilt)-k*sin(tilt)),y+size*j,z+size*(k*cos(tilt)+i*sin(tilt)))
    def egg(a,b,c,u,v,w):sphere(*p(a,b,c),size*u,size*v,size*w,'marble',12)
    def strip(seq):
        path=[(Vector(p(a,b,c)),size*d) for a,b,c,d in seq]
        for (a,r),(b,q) in zip(path,path[1:]):
            v=(b-a).normalized();l=v.orthogonal().normalized();u=v.cross(l)
            d=[l*i+u*j for i,j in circ(9)]
            tube([tuple(a+i*r) for i in d],[tuple(b+i*q) for i in d],'marble')
    egg(0,0,0,1,.368,.42);egg(.62,0,.08,.42,.4,.47);egg(-.62,0,.04,.535,.418,.508)
    strip([(.59,0,.2,.42),(.91,0,.67,.326),(1.19,.03,.97,.256),(1.57,.03,.79,.17),(1.67,.02,.72,.139)])
    egg(1.17,0,.96,.27,.247,.227)
    for j in [-1,1]:
        strip([(1.12,.14*j,1.04,.105),(1.09,.16*j,1.35,.017)])
        if j==-1:
            strip([(.69,-.2,0,.221),(.89,-.251,-.35,.138),(1.27,-.239,-.29,.102),(1.52,-.28,-.24,.119)])
            strip([(-.75,-.18,.01,.246),(-1.11,-.2,-.52,.14),(-1.72,-.18,-.84,.096),(-1.96,-.19,-.92,.115)])
        else:
            strip([(.65,.22,.04,.202),(.63,.29,-.39,.17),(1.09,.28,-.63,.119),(.93,.24,-1,.085),(.93,.24,-1.1,.112)])
            strip([(-.68,.23,.12,.28),(-.44,.26,-.39,.225),(-.74,.32,-.72,.123),(-.49,.32,-1.13,.087),(-.42,.3,-1.23,.125)])
    strip([(-1,0,.23,.164),(-1.46,0,.32,.205),(-1.82,.04,.24,.142),(-2.1,.1,.34,.047)])
    strip([(.98,0,1.02,.132),(.59,0,.89,.156),(.29,0,.52,.14),(-.25,0,.4,.026)])
def scroll(x,y,theta,amp,sg):
    def sample(t):
        a=theta+sg*1.72*pi*t;r=amp*(1-t*.81)
        return x+r*cos(a),y+r*sin(a)
    old=sample(0)
    for i in range(1,30):
        new=sample(i/29);line(old,new,2.33,.235,.41,'hedge')
        cyl(*new,.444,1.194,.426+rng.uniform(-.012,.01),'hedge',12,1.115);old=new
def quadgarden():
    group('涌泉 · 椭圆水镜和石雕')
    oval(0,0,46.9,28.8,.06,.072,'stone',180)
    oval(0,0,46.58,28.48,.12,.034,'pavers',180)
    oval(0,0,31.96,19.22,.143,.124,'sill',180)
    oval(0,0,31.61,18.93,.234,.111,'pave',180)
    oval(0,0,22.96,13.42,.34,.087,'stone',180)
    oval(0,0,22.46,12.98,.417,.034,'dark',180)
    oval(0,0,22.18,12.73,.45,.017,'pool',180)
    annulus(0,0,22.69,13.23,.28,.28,.405,.14,'sill')
    for r in (7.3,10.45):
        annulus(0,0,r*1.69,r,.04,.039,.458,.024,'steel')
        for a,b in circ(56):
            cyl(1.69*r*a,r*b,.494,.047,.087,'brass',7,.036)
    for a,b in circ(32):cyl(26.5*a,15.91*b,.347,.299,.011,'stone',10)
    block(0,0,.447,5.76,2.8,1.97,'stone')
    for i in range(112):
        rock(rng.uniform(-2.65,2.65),rng.choice([-1.427,1.407]),rng.uniform(.8,2.21),rng.uniform(.19,.625),.26,rng.uniform(.22,.4),'sill',6)
    for i in range(16):
        rock(rng.uniform(-2.5,2.5),rng.uniform(-.9,.88),2.3,.715,.474,.48,'marble',7)
    group('广场 · 白石群雕')
    for p in [(1.72,.37,4.76,1.32,.093),(-2.25,.19,3.49,1.1,.043),(.25,-.64,3.6,1.13,.048)]:
        horse(*p)
    rock(.86,.42,3.04,1.3,.564,1.,'marble')
    ob=flush()
    remesh=ob.modifiers.new('石雕 · 统一表面','REMESH')
    remesh.mode='VOXEL';remesh.voxel_size=.046
    sm=ob.modifiers.new('石雕 · 细磨','SMOOTH')
    sm.iterations=4;sm.factor=.74
    group('如意云纹 · 四向模纹花坛')
    for j in range(4):
        a=j*pi/2
        annulus(0,0,46.45,28.35,14.19,8.8,.15,.068,'sill',a-.59,a+.59,44)
        annulus(0,0,46.23,28.13,13.73,8.35,.215,.027,'grass',a-.58,a+.58,44)
        t=a+pi/4
        for k in range(3):
            annulus(0,0,32.97-.33*k,20.22-.33*k,.4,.4,.13,.077+.064*k,'granite',t-.188,t+.186,19)
        for rx,ry,dx,dy,z,h,m,span in [(43.54,26.65,7.75,5.46,.167,.1,'cream',.112),(43.21,26.44,7.16,5.04,.267,.35,'russet',.104)]:
            annulus(0,0,rx,ry,dx,dy,z,h,m,t-span,t+span,23)
    for s in (1,-1):
        for d in (1,-1):
            scroll(s*2.2,d*25.,0 if s>0 else pi, -1.95,-s*d)
            scroll(s*11.2,d*22.5,pi/2*d,3.06,s*d)
            scroll(s*18.4,d*21.3,pi/2*d,2.54,-s*d)
            runline([(0,25.45*d),(3.6*s,d*26.2),(8.7*s,23.3*d),(11.2*s,25.56*d)],2.24,.23,.407,'hedge')
            runline([(10.8*s,19.86*d),(15*s,19.15*d),(18*s,23.72*d)],2.34,.23,.407,'hedge')
            scroll(s*38.13,d*3.47,0 if s>0 else pi,4.55,-s*d)
            scroll(s*35.03,d*9.3,pi/2*d,3.35,s*d)
            runline([(42.4*s,3.4*d),(44*s,0),(41.44*s,-2.42*d)],1.84,.231,.516,'hedge')
    rock(0,23.5,1.1,3.73,.62,1.05,'granite')
def build():
    zone('10 · 南门与中心广场')
    nameplate();flag();quadgarden();flush()
