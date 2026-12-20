"""Pingdu Walk v3: two identifiable entrances on the L-shaped dining wings and a paved route in front of 永進無止.
Apply once to a freshly opened v2 scene; callers own saving, mesh exports and navigation.
"""
import bpy,bmesh
from core import *
from north import Wall
from random import Random
def _dining_v3():
    cache.update({m.name:m for m in bpy.data.materials})
    obj=bpy.data.objects
    def cull(name,f):
        o=obj.get(name)
        if not o:return
        bm=bmesh.new();bm.from_mesh(o.data);M=o.matrix_world
        hit=[v for v in bm.verts if f(*(M@v.co))]
        if hit:bmesh.ops.delete(bm,geom=hit,context='VERTS')
        bm.to_mesh(o.data);bm.free();o.data.update()
    # The V2 north fascia had just two characters. Keep its brick piers,
    # overhead glass slot and entire six-riser flight; match the new facade to those.
    for ch in ('餐','厅'):
        o=obj.get(ch)
        if o and abs(o.location.y-283.17)<.1:bpy.data.objects.remove(o,do_unlink=True)
    # Clear V2's ornamental railing of hedge across the secondary door.
    cull('北区 · 林带、边庭与交通岛',lambda x,y,z: -28.6<x<-27.2 and (abs(y-219.226)<.04 or abs(y-272.312)<.04) and z<.74)
    # Make the landing an unobstructed pedestrian route. Components here belong
    # to the single bicycle and motor-vehicle batch, not to the original buildings.
    cull('门外石墩 · 校内自行车',lambda x,y,z:-14<x<19 and 274<y<284)
    # Remove the narrow visor and cheek slabs that belonged to the old single door.
    cull('北区 07  ·  餐厅后勤与三个屋面小塔',lambda x,y,z:
        -32.409<x<-30.2 and 247.50<y<251.36 and ((5.95<z<6.84 and x<-30.4) or z<.465))
    zone('30 · 高塔与北区')
    xw=X(616);yw=Y(981.5)-((S(103)-1.08)/10)*.5
    xN,yN=X(684.5),Y(894)
    N=Wall(xN,yN,65.77,0)
    W=Wall(xw,yw,39.62,1)
    silver='#c5c3b5';dark='#243639';oxide='#864534';green='#183d38'
    def doors(f,n,z,floorName):
        b=f.b
        group(floorName+' · 多联钢框双扇门与门楣')
        span=1.91
        w=n*span
        # A glass and aluminium curtain wall viewed within the shelter of the brick lintel.
        b(0,.259,z+1.874,w+.23,.18,3.765,'dark')
        for i in range(n):
            u=(i-(n-1)*.5)*span
            b(u,.376,z+3.010,span-.054,.05,1.067,'glass1')
            b(u,.409,z+3.03,span-.019,.044,.04,'steel')
            b(u,.43,z+3.01,.048,.06,1.09,'steel')
            for t in [-1,1]:
                cx=u+.464*t
                b(cx,.373,z+1.215,.91,.054,2.419,'glass2' if i%3 else 'glass')
                for m in [-1,1]:
                    b(cx+.425*m,.43,z+1.201,.059,.059,2.373,silver)
                for h0,h in ((.145,.249),(.955,.053),(2.377,.087)):
                    b(cx,.441,z+h0,.833,.087,h,'steel')
                b(cx,.46,z+1.272,.821,.024,.095,'red')
                b(cx,.468,z+1.275,.781,.018,.013,'#f5d0a6')
                # Horizontal door closers and U-shaped handles.
                b(cx+t*.229,.48,z+2.31,.317,.078,.087,'frame')
                for v in [.81,1.428]:
                    b(cx-t*.309,.526,z+v,.031,.185,.033,'brass')
                beam(f.pos(cx-t*.309,.602,z+.809),f.pos(cx-t*.309,.602,z+1.449),.021,'brass',8)
                for v in (.43,1.912):
                    b(cx+t*.432,.48,z+v,.041,.035,.138,'brass')
            b(u,.477,z+2.705,.819,.074,.367,green)
            b(u,.519,z+2.714,.767,.015,.011,'gold')
            b(u,.522,z+2.716,.037,.018,.208,'gold')
            b(u,.476,z+.024,span-.007,.279,.058,'stone')
        for m in range(n+1):
            b(span*(m-n*.5),.405,z+1.85,.082,.118,3.734,'frame')
        for level,h in ((2.445,.087),(3.639,.189)):
            b(0,.43,z+level,w+.135,.121,h,silver)
        for side in (-1,1):
            b(side*(w/2+.351),.521,z+1.882,.542,1.13,3.84,'brick')
            b(side*(w/2+.351),.527,z+.205,.572,1.198,.416,'stone')
            b(side*(w/2+.351),1.101,z+1.963,.077,.042,3.05,oxide)
        # Inset canopy downlights, fascia drip and soffit screen.
        b(0,1.216,z+3.738,w+1.38,2.064,.127,'cream')
        for k in range(n):
            u=(k-(n-1)/2)*span
            cyl(*f.pos(u,1.53,z+3.657),.15,.051,'steel',12)
            cyl(*f.pos(u,1.53,z+3.627),.112,.014,'lamp',12)
        for k in (-1,1):b(0,1.41+.65*k,z+3.659,w+1.25,.029,.047,'frame')
        b(0,1.191,z+3.876,w+1.59,2.241,.198,'sill')
        b(0,2.31,z+3.864,w+1.71,.076,.113,'steel')
    def plaque(f,title,z,depth):
        # Raised gold characters on enamel, one mesh per face label.
        group(title+' · 入口铭牌与压条')
        b=f.b
        b(0,depth,z,7.9,.11,1.294,dark)
        b(0,depth+.067,z,7.773,.059,1.189,green)
        for s0 in (-1,1):
            b(0,depth+.099,z+s0*.538,7.53,.033,.027,'gold')
            b(s0*3.743,depth+.115,z,.029,.033,1.077,'gold')
            b(s0*3.10,depth+.101,z,1.011,.024,.034,'brass')
            for j in (.403,-.405):
                beam(f.pos(s0*3.595,depth+.102,z+j),f.pos(s0*3.595,depth+.142,z+j),.024,'brass',8)
        label(title,*f.pos(0,depth+.188,z+.031),.893,'gold',f.rot,font='msyhbd.ttc',extrude=.047,spacing=1.36)
    doors(N,6,.883,'北餐厅')
    plaque(N,'北餐厅',5.57,1.849)
    group('北餐厅 · 侧门高窗与柱脚')
    for side in (-1,1):
        N.b(side*8.031,.289,2.855,2.99,.079,3.71,'glass1')
        for j in range(5):N.b(side*(6.505+j*.764),.356,2.85,.046,.088,3.79,'frame')
        for h in (1.01,1.769,2.339,3.41,4.697):N.b(side*8.03,.378,h,3.13,.083,.056,'frame')
        N.b(side*8.02,.353,.956,3.141,.133,.139,'sill')
    # Rebuild the entrance on the long east-facing facade of the western leg.
    group('西餐厅 · 东向入口两侧红砖贴面')
    W.b(0,.134,3.113,10.62,.089,6.042,'brick')
    W.b(0,.168,.373,10.827,.172,.548,'stone')
    W.b(0,.679,5.2,10.746,1.89,1.596,'brick')
    for side in (-1,1):
        W.b(side*4.814,.66,2.372,.886,1.297,4.621,'brick')
        W.b(side*4.815,.682,.592,.96,1.36,1.078,'stone')
    W.b(0,1.02,6.125,11.1,2.337,.273,'cream')
    W.b(0,1.047,6.284,11.28,2.403,.087,'sill')
    doors(W,4,.608,'西餐厅')
    plaque(W,'西餐厅',5.222,1.719)
    group('西餐厅 · 入口台阶')
    for i in range(5):
        depth=3.83-.32*i
        h=.176+i*.108
        W.b(0,depth*.5,h-.065,11.49-i*.013,depth,.13,'sill')
        W.b(0,depth-.018,h+.002,11.478-i*.013,.078,.012,'stone')
    flush()
    obj['西餐厅 · 入口台阶']['nav']='steps'
    group('西餐厅 · 西侧步道与两段绿篱')
    for lo,hi in [(219.224,242.619),(256.244,272.314)]:
        block(-27.881,(lo+hi)/2,.102,1.291,hi-lo,.616,'hedge')
    box(-24.379,yw,.069,9.41,12.525,.069,'pave')
    for t in [-1,1]:box(-24.383,yw+t*6.319,.104,9.407,.136,.141,'stone')
    flush()


    # Reconstruct the east-west lane from the marking visible in the supplied photo.
    # It narrows past the existing art-building terrace and widens into the eastern junction.
    # The old detached yellow marks and paver step in the same place are removed, not covered.
    zone('11 · 铺地与道路')
    cull('东园 · 永進無止景石与绿带步道',lambda x,y,z: y<150.28 and z<.246)
    # The long rectangular hedges run through both intersections in V2.
    # Shorten the end caps of those strips, preserving all of their other faces.
    def trim(name,mats,xLo,xHi,yOld,yNew):
        o=obj.get(name)
        if not o:return
        d=o.data;matrix=o.matrix_world;toLocal=matrix.inverted()
        vids={i for p in d.polygons if d.materials[p.material_index].name in mats for i in p.vertices}
        for i in vids:
            v=matrix@d.vertices[i].co
            if xLo<v.x<xHi and abs(v.y-yOld)<.065:
                v.y=yNew;d.vertices[i].co=toLocal@v
        d.update()
    trim('北区 · 林带、边庭与交通岛',{'hedge'},41.4,43.25,144.223,149.68)
    trim('东岸 · 水杉路',{'hedge','cream'},149.1,152.02,150.386,135.82)
    # Keep the west-junction lantern intact; pole, foot and bent arm move together.
    lantern=obj.get('北区 · 林带、边庭与交通岛')
    if lantern:
        matrix=lantern.matrix_world;local=matrix.inverted()
        for v in lantern.data.vertices:
            p=matrix@v.co
            if 37.96<p.x<41.01 and 144.02<p.y<144.44:
                p.y+=5.97;v.co=local@p
        lantern.data.update()
    trail=obj.get('东园 · 林间石径与两座纪念广场')
    if trail:
        for v in trail.data.vertices:
            x,y,z=trail.matrix_world@v.co
            if 128<x<140 and y<149.35:
                v.co.z-=max(0,z-.132)
        trail.data.update()
    # Samples in metres from the actual scene. Relocate only trees that occupy
    # the new through lane or the entry cut through the existing hedge.
    for ob in layer('林木 · 秋色').all_objects:
        x,y,z=ob.location
        if 83<x<146 and 143.4<y<145.6:
            ob.location.y=152.3+.37*sin(x*.82)
            if 123<x<131:ob.location.x-=2.04;ob.location.y+=3.12
            if 130<x<137:ob.location.x+=3.696;ob.location.y+=2.17
            if 107<x<110:ob.location.x+=1.87;ob.location.y-=.96
        if 40<x<45 and 138<y<149.7:
            ob.location.x+=4.41;ob.location.y=151.22+.4*sin(x)
        if 148<x<152 and 139<y<149:
            ob.location.x=79.47 if y>143 else 74.23;ob.location.y=152.22
        if 148<x<150 and 149<y<150:ob.location.y+=1.06
        if 150<x<152 and 135.55<y<136.16:ob.location.y-=.77
        if -29.1<x<-25 and 242.31<y<256.55:
            ob.location.y=257.422+(x+28.5)*1.67 if y>248 else 242.331
    if 'asphalt' not in cache:
        bitumen=material('road').copy()
        bitumen.name='asphalt'
        bitumen.diffuse_color=col('#35343b')
        cache['asphalt']=bitumen
        # Darken the rough Cycles road material while retaining its existing grain.
        if bitumen.use_nodes:
            nt=bitumen.node_tree
            bsdf=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if bsdf:
                base=bsdf.inputs['Base Color']
                if base.is_linked:
                    src=base.links[0].from_socket
                    gain=nt.nodes.new('ShaderNodeMixRGB')
                    gain.blend_type='MULTIPLY'
                    gain.inputs[0].default_value=1
                    gain.inputs[2].default_value=(.47,.469,.505,1)
                    nt.links.new(src,gain.inputs[1]);nt.links.new(gain.outputs[0],base)
                else:base.default_value=col('#35343b')
    def smooth(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    def north_edge(t):
        return 149.50-.23*smooth((t-125)/8)
    def south_edge(t):
        return (141.021+2.884*smooth((t-48)/19)-2.355*smooth((t-86.1)/15)
                -1.543*smooth((t-113.85)/9)-1.721*smooth((t-124)/8)-2.12*smooth((t-133)/12))
    def mid(t):return (south_edge(t)+north_edge(t))*.5
    # Thin line strips share edges at turns; individual road faces have no coplanar overlap.
    def ribbon(x0,x1,f0,f1,z,m,ds=.79):
        n=max(1,ceil((x1-x0)/ds))
        x=x0
        for i in range(n):
            q=x0+(x1-x0)*(i+1)/n
            face([(x,f0(x),z),(q,f0(q),z),(q,f1(q),z),(x,f1(x),z)],m)
            x=q
    group('永進無止 · 树荫黑沥青主路')
    deck=.174
    # Only project a few cm above the existing textured road at both junctions.
    ribbon(40.467,154.71,south_edge,north_edge,deck,'asphalt')
    for x in (40.467,154.71):
        face([(x,south_edge(x),.04),(x,north_edge(x),.04),(x,north_edge(x),deck),(x,south_edge(x),deck)],'asphalt')
    for f in (south_edge,north_edge):
        for i in range(145):
            a=40.467+i*(154.71-40.467)/145;b=a+(154.71-40.467)/145
            face([(a,f(a),.036),(b,f(b),.036),(b,f(b),deck),(a,f(a),deck)],'asphalt')
    group('永進無止 · 中心黄虚线与白色路缘线')
    for i in range(16):
        x=43.302+6.39*i
        ribbon(x,x+2.976,lambda q:mid(q)-.072,lambda q:mid(q)+.072,deck+.009,'amber',.496)
    edges=[(north_edge,-1,[(43.06,57.24),(62.22,98.56),(102.32,129.78),(134.94,147.91)]),
           (south_edge,1,[(45.06,63.7),(87.75,101.92),(113.71,125.77)])]
    for fn,sign,pairs in edges:
        for lo,hi in pairs:
            ribbon(lo,hi,lambda x:fn(x)+sign*.40-.055,lambda x:fn(x)+sign*.40+.055,deck+.008,'mark')
            seg=ceil((hi-lo)/1.43)
            for j in range(seg):
                a=lo+j*(hi-lo)/seg;b=lo+(j+1)*(hi-lo)/seg
                y0=fn(a);y1=fn(b)
                r=atan2(y1-y0,b-a)
                box((a+b)*.5,(y0+y1)*.5,.191,hypot(b-a,y1-y0)-.014,.194,.184,'sill',r)
    for i in range(8):
        xx=142.22+i*.831
        box(xx,mid(xx),deck+.008,.409,7.532,.018,'mark')
    # Provide the paved walking strip at the foot of the inscription and along its hedge.
    group('永進無止 · 路口铺地和界石')
    box(130.9,150.491,.15,7.71,2.47,.055,'pave')
    for i in range(11):box(127.185+i*.73,150.126,.187,.721,.16,.126,'granite')
    # Roadside drain and leaf litter, limited to the edges of the lane.
    group('永進無止 · 侧沟与路边落叶')
    for xx in [58,77.55,99.43,119.83,139.34]:
        yy=north_edge(xx)-.259
        box(xx,yy,.178,.76,.208,.02,'dark')
        for j in range(13):box(xx-.337+j*.056,yy,.19,.027,.198,.013,'steel')
    rd=Random(1222)
    for i in range(174):
        xx=rd.uniform(78,142);yy=north_edge(xx)-.17-rd.random()**2*1.79
        if 129.1<xx<135.05:continue
        a=rd.random()*tau
        l=rd.uniform(.029,.083)
        face([(xx+cos(a)*l,yy+sin(a)*l,.186),
              (xx+.36*sin(a)*l,yy-.36*cos(a)*l,.193),
              (xx-cos(a)*l*.78,yy-sin(a)*l*.78,.187),
              (xx-.48*sin(a)*l,yy+.48*cos(a)*l,.194)],
              rd.choice(('#bf7b34','#996837','#deaa48','#984327')))
    flush();bake_labels()
    bpy.context.view_layer.update()
    print('V3 DINING / North',xN,yN,'West',xw,yw,'Road 40.467–154.71',flush=True)

_dining_v3()
