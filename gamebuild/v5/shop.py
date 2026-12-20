"""North face of Deyuan North, ground-floor Xinhua Bookstore.
The wall and upper-floor openings are registered to src/north.py::_main.
The specific bay was estimated; the older side door to the west is retained.
"""
from core import *
from north import Wall
import bmesh

def bookstore():
    pitch=(S(723-571)-.38)/24
    x=X(647)-5*pitch
    y=Y(1113)
    hw=3*pitch
    zone('32 · 首层连廊与教室门')

    # Keep the original masonry backing and remove the three old lintels,
    # metal drip caps and the low condenser under the new storefront.
    ob=bpy.data.objects['德源楼 · 北楼']
    bm=bmesh.new();bm.from_mesh(ob.data)
    m=ob.matrix_world
    rm=[]
    for v in bm.verts:
        a,c,z=m@v.co
        if abs(a-x)<hw and c>y-.19 and (
            3.615<z<4.25 or
            abs(a-x-2.766)<.55 and c>y-.025 and .508<z<1.17):
            rm.append(v)
    # Delete whole primitives only, to keep adjoining walls watertight.
    rem=set(rm)
    while True:
        edge={v for v in rem if any(e.other_vert(v) not in rem for e in v.link_edges)}
        if not edge:break
        rem.difference_update(edge)
    bmesh.ops.delete(bm,geom=list(rem),context='VERTS')
    bm.to_mesh(ob.data);bm.free();ob.data.update()

    # Preserve both tree groups. Break the existing 93 m continuous hedge
    # at the entrance, then bridge the grass strip up to the pavement.
    ob=bpy.data.objects['北区 · 林带、边庭与交通岛']
    bm=bmesh.new();bm.from_mesh(ob.data)
    m=ob.matrix_world;rm=set()
    for f in bm.faces:
        if ob.data.materials[f.material_index].name!='hedge':continue
        a,c,z=m@f.calc_center_median()
        if abs(c-Y(1102))<.02 and abs(a-X(637.5))<.02:
            rm.update(f.verts)
    if len(rm)==8:
        bmesh.ops.delete(bm,geom=list(rm),context='VERTS')
        bm.to_mesh(ob.data);ob.data.update()
        group('新华书店 · 绿篱缺口与北侧步道')
        for a,b1 in ((X(517),x-1.85),(x+1.85,X(758))):
            block((a+b1)/2,Y(1102),.106,b1-a,.93,.614,'hedge')
    else:
        raise RuntimeError('Unexpected north hedge: '+str(len(rm)))
    bm.free()
    f=Wall(x,y,hw*2,2)
    b=f.b
    b(0,2.07,.102,hw*2+.18,4.08,.106,'pave')
    b(0,4.794,.110,3.7,1.378,.114,'pave')
    for s in (-1,1):b(s*1.855,4.793,.161,.095,1.377,.085,'granite')
    # Three treads. Isolate the walkable upper step from the solid walls.
    flush()
    group('新华书店 · 花岗石踏步')
    for i in range(3):
        d=1.995-i*.335
        b(0,d*.5,.209+i*.109,11.54-.082*i,d,.11,'granite')
        b(0,d-.019,.252+i*.109,11.54-.082*i,.059,.021,'sill')
    step=flush();step['nav']='steps'
    group('新华书店 · 红砖门垛与奶白嵌带')
    b(0,.073,2.431,hw*2,.152,3.93,'brick')
    b(0,.101,.277,hw*2,.282,.403,'stone')
    # Light-coloured stone bands between first-storey brick quoins.
    for u in (-6.817,-4.052,-1.334,1.334,4.052,6.817):
        b(u,.219,1.949,.614,.258,2.97,'brick')
        b(u,.252,.671,.629,.268,.371,'granite')
        for j in range(3):
            b(u,.281,1.056+.770*j,.623,.163,.392,'cream')
            b(u,.325,1.443+.77*j,.707,.209,.39,'brick')
    def rod(p,q,r,k,nn=8):
        beam(f.pos(*p),f.pos(*q),r,k,nn)
    # Glazed double door leaves, transom, stainless kick plates and
    # colour-coded safety tape: gold in the centre, red on side entries.
    for u in (-2.693,0,5.435):
        w=1.951 if u==0 else 2.024
        a=w/2;alu='#696d6f';low=.484;top=3.154
        b(u,.164,(low+top)/2,w+.107,.028,top-low,'#282b29')
        b(u,.193,2.899,w,.048,.481,'glass2')
        for j in (-1,0,1):
            b(u+a*j,.251,1.836,.066,.095,2.72,alu)
        for j in (-1,1):
            uc=u+a*.5*j
            b(uc,.212,1.555,a-.075,.044,2.138,'glass' if u==0 else 'glass2')
            b(uc,.257,.710,a-.069,.049,.426,alu)
            b(uc,.278,.706,a-.169,.023,.332,'#858787')
            b(uc,.242,1.758,a-.067,.013,.109,'#efc749' if u==0 else '#ba2030')
            for m in (-1,0,1):
                b(uc+.195*m,.251,1.758,.028,.008,.026,'#fde3c1')
            b(uc,.269,2.511,a-.194,.042,.056,alu)
            rod((u+j*.113,.386,1.166),(u+j*.113,.386,1.742),.018,'steel',10)
            for h in (1.198,1.713):
                rod((u+j*.113,.249,h),(u+j*.113,.386,h),.018,alu)
            for h in (.716,2.289):
                rod((u+j*(a-.031),.300,h),(u+j*(a-.031),.300,h+.114),.023,'steel')
        for z in (.513,.929,2.634,3.160):
            b(u,.255,z,w+.087,.104,.069,alu)
        b(u,.396,.487,w+.093,.441,.019,'steel')

    # Side windows with raised pale lintels, a pair of folded curtains.
    for u in (-5.435,2.693):
        b(u,.236,.703,2.101,.184,.486,'stone')
        b(u,.243,1.061,2.098,.218,.234,'brick')
        b(u,.267,2.142,2.063,.047,2.016,'glass1')
        for si in (-1,1):
            for k in range(7):
                b(u+si*(.963-k*.05),.296,1.903,.051,.013,1.514,'#b5b8af' if k%2 else '#959990')
        for j in range(4):b(u+(j/3-.5)*2,.333,2.14,.067,.081,2.05,'frame')
        for z in (1.153,2.672,3.142):b(u,.334,z,2.067,.085,.065,'frame')
        b(u,.321,1.105,2.158,.291,.066,'sill')
    for u in (-5.435,-2.693,2.693,5.435):
        b(u,.278,3.247,2.672,.276,.161,'brick')
        b(u,.352,3.62,2.108,.518,.597,'#e5e1d8')
        b(u,.389,3.302,2.178,.485,.054,'sill')
        b(u,.444,3.291,2.01,.277,.033,'steel')
    group('新华书店 · 铝合金雨篷与支撑')
    b(-.195,.951,4.315,7.642,1.601,.064,'#c5d0cd')
    b(-.195,1.721,4.312,7.742,.159,.152,'frame')
    b(-.195,1.793,4.273,7.688,.035,.023,'steel')
    b(-.195,.245,4.221,7.742,.216,.174,'steel')
    for j in range(11):
        u=-3.989+.7588*j
        b(u,.948,4.244,.088,1.531,.137,'frame')
        b(u,.946,4.165,.12,1.554,.03,'steel')
        b(u,.228,4.15,.184,.246,.244,'frame')
        for j in (0,1):
            rod((u,.352,4.125+j*.095),(u,.37,4.125+j*.095),.016,'steel')
    for u in (-2.9,-.88,.477,2.66):
        b(u,1.336,4.155,.352,.232,.071,'steel')
        b(u,1.337,4.111,.29,.193,.029,'lamp')
    group('新华书店 · 胭脂底金字店招')
    b(0,.278,3.636,2.416,.31,1.165,'#893242')
    b(0,.458,3.755,2.388,.061,.885,'#a73347')
    b(0,.462,3.178,2.386,.076,.278,'#f6f3eb')
    b(0,.424,3.031,2.41,.156,.024,'steel')
    # Fit actual font contours instead of relying on the Windows font's
    # EM metrics. Offsets are in façade coordinates, facing north.
    def em(text,h,w,z,font,colr,extrude,depth,sp):
        ob=label(text,*f.pos(0,depth,z),h,colr,pi,font=font,extrude=extrude,spacing=sp)
        ob.data.bevel_depth=.0014
        ob.data.resolution_u=3
        bpy.context.view_layer.update()
        vx,vy,vz=zip(*ob.bound_box)
        if max(vx)-min(vx)>.0001 and max(vy)-min(vy)>.0001:
            ob.scale.x=w/(max(vx)-min(vx))
            ob.scale.y=h/(max(vy)-min(vy))
            ob.location.x+=(max(vx)+min(vx))*.5*ob.scale.x
            ob.location.z-=(max(vy)+min(vy))*.5*ob.scale.y
    em('新华书店',.587,1.966,3.771,'simkai.ttf','gold',.017,.515,1.19)
    em('XINHUA  BOOKSTORE',.134,1.648,3.174,'arialbd.ttf','#253037',.005,.508,1.05)

    # Narrow outdoor condensers and brown under-window boxes on both sides.
    group('新华书店 · 机组与窗下柜')
    for u in (1.633,4.252):
        for s in (-.171,.171):
            b(u+s,.738,.515,.072,.506,.053,'steel')
        b(u,.739,.924,.504,.471,.787,'#cbd5d6')
        b(u-.072,.986,.927,.274,.035,.706,'#435059')
        for j in range(13):
            b(u-.072,1.006,.611+.052*j,.288,.024,.019,'#abb8bd')
        b(u+.161,.989,1.156,.094,.027,.035,'#49829c')
        rod((u+.26,.743,1.16),(u+.369,.737,1.16),.023,'frame')
        rod((u+.369,.737,1.16),(u+.4,.27,1.068),.023,'frame')
    for u in (-5.192,-4.197,2.498,3.493):
        b(u,.632,.67,.951,.549,.366,'#ac8864')
        b(u,.646,.865,.997,.595,.044,'#bba78d')
        b(u,.914,.666,.881,.018,.292,'#bc9874')
    flush()
    print('Xinhua Bookstore: north entry centre',x,y+.26,'walk to',x,207.16,flush=True)
bookstore()
