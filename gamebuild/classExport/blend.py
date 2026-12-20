"""Standalone classroom. Uses only locally generated / user-supplied assets."""
from pathlib import Path
import numpy as np,bpy,math,json,sys,collections
from mathutils import Vector
here=Path(__file__).resolve().parent
dest=here.parents[1]/'Blender'/'一中教室.blend'
data=json.loads((here/'model.json').read_text(encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='一中教室 · 午后的课堂'
s.unit_settings.system='METRIC'
groups={}
def layer(name):
    if name not in groups:
        g=bpy.data.collections.new(name);s.collection.children.link(g);groups[name]=g
    return groups[name]
gheads=['01 · 室内空间','02 · 窗帘与吊灯','03 · 绿板与课件','04 · 讲台与陈设','05 · 课桌椅与纸笔','06 · 课堂同学（示意）','07 · 光照和镜头','08 · 游戏专用阴影贴片']
for k in gheads:layer(k)
groups[gheads[-1]].hide_render=True;groups[gheads[-1]].hide_viewport=True
def raw(ix,dt='<f4'):
    if ix is None:return None
    return np.fromfile(here/('a%d.bin'%ix),dtype=dt)
def load(g):
    v=raw(g['pos']).reshape(-1,3)
    ix=raw(g['tri'],'<u4')
    if ix is None:ix=np.arange(len(v),dtype=np.int32)
    ix=ix.reshape(-1,3).astype('i4')
    uv=raw(g['uv'])
    if uv is None:uv=np.zeros((len(v),2),'f')
    rgb=raw(g['rgb'])
    if rgb is not None:rgb=rgb.reshape(-1,3)
    return v,ix,uv.reshape(-1,2),rgb,raw(g['motion'])
geo=[load(g) for g in data['geometry']]
names=['灰色水磨石','后门 · 出口','后门 · 出口','左板 · 学习目标','右板 · 擦痕','多媒体 · 百年医脉','砺志求真 · 感恩报国','五星红旗','挂钟','一中校训','班级公约','班级奖状','窗外 · 校园','奶黄纱帘','地面接触阴影','桌面接触阴影','桌面接触阴影']
def texname(k):
    return names[k] if k<len(names) else ('练习册 ' if data['textures'][k]['w']==960 else '课本 ')+str(k)
wood='a86740 c28b59 ae713d 925737 c49061 8c6842 cf9962 693b28 dfb67c bc8750 e6c18b ca965e 9d744f 754428 935935 be8753'.split()
metal='b7b2a5 d3b67e 8a7354 7a7e74 a7a896 697578 d4cebb'.split()
mats={}
def material(o):
    hx=o['hex'];k=o['tex'];key=hx,k,o['dyn']
    if key in mats:return mats[key]
    name=texname(k) if k>=0 else '校服与人物配色' if o['dyn'] else ('木纹 ' if hx in wood else '金属 ' if hx in metal else '漫反射 ')+hx
    m=bpy.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=(*o['col'],1)
    nt=m.node_tree;node=nt.nodes.new;link=nt.links.new
    bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.76
    bs.inputs['Specular IOR Level'].default_value=.24
    bs.inputs['Base Color'].default_value=(*o['col'],1.)
    if o['dyn']:
        vc=node('ShaderNodeVertexColor');vc.layer_name='原始配色';vc.location=(-300,160);link(vc.outputs[0],bs.inputs['Base Color'])
        m.diffuse_color=(.046,.103,.088,1.)
    elif k>=0:
        source=data['textures'][k]
        it=node('ShaderNodeTexImage');it.location=(-480,150)
        im=bpy.data.images.load(str(here/('a%d.png'%source['id'])))
        im.name=name;im.pack();im.filepath='//textures/'+name+'.png';it.image=im
        link(it.outputs[0],bs.inputs['Base Color'])
        if o['transparent']:
            link(it.outputs['Alpha'],bs.inputs['Alpha']);m.surface_render_method='DITHERED'
        if k in [5,13,12]:
            link(it.outputs[0],bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value={5:.43,13:1.65,12:.89}[k]
        if k==0:m.diffuse_color=(.29,.268,.233,1.)
        if k in [3,4]:m.diffuse_color=(.014,.065,.046,1)
    elif hx=='f6fcff':
        bs.inputs['Emission Color'].default_value=(.95,.98,1,1);bs.inputs['Emission Strength'].default_value=7.
    elif hx in wood:
        tc=node('ShaderNodeTexCoord');tc.location=(-1350,50)
        mul=node('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(3.9,67,41);mul.location=(-1120,50)
        n=node('ShaderNodeTexNoise');n.location=(-883,50)
        n.inputs['Scale'].default_value=1.91;n.inputs['Detail'].default_value=2.4
        n.inputs['Roughness'].default_value=.4;n.inputs['Distortion'].default_value=.52
        rn=node('ShaderNodeValToRGB');rn.location=(-532,140)
        for e,q,fac in zip(rn.color_ramp.elements,[.23,.79],[.69,1.18]):
            e.position=q;e.color=(*[min(1,c*fac) for c in o['col']],1)
        link(tc.outputs['Object'],mul.inputs[0]);link(mul.outputs[0],n.inputs[0]);link(n.outputs[0],rn.inputs[0]);link(rn.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.45
    elif hx in metal:
        bs.inputs['Metallic'].default_value=.36;bs.inputs['Roughness'].default_value=.44
    mats[key]=m;return m
def identify(o,pt):
    k,hx=o['tex'],o['hex'];x,y,z=pt
    if k in (14,15,16):return 7,texname(k)
    if k in [3,4,5,6,7,8,9,10,11]:return 2,texname(k)
    if k==0:return 0,'地坪 · 灰色水磨石'
    if k in (1,2):return 0,'后门与出口'
    if k in (12,13):return 1,texname(k)
    if -4.66<y<4.12 and .018<z<1.3 and abs(x)<4.27:
        i=min(7,max(1,round((3.45-.283-y)/1.21)+1))
        j=min(4,max(1,round((x+3.3)/2.2)+1))
        return 4,'第 %d 排 · 第 %d 组'%(i,j)
    if z>3.51 and hx=='f1ede4':return 0,'天花与梁'
    if z>2.8 and y<5.33 and abs(x)<4.24:
        return 1,'黑板吊灯' if y>4.6 else '白光平板灯'
    if abs(x)>4.68 or y<-6 or z>3.62:return 0,'墙面与门窗'
    if y>=4.26:
        if abs(x)<1.7 and z<1.5:return 3,'讲台与木平台'
        if abs(x)>3.225:
            return 3,('空调与水杯柜' if x<0 else '打印机与音箱')
        return 2,'绿板与金属框架'
    return 0,'室内结构'
groupsBy=collections.defaultdict(list)
for o in data['items']:
    v,ix,uv,rgb,motion=geo[o['geo']]
    mat=material(o)
    if o['tex']>=0:uv=uv*np.array(data['textures'][o['tex']]['repeat'],dtype=np.float32)
    for mx in o['m']:
        mat4=np.array(mx,np.float32).reshape(4,4).T
        verts=(v@mat4[:3,:3].T+mat4[:3,3])[:,[0,2,1]].copy()
        verts[:,1]*=-1
        if motion is None:
            groupsBy[identify(o,(mat4[0,3],-mat4[2,3],mat4[1,3]))].append((verts,ix,uv,mat,None))
        else:
            osc=motion[::3]
            cuts=np.r_[0,1+np.nonzero(np.diff(osc))[0],len(osc)]
            for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
                i2=ix[(ix[:,0]>=a)&(ix[:,0]<b)]-a
                assert i2.min()>=0 and i2.max()<b-a
                groupsBy[(5,'同学 %02d'%(j+1))].append((verts[a:b],i2,uv[a:b],mat,rgb[a:b]))
for (g,name),rows in groupsBy.items():
    vs=[];ixs=[];uvs=[];ids=[];cs=[];ptr=0;pal=[]
    for v,i,uv,m,rgb in rows:
        if m not in pal:pal.append(m)
        vs.append(v);ixs.append(i+ptr);uvs.append(uv)
        ids.append(np.full(len(i),pal.index(m),'i4'))
        if rgb is not None:cs.append(rgb)
        ptr+=len(v)
    v=np.concatenate(vs);i=np.concatenate(ixs);uv=np.concatenate(uvs);ids=np.concatenate(ids)
    q=v[i];keep=(np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)>1e-10)
    i=i[keep];ids=ids[keep]
    mid=(v.min(axis=0)+v.max(axis=0))/2;v-=mid
    mesh=bpy.data.meshes.new(name)
    mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v.ravel())
    mesh.loops.add(i.size);mesh.loops.foreach_set('vertex_index',i.astype('i4').ravel())
    mesh.polygons.add(len(i));mesh.polygons.foreach_set('loop_start',np.arange(0,i.size,3,dtype='i4'))
    for m in pal:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',ids)
    mesh.update()
    ly=mesh.uv_layers.new(name='课堂投影');ly.data.foreach_set('uv',uv[i].astype('f4').ravel())
    if cs:
        val=mesh.color_attributes.new('原始配色','FLOAT_COLOR','POINT')
        colors=np.column_stack([np.concatenate(cs),np.ones(len(v))]);val.data.foreach_set('color',colors.astype('f4').ravel())
        mesh.polygons.foreach_set('use_smooth',np.ones(len(i),np.bool_))
    if mesh.validate():print('VALIDATION REPAIRED',name)
    ob=bpy.data.objects.new(name,mesh);ob.location=mid;layer(gheads[g]).objects.link(ob)
print('geometry:',len(groupsBy),len(mats),sum(len(m.polygons) for m in bpy.data.meshes),flush=True)

def rig(ob,pos,goal):
    layer(gheads[6]).objects.link(ob)
    ob.location=pos;ob.rotation_euler=(Vector(goal)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return ob
def camera(name,pos,look,lens):
    c=bpy.data.cameras.new(name);c.lens=lens;c.clip_start=.045;c.clip_end=200
    return rig(bpy.data.objects.new(name,c),pos,look)
def area(name,pos,look,w,h,power,c):
    l=bpy.data.lights.new(name,'AREA')
    l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=power;l.color=c
    return rig(bpy.data.objects.new(name,l),pos,look)
s.camera=camera('01 · 后排学生视角',(0,-5.15,1.64),(0,6.1,1.829),21.7)
camera('02 · 右侧过道',(2.21,-.553,1.55),(-1.72,6.03,1.854),22.8)
camera('03 · 课件与绿板',(0,1.19,1.65),(0,6.16,2.102),18.65)
camera('04 · 桌面细节',(-2.21,-4.589,1.4),(-2.977,-3.786,.774),26.)
for yy in [-4.66,-1.48,1.7,4.88]:
    area('奶黄窗帘透光',(-4.56,yy,1.98),(.7,yy+1.46,1.03),2.76,2.57,154,(1,.927,.766))
for yy in [-4.12,-.19,3.42]:
    area('吊灯柔光',(.56,yy,3.12),(.54,yy,.4),2.37,6.22,136,(.94,.968,1.0))
area('绿板洗墙光',(0,4.88,2.88),(0,6.08,1.69),4.3,.29,36,(1,.974,.921))
area('右墙反光',(4.62,-.52,2.49),(-1,.3,1.21),4.89,2.05,46,(1,.894,.73))
world=s.world=bpy.data.worlds.new('午后室内');world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.4,.48,.62,1)
r=s.render;r.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.max_bounces=5
s.cycles.sample_clamp_indirect=4
r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.16
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active;sp.clip_end=400;sp.clip_start=.029
            sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True
            sp.region_3d.view_location=(0,1.2,1.52);sp.region_3d.view_distance=12.81
            sp.region_3d.view_perspective='CAMERA'
s['说明']='依据教室照片和游戏模型制作；教室尺寸为视觉估算，学生为原创示意角色。'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
if 'save' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
if 'proof' in sys.argv:
    pr=bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type='OPTIX';pr.refresh_devices()
    if any(d.type=='OPTIX' for d in pr.devices):
        for d in pr.devices:d.use=(d.type=='OPTIX')
        s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
    s.cycles.samples=8;r.resolution_x=1032;r.resolution_y=580;r.filepath=str(here/'proof.jpg')
    r.image_settings.file_format='JPEG';r.image_settings.quality=90
    bpy.ops.render.render(write_still=True)
