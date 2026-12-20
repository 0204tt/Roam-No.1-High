"""Pingdu No.1 • real-world metres; X east, Y north. Geometry batches preserve building identity."""
import bpy, os, random
from math import *
from mathutils import Vector
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
def X(u):return (u-700)/2.6
def Y(v):return (1635-v)/2.6
def S(pixels):return pixels/2.6
def P(u,v):return X(u),Y(v)
def col(c):
    if not isinstance(c,str):return c
    def lin(x):return x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4
    return tuple(lin(int(c.lstrip('#')[j:j+2],16)/255.) for j in (0,2,4))+(1.,)
def layer(name):
    target=bpy.data.collections.get(name)
    if not target:
        target=bpy.data.collections.new(name)
        scene.collection.children.link(target)
    return target
def node(nt,key,x=0,y=0,**kw):
    n=nt.nodes.new(key);n.location=(x,y)
    for k,v in kw.items():setattr(n,k,v)
    return n
def connect(nt,a,b):
    if isinstance(a,bpy.types.NodeSocket):nt.links.new(a,b)
    else:b.default_value=col(a)
def mix(nt,factor,a,b,x,y,mode='MIX',clamp=False):
    m=node(nt,'ShaderNodeMixRGB',x,y,blend_type=mode,use_clamp=clamp)
    for i,v in enumerate((factor,a,b)):connect(nt,v,m.inputs[i])
    return m.outputs[0]
def mathnode(nt,op,a,b,x,y,clamp=False):
    m=node(nt,'ShaderNodeMath',x,y,operation=op,use_clamp=clamp)
    connect(nt,a,m.inputs[0]);connect(nt,b,m.inputs[1]);return m.outputs[0]
def noise(nt,vec,scale,x,y,detail=4.2,rough=.66):
    n=node(nt,'ShaderNodeTexNoise',x,y)
    connect(nt,vec,n.inputs['Vector'])
    for k,v in [('Scale',scale),('Detail',detail),('Roughness',rough)]:n.inputs[k].default_value=v
    return n.outputs['Fac']
def bump(nt,factor,dist,strength,bs,x=-265,y=-250):
    bm=node(nt,'ShaderNodeBump',x,y)
    bm.inputs['Strength'].default_value=strength;bm.inputs['Distance'].default_value=dist
    connect(nt,factor,bm.inputs['Height']);connect(nt,bm.outputs[0],bs.inputs['Normal'])
def bricknt(nt,co,c1,c2,c3,w,h,m,offset,x,y):
    br=node(nt,'ShaderNodeTexBrick',x,y,offset=offset,offset_frequency=2)
    for k,v in [('Vector',co),('Color1',c1),('Color2',c2),('Mortar',c3),('Scale',1.),('Mortar Size',m),('Mortar Smooth',.16),('Brick Width',w),('Row Height',h)]:
        connect(nt,v,br.inputs[k])
    return br
palette={
 'brick':'#b55843','tile':'#ce5540','tileDark':'#a14433','white':'#eeeae0','cream':'#e7d9bf','sill':'#d1c5ad','frame':'#e0e3df','steel':'#8d9699','dark':'#444743','black':'#21211e','glass':'#38505a','glass1':'#495f6c','glass2':'#293941','curtain':'#8e978d','teal':'#156465','stone':'#aaa49a','concrete':'#b3afa5','roof':'#817c77','red':'#c1261b','gold':'#d6a760',
 'pave':'#cdc5b6','pavers':'#ab9079','road':'#565559','mark':'#f5f0dd','amber':'#f3c55c','grass':'#72813d','dry':'#807343','hedge':'#4d6823','privet':'#749228','russet':'#873b2c','soil':'#5d4933','water':'#202c28','pool':'#344c46','gravel':'#978271','marble':'#dfdcca','granite':'#d8c9b5','inscription':'#8c0f0e','track':'#c35343','sport':'#438678','sport2':'#468fa6','turf':'#4e773b','turf2':'#9c9552','brass':'#cca466','solar':'#273441','mesh':'#235347','lacquer':'#995138','flag':'#e8161e','star':'#ffde44','lamp':'#fffae8',
 'cityA':'#d4cec0','cityB':'#b2a79b','cityC':'#c2bdac','cityD':'#c69576','cityW':'#454e55','cityR':'#a56956','hill0':'#4e5a49','hill1':'#52605c','hill2':'#596468',
}
cache={}
def material(k):
    if k in cache:return cache[k]
    basecolor=palette.get(k,k)
    mat=bpy.data.materials.new(k)
    if not basecolor.startswith('#'):raise ValueError('Missing material '+k)
    mat.diffuse_color=col(basecolor)
    mat.use_nodes=True; nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    bs.location=(120,225);nt.nodes.get('Material Output').location=(455,225)
    b=bs.inputs; b['Base Color'].default_value=col(basecolor); b['Roughness'].default_value=.68
    if k in ('glass','glass1','glass2','teal','solar','curtain'):
        b['Metallic'].default_value=.46 if k!='curtain' else .1
        b['Roughness'].default_value=.105 if k!='curtain' else .25
        b['Coat Weight'].default_value=.26
        b['Coat Roughness'].default_value=.075
        co=node(nt,'ShaderNodeNewGeometry',-1400,160).outputs['Position']
        n=noise(nt,co,1.5,-1100,25,2.2)
        bump(nt,n,.052,.19,bs)
        # restrained Venetian blinds and subtle reflected variation
        if k=='curtain':
            w=node(nt,'ShaderNodeTexWave',-1090,470)
            connect(nt,co,w.inputs[0]); w.inputs['Scale'].default_value=3.8
            w.inputs['Distortion'].default_value=.3
            connect(nt,mix(nt,w.outputs[0],'#8b9090','#b9b6a7',-525,370),b['Base Color'])
    elif k in ['frame','gold','brass','steel','red','inscription','black','mesh']:
        b['Metallic'].default_value=.68 if k in ['steel','gold','brass'] else .23
        b['Roughness'].default_value=.31
    elif k in ('tile','tileDark','brick','pave','pavers'):
        geo=node(nt,'ShaderNodeNewGeometry',-1760,480)
        pos=geo.outputs['Position'];split=node(nt,'ShaderNodeSeparateXYZ',-1580,-60);connect(nt,pos,split.inputs[0])
        nx=split.outputs[0];ny=split.outputs[1];nz=split.outputs[2]
        if k in ('tile','tileDark','brick'):
            comb=node(nt,'ShaderNodeCombineXYZ',-1150,280)
            normal=node(nt,'ShaderNodeSeparateXYZ',-1560,860);connect(nt,geo.outputs['Normal'],normal.inputs[0])
            ax=mathnode(nt,'ABSOLUTE',normal.outputs[0],0,-1360,900)
            ay=mathnode(nt,'ABSOLUTE',normal.outputs[1],0,-1360,700)
            swap=mathnode(nt,'GREATER_THAN',ax,ay,-1140,820)
            diff=mathnode(nt,'SUBTRACT',ny,nx,-1590,-710)
            ofs=mathnode(nt,'MULTIPLY',swap,diff,-1360,-590)
            connect(nt,mathnode(nt,'ADD',nx,ofs,-1390,310),comb.inputs[0]);connect(nt,nz,comb.inputs[1])
            vec=comb.outputs[0]
        else:vec=pos
        if k=='brick':vals=('#87392e','#a44f42','#bd9584',.235,.069,.0036,.5)
        elif k=='tile':vals=('#a84036','#c9543d','#923527',.233,.129,.0032,0.)
        elif k=='tileDark':vals=('#9a3024','#b84632','#803126',.233,.129,.003,0.)
        elif k=='pavers':vals=('#997865','#b0907b','#665447',.275,.132,.002,.5)
        else:vals=('#c0b8ad','#d1cabe','#8e847a',.93,.63,.0029,0.)
        br=bricknt(nt,vec,*vals,-920,510)
        n=noise(nt,pos,.24,-1110,-210,6.5)
        grain=noise(nt,pos,37,-1110,-570,3)
        patina=mix(nt,n,'#999a98','#ffffff',-825,-100)
        color=mix(nt,.74,br.outputs[0],patina,-590,420,'MULTIPLY')
        color=mix(nt,.22,color,grain,-355,430,'MULTIPLY')
        connect(nt,color,b['Base Color'])
        if k in ('tile','tileDark'):
            roll=mathnode(nt,'SINE',mathnode(nt,'MULTIPLY',comb.inputs[0].links[0].from_socket,27.,-1280,-870),0,-1050,-860)
            ridges=mathnode(nt,'SUBTRACT',roll,br.outputs['Fac'],-630,-700)
            bump(nt,ridges,.011,.43,bs)
        else:
            relief=mathnode(nt,'SUBTRACT',mathnode(nt,'MULTIPLY',grain,.29,-805,-475),br.outputs['Fac'],-585,-250)
            bump(nt,relief,.009,.42,bs)
        b['Roughness'].default_value=.49 if k.startswith('tile') else .79
    elif k in ['water','pool']:
        g=node(nt,'ShaderNodeNewGeometry',-1310,120)
        v=node(nt,'ShaderNodeVectorMath',-1065,130,operation='MULTIPLY');connect(nt,g.outputs[0],v.inputs[0]);v.inputs[1].default_value=(.75,2.,1.)
        a=node(nt,'ShaderNodeTexNoise',-805,260,noise_dimensions='4D')
        connect(nt,v.outputs[0],a.inputs[0]);a.inputs['Scale'].default_value=1.29
        a.inputs['Detail'].default_value=3.3;a.inputs['Roughness'].default_value=.56
        for j in [1,481]:
            a.inputs['W'].default_value=(j-1)*.003
            a.inputs['W'].keyframe_insert(data_path='default_value',frame=j)
        b['Metallic'].default_value=.32;b['IOR'].default_value=1.333;b['Roughness'].default_value=.073 if k=='water' else .144
        b['Coat Weight'].default_value=.47;b['Coat Roughness'].default_value=.046 if k=='water' else .085
        bump(nt,a.outputs[0],.066 if k=='water' else .093,.112 if k=='water' else .14,bs)
    elif k=='lamp':
        b['Emission Color'].default_value=col(basecolor);b['Emission Strength'].default_value=.27
    elif k in ('flag','star'):
        b['Sheen Weight'].default_value=.21;b['Roughness'].default_value=.49
    else:
        # albedo wear in metre-space, so surfaces cut from the same material meet
        cfg={'road':('#363639','#797578',.27,86,.016),'grass':('#29421d','#7e9253',.62,28,.095),'dry':('#5f5232','#968a50',.46,25,.05),'hedge':('#1b340d','#618127',1.8,23,.108),'privet':('#3e5418','#99af36',2.1,22,.09),'russet':('#471b16','#a74f30',2.,24,.075),'marble':('#c4c2b4','#efece2',1.1,46,.009),'granite':('#938475','#f4e9de',7.1,95,.016),
         'turf':('#366341','#6a864a',.31,72,.023),'turf2':('#737736','#bfa864',.39,72,.025),'track':('#ac3d37','#cd5742',.13,67,.015),'sport':('#337269','#519a89',.18,48,.01),'sport2':('#297899','#57b5ca',.27,48,.01),'soil':('#402e1e','#6d583e',1.,30,.065)}
        if k in cfg or k in ('concrete','sill','stone','roof','cream','white','gravel','mark','amber','lacquer','hill0','hill1','hill2'):
            c=col(basecolor);t=lambda r:tuple(min(v*r,1.) for v in c[:3])+(1.,)
            c1,c2,f,s,d=cfg.get(k,(t(.7),t(1.15),.37,32.,.011))
            geo=node(nt,'ShaderNodeNewGeometry',-1530,410);pos=geo.outputs['Position']
            n=noise(nt,pos,f,-1260,590,6.8,.73)
            n2=noise(nt,pos,s,-1260,190,3.3,.69)
            contrast=mathnode(nt,'MULTIPLY',mathnode(nt,'SUBTRACT',n,.25,-1050,625),2.,-860,620,True)
            diffuse=mix(nt,contrast,c1,c2,-625,530)
            v=mix(nt,.47 if k in cfg else .18,diffuse,n2,-345,495,'MULTIPLY')
            connect(nt,v,b['Base Color']);bump(nt,n2,d,.48,bs)
            b['Roughness'].default_value=.48 if k in ('granite','marble') else .8
            if k in ('hedge','privet','russet','grass'):b['Specular IOR Level'].default_value=.19
    cache[k]=mat;return mat

_target='00 · 构件'
_name='未分类'
_verts=[];_faces=[];_mi=[];_mats={}
def zone(title):
    global _target
    flush();_target=title
def group(name):
    global _name
    flush();_name=name
def flush():
    if not _faces:return
    verts=np.asarray(_verts,dtype=np.float32)
    center=(verts.max(axis=0)+verts.min(axis=0))*.5
    verts-=center
    m=bpy.data.meshes.new(_name); ob=bpy.data.objects.new(_name,m);ob.location=center
    layer(_target).objects.link(ob)
    for k in _mats:m.materials.append(material(k))
    lengths=np.fromiter(map(len,_faces),np.int32)
    m.vertices.add(len(verts));m.vertices.foreach_set('co',verts.ravel())
    n=int(lengths.sum());m.loops.add(n)
    ids=np.fromiter((i for f in _faces for i in f),np.int32,n)
    m.loops.foreach_set('vertex_index',ids)
    m.polygons.add(len(_faces))
    starts=np.empty(len(_faces),np.int32);starts[0]=0;np.cumsum(lengths[:-1],out=starts[1:])
    m.polygons.foreach_set('loop_start',starts)
    m.polygons.foreach_set('material_index',np.array(_mi,np.int32))
    m.polygons.foreach_set('use_smooth',np.zeros(len(_faces),dtype=np.bool_))
    m.update(calc_edges=True)
    _verts.clear();_faces.clear();_mats.clear();_mi.clear()
    return ob
def put(v,f,mat):
    q=len(_verts);_verts.extend(v)
    _faces.extend(tuple(q+j for j in ls) for ls in f)
    _mi.extend([_mats.setdefault(mat,len(_mats))]*len(f))
def face(points3d,mat):
    p=list(points3d);n=len(_verts)
    if len(p)<3:return
    _verts.extend(p);_faces.append(tuple(range(n,n+len(p))));_mi.append(_mats.setdefault(mat,len(_mats)))
_cube=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def box(x,y,z,w,d,h,mat,rot=0):
    a=w*.5;b=d*.5;c=h*.5
    if rot:
        u,v=cos(rot),sin(rot);p=[(x+i*u-j*v,y+i*v+j*u) for i,j in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        verts=[(i,j,k) for k in (z-c,z+c) for i,j in p]
    else:
        l,r=x-a,x+a;t,q=y-b,y+b;o,k=z-c,z+c
        verts=((l,t,o),(r,t,o),(r,q,o),(l,q,o),(l,t,k),(r,t,k),(r,q,k),(l,q,k))
    put(verts,_cube,mat)
def block(x,y,z0,w,d,h,mat,rot=0):box(x,y,z0+h*.5,w,d,h,mat,rot)
def ccw(p):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))>=0
def poly(points2d,z0,h,mat):
    p=list(points2d)
    if p[-1]==p[0]:p.pop()
    if not ccw(p):p=p[::-1]
    n=len(p)
    if not h:face([(x,y,z0) for x,y in p],mat);return
    put([(x,y,z) for z in (z0,z0+h) for x,y in p],[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
def circ(n=24,start=0):
    return [(cos(start+tau*i/n),sin(start+tau*i/n)) for i in range(n)]
def tube(p,q,mat):
    n=len(p)
    if len(q)==1:put(p+q,[tuple(reversed(range(n)))]+[(i,(i+1)%n,n) for i in range(n)],mat);return
    put(p+q,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
def cyl(x,y,z,r,h,mat,n=12,rt=None):
    if rt is None:rt=r
    pts=circ(n)
    tube([(x+i*r,y+j*r,z-h*.5) for i,j in pts],[(x+i*rt,y+j*rt,z+h*.5) for i,j in pts] if rt else [(x,y,z+h*.5)],mat)
def beam(p1,p2,r,mat,n=8):
    a=Vector(p1);b=Vector(p2);v=(b-a).normalized()
    if v.length<.5:return
    l=v.orthogonal().normalized()*r;h=v.cross(l)
    d=[l*i+h*j for i,j in circ(n)]
    tube([tuple(a+i) for i in d],[tuple(b+i) for i in d],mat)
def sphere(x,y,z,rx,ry,rz,mat,n=12):
    k=max(3,n//2);c=circ(n)
    v=[(x,y,z-rz)]+[(x+rx*sin(pi*i/k)*u,y+ry*sin(pi*i/k)*w,z-rz*cos(pi*i/k)) for i in range(1,k) for u,w in c]+[(x,y,z+rz)]
    f=[]
    for j in range(n):
        a=j+1;b=1+(j+1)%n;f.append((0,b,a))
        for i in range(k-2):
            f.append((a,b,b+n,a+n));a+=n;b+=n
        f.append((a,b,len(v)-1))
    put(v,f,mat)
def hip(x,y,z0,w,d,h,mat='tile',rot=0):
    if d>w:w,d=d,w;rot+=pi/2
    c,s=cos(rot),sin(rot)
    def pt(a,b,t):return (x+a*c-b*s,y+a*s+b*c,z0+t)
    a=w/2;b=d/2
    p=[pt(i,j,0) for i,j in [(-a,-b),(a,-b),(a,b),(-a,b)]]
    l=pt(b-a,0,h);r=pt(a-b,0,h)
    if a-b>0.0001:
        put(p+[l,r],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],mat);beam(l,r,.10,mat,8)
    else:put(p+[l],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)],mat)
    for i,j in zip(p,[l,r,r,l]):beam(i,j,.075,mat,8)
def label(text,x,y,z,size,mat,rot=0,font='simkai.ttf',extrude=.015,spacing=1.0):
    t=bpy.data.curves.new(text,'FONT')
    t.font=bpy.data.fonts.load(os.path.join(os.getenv('WINDIR','C:/Windows'),'Fonts',font),check_existing=True)
    t.body=text;t.size=size;t.extrude=extrude;t.bevel_depth=min(size*.004,.005);t.bevel_resolution=1
    t.resolution_u=4;t.space_character=spacing;t.align_x='CENTER';t.align_y='CENTER'
    t.materials.append(material(mat))
    ob=bpy.data.objects.new(text,t);layer(_target).objects.link(ob);ob.location=x,y,z;ob.rotation_euler=pi/2,0,rot
    return ob
def bake_labels():
    # save outlines as meshes, never redistribute local font files
    deps=bpy.context.evaluated_depsgraph_get()
    objs=[o for o in scene.objects if o.type=='FONT']
    for t in objs:
        m=bpy.data.meshes.new_from_object(t.evaluated_get(deps))
        name=t.name;ob=bpy.data.objects.new(name,m);t.users_collection[0].objects.link(ob)
        ob.matrix_world=t.matrix_world.copy()
        old=t.data
        bpy.data.objects.remove(t,do_unlink=True);bpy.data.curves.remove(old)
        ob.name=name
