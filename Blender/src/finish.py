"""Physically scaled, restrained fine wear on otherwise even procedural surfaces."""
from core import *
from random import Random
from landmarks import line
R=Random(49183)
def wear(k,texture,size,weight,gain,rough=0.,bump_strength=.2,distance=.025):
    if k not in cache:return
    mat=cache[k];nt=mat.node_tree;b=nt.nodes.get('Principled BSDF')
    if not b:return
    def value(s):return s.links[0].from_socket if s.links else tuple(s.default_value)
    base=b.inputs['Base Color'];old=value(base)
    p=node(nt,'ShaderNodeNewGeometry',-1580,-1260).outputs['Position']
    scl=node(nt,'ShaderNodeVectorMath',-1330,-1230,operation='SCALE')
    connect(nt,p,scl.inputs[0]);scl.inputs['Scale'].default_value=1/size
    tx=node(nt,'ShaderNodeTexImage',-1060,-1200,projection='BOX',projection_blend=.35)
    tx.image=bpy.data.images.load(str(ROOT/'assets'/(texture+'.jpg')),check_existing=True)
    connect(nt,scl.outputs[0],tx.inputs['Vector'])
    g=node(nt,'ShaderNodeRGBToBW',-690,-1210);connect(nt,tx.outputs[0],g.inputs[0]);g=g.outputs[0]
    power=mathnode(nt,'MULTIPLY',g,gain,-503,-1130)
    factor=mathnode(nt,'MINIMUM',power,2.22,-302,-1110)
    shade=mix(nt,weight,old,factor,15,-899,'MULTIPLY')
    if k in ('road','brick','tile','tileDark','granite','pave','stone','white','cream','sill','concrete'):
        # gradual darkening near the ground and rain marks
        sep=node(nt,'ShaderNodeSeparateXYZ',-1330,-1540)
        connect(nt,p,sep.inputs[0]);z=sep.outputs['Z']
        if k in ('brick','white','cream','sill','granite','stone','concrete'):
            h=mathnode(nt,'MULTIPLY',z,.9,-1110,-1597,True)
            shade=mix(nt,.38,shade,mix(nt,h,'#5c524a','#ffffff',-454,-1456),305,-918,'MULTIPLY')
        vec=node(nt,'ShaderNodeVectorMath',-1320,-1810,operation='MULTIPLY')
        connect(nt,p,vec.inputs[0]);vec.inputs[1].default_value=(1.3,1.36,.103)
        pat=noise(nt,vec.outputs[0],1.16,-1090,-1810,4.,.61)
        stains=mathnode(nt,'MULTIPLY',mathnode(nt,'SUBTRACT',pat,.55,-779,-1844),4.64,-575,-1776,True)
        shade=mix(nt,.31,shade,mix(nt,stains,'#ffffff','#776756',-339,-1645),553,-1004,'MULTIPLY')
    connect(nt,shade,base)
    if rough:
        r=mathnode(nt,'ADD',rough,mathnode(nt,'MULTIPLY',power,.135,220,-1356),426,-1364,True)
        connect(nt,r,b.inputs['Roughness'])
    oldn=b.inputs['Normal']
    if bump_strength:
        bm=node(nt,'ShaderNodeBump',580,-1570)
        if oldn.is_linked:connect(nt,value(oldn),bm.inputs['Normal'])
        bm.inputs['Distance'].default_value=distance;bm.inputs['Strength'].default_value=bump_strength
        connect(nt,g,bm.inputs['Height']);connect(nt,bm.outputs[0],oldn)
    b.location=(1010,237);nt.nodes.get('Material Output').location=(1340,202)
def glazing(k):
    if k not in cache:return
    nt=cache[k].node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.093 if k!='curtain' else .23
    bs.inputs['Metallic'].default_value=.54 if k!='curtain' else .12
    base=bs.inputs['Base Color']
    prev=base.links[0].from_socket if base.is_linked else tuple(base.default_value)
    geo=node(nt,'ShaderNodeNewGeometry',-1670,754);pos=geo.outputs['Position']
    sep=node(nt,'ShaderNodeSeparateXYZ',-1390,824);connect(nt,pos,sep.inputs[0])
    x,y,z=sep.outputs[0],sep.outputs[1],sep.outputs[2]
    if k!='teal':
        # subtle dark bands, interrupted blinds and differing specular panels
        q=mathnode(nt,'ADD',x,y,-1220,900)
        u=mathnode(nt,'FLOOR',mathnode(nt,'MULTIPLY',q,1.54,-1020,939),0.,-830,920)
        v=mathnode(nt,'FLOOR',mathnode(nt,'MULTIPLY',z,.28,-1020,780),0.,-830,755)
        vec=node(nt,'ShaderNodeCombineXYZ',-624,847)
        connect(nt,u,vec.inputs['X']);connect(nt,v,vec.inputs['Z'])
        n=node(nt,'ShaderNodeTexWhiteNoise',-482,860);connect(nt,vec.outputs[0],n.inputs['Vector'])
        tint=mix(nt,n.outputs[0],'#6f7379','#faf9ee',-315,806)
        a=mix(nt,.54,prev,tint,-124,864,'MULTIPLY')
        connect(nt,a,base)
    else:
        bs.inputs['Base Color'].default_value=col('#268078')
def apply():
    for k in ('glass','glass1','glass2','curtain','teal'):glazing(k)
    wear('road','asphalt_02',4.9,.55,9.2,.6,.44,.023)
    wear('grass','aerial_grass_rock',8.1,.77,8.83,.69,.54,.078)
    wear('dry','brown_mud_leaves_01',4.,.57,10.4,.72,.57,.092)
    wear('soil','brown_mud_leaves_01',2.7,.73,10.9,.6,.51,.081)
    wear('granite','concrete_floor_02',1.72,.234,7.9,.53,.64,.037)
    wear('pave','concrete_floor_02',7.15,.162,7.5,.47,.26,.019)
    wear('pavers','concrete_floor_02',4.12,.35,7.3,.64,.35,.028)
    for k in ['stone','sill','cream','white','concrete','marble']:
        wear(k,'concrete_wall_004',2.51,.79,5.68,.55,.29,.033)
    wear('brick','concrete_wall_004',3.63,.84,5.43,.478,.48,.029)
    for k in ('tile','tileDark'):
        wear(k,'concrete_floor_02',5.5,.193,6.94,.46,.18,.016)
    for k in ('sport','sport2','track','turf','turf2'):
        wear(k,'concrete_floor_02',8.7,.176,7.16,.66,.25,.023)
    for k in ('hedge','privet','russet'):
        wear(k,'brown_mud_leaves_01',2.13,.55,11.72,.66,.42,.104)
def leafpatch(x,y,z,r,mat):
    c=R.random()*tau;dx=cos(c)*r;dy=sin(c)*r
    face([(x-dx,y-dy,z-.028),(x+.5*dy,y-.5*dx,z+.024),(x+dx,y+dy,z+.059),
        (x-.57*dy,y+.57*dx,z+.001)],mat)
def city_detail():
    zone('10 · 南门与中心广场')
    group('草丛 · 校名石')
    colors=['#25432a','#426535','#647338','#4a792d','#8a813d','#78843a','#827848','#486123']
    for j in range(24400):
        x=R.uniform(-8.14,8.14);y=R.uniform(-103.23,-96.61)
        a=R.random()*tau;h=R.uniform(.025,.093);w=R.uniform(.009,.022)
        dx=sin(a)*w;dy=cos(a)*w
        face([(x-dx,y-dy,.232),(x+dx,y+dy,.232),(x+.015+.02*cos(a),y+.015*sin(a),.232+h)],R.choice(colors))
    # incised joints dividing the pale granite apron blocks
    for i in range(-9,10):
        block(i*.867,-103.312,.146,.014,.104,.017,'stone')
    for x in (-8.246,8.246):
        for j in range(7):block(x,-96.875-.93*j,.146,.174,.016,.017,'stone')
    group('花坛 · 嫩叶轮廓')
    for s in (-1,1):
        for j in range(4300):
            y=R.uniform(-80.6,-44.5);x=s*R.uniform(9.2,9.71)
            if y<-75.6:z=.565
            elif y>-50.64:z=.444
            else:z=.352
            leafpatch(x,y,z,R.uniform(.034,.13),'russet' if y>-50.64 else R.choice(['hedge','privet']))
        for j in range(3900):
            x=R.uniform(-9.68,9.68);y=R.uniform(-80.72,-75.61)
            leafpatch(x,y,.575,R.uniform(.046,.146),R.choice(['#466423','#5a7b27','#6f8931','privet']))
        # Red diamond screens have a narrow footprint of clipped shrubs
        block(s*24.68,-71.814,.087,1.6,14.48,.169,'sill')
        block(s*24.81,-71.814,.244,1.29,14.156,.342,'privet')
        for i in range(53):
            xx=s*R.uniform(24.5,25.5);yy=R.uniform(-78.41,-64.91)
            for j in range(19):leafpatch(xx+R.uniform(-.12,.12),yy+R.uniform(-.16,.16),.574,.136,'hedge')
    for i in range(9):
        line((-22.21,-92.1+i*5.457),(22.21,-92.1+i*5.457),.015,.082,.005,'#a39a8b')
    for u in [-18,-12,12,18]:
        line((u,-95.1),(u,-44.1),.013,.081,.006,'#aca194')
    for i in range(1790):
        t=R.random()*tau;r=R.uniform(1.,1.046)
        x=46.6*r*cos(t);y=28.5*r*sin(t)
        if R.random()<.83 and abs(x)<24:continue
        leafpatch(x,y,.066,R.uniform(.03,.114),R.choice(['#90662b','#6e622d','#a36420','#ab955d']))
    flush()


def floor_wear():
    from core import X,Y
    # Preserve the camera's window through the foreground tree crowns to the tower.
    a=Vector((X(493),Y(1057)));b=Vector((X(575.4),Y(1165)));v=b-a
    for o in list(layer('林木 · 秋色').all_objects):
        f=Vector(o.location[:2])-a
        t=v.dot(f)/v.length_squared
        d=abs(v.x*f.y-v.y*f.x)/v.length
        if 0<t<.91 and d<o.scale.z*.28+t*2.8 and o.scale.z>2.2+t*6.77:
            o.scale*=(2.2+t*6.77)/o.scale.z
    group('林径 · 风落松针与秋叶')
    for n in range(4780):
        if n<2202:
            x=X(316)+R.gauss(0,3.28);y=Y(1680)+R.uniform(-12.46,7.95)
            z=.174 if abs(x-X(316))<1.172 else .111
        elif n<3866:
            x=X(1010)+R.uniform(-7.49,7.49);y=Y(1154)+R.uniform(-8.,6.)
            z=.217
        else:
            x=X(279)+R.uniform(-6.3,6.3);y=Y(1654)+R.uniform(-7.,5.)
            z=.194
        # Keep litter on the ground, with a folded midrib and fine stem.
        radius=R.uniform(.023,.081);m=R.choice(['#895024','#5b3e20','#c29a43','#996628','#b88826','#81501f'])
        t=R.random()*tau;dx=radius*cos(t);dy=radius*sin(t)
        zz=z+(.013 if n<2202 else .016)
        def pt(a,b,c):return (x+a*dx-b*dy,y+a*dy+b*dx,zz+c)
        bend=R.uniform(.002,.016);s=R.uniform(.28,.58)
        for side in (-s,s):
            face([pt(-1,0,.004),pt(-.25,0,0),pt(-.24,side,.006),pt(-.7,.74*side,.005)],m)
            face([pt(-.25,0,0),pt(1,0,bend),pt(.38,.78*side,.005),pt(-.24,side,.006)],m)
        face([pt(-1.4,0,.005),pt(-.83,-.03,.004),pt(-.83,.03,.004)],m)
    group('北苑 · 花叶')
    for j in range(10680):
        r=R.uniform(1.21,7.34);a=R.uniform(0,tau)
        k=floor((a-.074*sin(r*.36)-.036*r)*6/pi)%12
        m=('privet','russet','hedge','privet','russet','privet')[k%6]
        x,y=X(718)+r*cos(a),Y(1007)+r*sin(a)
        leafpatch(x,y,.635+.057*(k%3),R.uniform(.042,.162),m)
    flush()
