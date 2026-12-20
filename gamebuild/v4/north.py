"""North residences: five blocks identified in the marked plan.
Fitted from the gable and phone photographs. Exact counts and hidden sides inferred.
Origin, long entrance axes, roof and collector frames match the v3 plan."""
from core import *
from north import Wall,_site,_walls,_cornice,_solar
from random import Random
import bpy,bmesh

def _north_v4():
    zone('30 · 高塔与北区')
    rng=Random(1635)
    rows=[]
    # Wall.pos(u,out,height): the u-axis points right as seen from outside.
    def phone(wall,offset,green):
        def pos(u,t,z):return wall.pos(offset+u,t,z+1.49)
        def b(u,t,z,w,d,h,m):wall.b(offset+u,t,1.49+z,w,d,h,m)
        def rod(p,q,r,m,n=6):beam(pos(*p),pos(*q),r,m,n)
        # Pressed body with bevelled edge, shallow side return and moistened dark seal.
        def rim(t,a,h,r):
            return [pos(u,t,z) for u,z in [(a-r,-h),(a,-h+r),(a,h-r),(a-r,h),
                  (-a+r,h),(-a,h-r),(-a,-h+r),(-a+r,-h)]]
        b(0,.015,0,.304,.028,.453,'#444644')
        tube(rim(.028,.159,.228,.026),rim(.140,.164,.241,.026),green)
        tube(rim(.140,.164,.241,.026),rim(.168,.149,.228,.024),green)
        b(.024,.171,-.026,.191,.010,.340,'#7ea999')
        b(.024,.178,.093,.159,.011,.067,'#14252a')
        b(.024,.185,.094,.136,.004,.048,'#719c8f')
        b(.064,.188,.087,.040,.003,.007,'#364543')
        b(.009,.176,.176,.215,.015,.030,'#f2f1df')
        b(-.086,.185,.176,.017,.004,.015,'#235f53')
        b(.024,.179,.026,.155,.014,.027,'#0e2426')
        b(.024,.190,.046,.18,.044,.014,'#345045')
        # Recessed numerical pad and two coloured function keys.
        b(.025,.180,-.087,.130,.014,.175,'#495951')
        for j in range(4):
            for i in range(3):
                key=['#ce5933','#bdbfb1','#50b57f'][i] if j==3 else '#d1d2c8'
                b(.025+.041*(i-1),.193,-.025-.041*j,.034,.014,.031,key)
        for j in range(3):b(.032,.176,-.192+j*.006,.115,.009,.002,'#354f4a')
        # Cradle, tapered ABS grip, earpiece and mouthpiece.
        for z in [-.117,.102]:
            b(-.129,.174,z,.084,.037,.085,'#152022')
            rod((-.138,.180,z),(-.138,.239,z),.045,'#11171c',9)
            rod((-.138,.239,z),(-.138,.249,z),.038,'#24282d',9)
        rod((-.138,.236,-.117),(-.138,.248,-.061),.026,'#202328')
        rod((-.138,.248,-.061),(-.138,.248,.057),.023,'#202328')
        rod((-.138,.248,.057),(-.138,.236,.102),.026,'#202328')
        # Flexible return lead draws a loop below the phone; no geometry across path.
        p=(-.138,.236,-.15)
        for j in range(1,13):
            t=j/12
            q=(-.138+.178*t*t*(3-2*t),.236-.145*t,
                 -.15-.074*t-1.54*t*(1-t))
            rod(p,q,.006,'steel',5);p=q
        rod((.04,.091,-.225),(.04,.091,-.262),.011,'#373837')
        # Electrical trunking mounted above each set, white ID card.
        b(.121,.009,.658,.021,.017,.85,'#ccbab0')
        b(-.085,.012,.318,.125,.024,.078,'#dfd2b5')
        b(-.085,.026,.322,.089,.006,.009,'#65493a')

    def endwall(f):
        # Pink cast bands and full-height piers either side of inset glazing.
        # Floor one is brick to the phone wall; no previous full-height bow windows underneath.
        h=f.span*.5
        f.fill(-h,h,.47,3.94)
        f.b(0,.022,.287,f.span,.087,.322,'concrete')
        f.b(0,.013,2.58,9.11,.037,.034,'#cbb9ac')
        f.b(0,.084,3.77,f.span,.266,.188,'#ca9786')
        peach='#ce9185'
        for side in (-1,1):
            f.pipe(side*(h-.33),.48,14.36)
            f.b(side*(h-.61),.11,7.45,.298,.266,13.946,'brick')
            f.b(side*4.58,.071,1.97,.189,.239,3.03,'brick')
            f.b(side*4.72,.198,1.97,.061,.039,3.02,'#975642')
            f.b(side*(h-1.37),.017,2.16,1.055,.085,.415,'cream')
            for i in range(5):
                f.b(side*(h-1.37),.069,2.03+.063*i,.913,.051,.024,'steel')
        # Two outer brick bays and a four-bay framed central loggia above.
        pitch=(f.span-2.54)/5
        for level in (1,2,3):
            z=.47+3.47*level
            l=-h
            for j in range(-2,3):
                u=pitch*j;ww=pitch-.39
                f.fill(l,u-ww/2,z,z+3.47)
                f.fill(u-ww/2,u+ww/2,z,z+.712,peach)
                f.fill(u-ww/2,u+ww/2,z+2.93,z+3.47,peach)
                f.pane(u,z+.712,ww,2.218,3)
                f.b(u,.028,z+.353,pitch-.075,.095,.678,peach)
                f.b(u,.061,z+.414,pitch-.36,.043,.238,'#dda99c')
                f.b(u,.023,z+3.209,pitch-.064,.102,.511,peach)
                l=u+ww/2
            f.fill(l,h,z,z+3.47)
            f.b(0,.115,z+.04,f.span-.56,.28,.094,'#edd4c5')
            f.b(0,.148,z-.081,f.span-.69,.242,.082,'#96524b')
        for j in range(6):
            f.b((j-2.5)*pitch,.102,9.073,.211,.276,10.43,peach)
            f.b((j-2.5)*pitch,.242,9.073,.088,.038,10.427,'#edc5bb')
        f.fill(-h,h,14.35,14.54)
        # Aprons are wider at the pedestrian ends than at the road edge.
        f.b(0,.973,.09,10.23,1.918,.092,'pave')
        f.b(0,1.81,.144,9.91,.115,.015,'steel')
        for i in range(48):f.b((i-23.5)*.206,1.81,.153,.11,.056,.009,'#41504c')
        rows.append(f)

    def front(f,n,entry):
        h=f.span*.5
        pitch=(f.span-1.08)/n
        for s in (-1,1):f.pipe((h-.321)*s,.51,14.55)
        for k in range(4):
            z=.47+3.47*k
            l=-h
            for i in range(n):
                u=pitch*(i+.5-n*.5)
                doorway=k==0 and i==entry
                w=2.29 if doorway else 1.856
                a,b=u-w*.5,u+w*.5
                bottom=z if doorway else z+.833
                top=z+2.778 if doorway else z+2.726
                f.fill(l,a,z,z+3.47)
                f.fill(a,b,z,bottom)
                f.fill(a,b,top,z+3.47)
                if doorway:f.door(u,z,w,top-z)
                else:
                    f.pane(u,bottom,w,top-bottom,3)
                    f.b(u,.006,bottom-.093,w+.115,.066,.08,'#c9ad9d')
                    # Variable condenser distribution; side harness and short drain.
                    if i>0 and ((k>0 and rng.random()<.81) or (k==0 and rng.random()<.18 and i!=entry+1)):
                        xc=u-pitch/2
                        f.unit(xc,z+1.47)
                        beam(f.pos(xc+.29,.08,z+1.609),f.pos(xc+.29,.091,z+1.82),.032,'cream',5)
                        beam(f.pos(xc+.29,.091,z+1.82),f.pos(xc+.468,.005,z+1.85),.026,'cream',5)
                l=b
            f.fill(l,h,z,z+3.47)
        f.fill(-h,h,14.35,14.54)
        for i in range(3,n-1,4):
            f.b(pitch*(i-n*.5)+.589,.022,7.46,.126,.096,13.98,'brick')
    data=(((970,979,1090,1024),12,True),((836,941,949,987),11,False),
          ((966,875,1083,921),11,False),((997,775,1125,818),12,False),
          ((833,775,944,819),11,True))
    for k,(r,n,solar) in enumerate(data,1):
        name='北区 05  ·  四层红砖公寓 / %02d'%k
        old=bpy.data.objects.get(name)
        assert old is not None,name
        bpy.data.objects.remove(old,do_unlink=True)
        group(name)
        x,y,w,d=_site(*r)
        block(x,y,.47,w-.599,d-.599,14.07,'dark')
        block(x,y,.061,w+.101,d+.102,.409,'stone')
        box(x,y,.438,w+.154,d+.154,.074,'sill')
        for j,f in enumerate(_walls(x,y,w,d)):
            if j in (1,3):
                f.span-=.665
                endwall(f)
            else:front(f,n,n//2 if j==0 else 1)
        z=_cornice(x,y,w,d,14.54,orn=False)
        hip(x,y,z,w+.89,d+.89,3.34,'tile')
        if solar:_solar(x,y,w,d,z,3.34)
        flush()
    for i,w in enumerate(rows):
        group('北苑 · 校园电话 / %02d %s'%((i//2)+1,'东' if i%2==0 else '西'))
        for j in range(-3,4):
            phone(w,j*1.24,rng.choice(['#3c957b','#3b9674','#508f71']))
        ob=flush()
        print('Phone',(i//2)+1,w.pos(0,.168,1.49),'Outer',w.pos(0,1.65,.134),'tri',len(ob.data.loop_triangles))
    # Cut the existing diagonal hedge only where it touches the former east glazed
    # projection, by the office facing the eastern road. Move trees toward its ends.
    ob=bpy.data.objects['北区 · 林带、边庭与交通岛']
    bm=bmesh.new();bm.from_mesh(ob.data)
    M=ob.matrix_world
    rm=set()
    for f in bm.faces:
        if ob.data.materials[f.material_index].name!='hedge':continue
        c=M@f.calc_center_median()
        if abs(c.x-X(1117))<.13 and abs(c.y-Y(923))<.13:
            rm.update(f.verts)
    assert len(rm)==8,('hedge end',len(rm))
    bmesh.ops.delete(bm,geom=list(rm),context='VERTS')
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    from landmarks import line
    group('北苑 · 东楼门前两侧绿篱')
    def along(v):return P(1093+(1191-v)*48/536,v)
    for a,b in [(1191,825),(771,655)]:line(along(a),along(b),.93,.106,.614,'hedge')
    for o in layer('林木 · 秋色').all_objects:
        x,y,z=o.location
        if 162.9<x<166.27 and 315.6<y<329.4:
            o.location.y=314.12 if y<322.5 else 330.88
            o.location.x=164.25 if y<322.5 else 165.86
    # Festive Chinese-knot frames on two existing lampposts facing the west avenue.
    group('北苑 · 灯杆双结与流苏')
    for v in (954,1051):
        w=Wall(*P(806,v),2.1,3)
        w.b(0,0,4.65,2.07,.051,.052,'steel')
        for s in (-1,1):
            u=.91*s
            for r,mat in ((.48,'#922830'),(.361,'#aa3534'),(.23,'gold')):
                ring=[w.pos(u+cos(a*pi*.5)*r,0,4.65+sin(a*pi*.5)*r) for a in range(5)]
                for p,q in zip(ring,ring[1:]):beam(p,q,.041,mat,6)
            for a in range(4):
                loop=[w.pos(u+cos(a*pi*.5)*.51+cos(q*tau/8)*.116,.019,4.65+sin(a*pi*.5)*.51+sin(q*tau/8)*.116) for q in range(9)]
                for p,q in zip(loop,loop[1:]):beam(p,q,.032,'#8c202a',6)
            for j in range(-2,3):w.b(u+j*.038,0,3.58,.028,.035,.953,'#bd2b30')
            w.b(u,0,4.02,.22,.122,.079,'gold')
            w.b(u,0,3.94,.238,.116,.073,'#82141e')
    flush()
    bpy.context.view_layer.update()
_north_v4()
