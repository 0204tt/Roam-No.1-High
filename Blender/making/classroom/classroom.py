"""Film insert 27–39 s. Run with portable Blender 4.5 -b -P thisfile -- preview|film."""
import os,bpy,sys
from pathlib import Path
from collections import defaultdict
from math import *
from mathutils import Vector
base=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(base.parents[1]/'src'))
bpy.ops.wm.read_factory_settings(use_empty=True)
import core as C, south as A
render=sys.argv[-1]=='film'
sc=C.scene
sc.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.refresh_devices()
for d in prefs.devices:d.use=(d.type=='OPTIX')
cy=sc.cycles
cy.device='GPU';cy.samples=10 if render else 4;cy.max_bounces=2;cy.diffuse_bounces=1
cy.glossy_bounces=1;cy.transparent_max_bounces=0;cy.denoiser='OPTIX';cy.use_denoising=True
cy.denoising_use_gpu=True;cy.sample_clamp_indirect=3.;cy.use_animated_seed=False
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100;sc.render.resolution_x=1920 if render else 896
sc.render.resolution_y=1080 if render else 504
sc.render.fps=24;sc.render.fps_base=1.;sc.frame_start=1;sc.frame_end=288
sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=14
sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.18
sc.world=bpy.data.worlds.new('Warm cyclorama');sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.77,.81,.91,1);bg.inputs[1].default_value=.74
def lamp(name,src,power,angle,color):
    d=bpy.data.lights.new(name,'SUN');o=bpy.data.objects.new(name,d);sc.collection.objects.link(o)
    d.energy=power;d.color=color;d.angle=radians(angle);o.rotation_euler=Vector(src).to_track_quat('Z','Y').to_euler()
lamp('西南主光',(-.89,-.79,1.15),4.23,4.56,(1,.883,.741))
lamp('天光',(1.6,.55,1.1),.41,16,(1,.944,.848))
data=bpy.data.cameras.new('Orbit');cam=bpy.data.objects.new('Orbit',data);sc.collection.objects.link(cam)
sc.camera=cam;data.type='ORTHO';data.clip_end=700;data.shift_y=-.045
mx,my=C.P(639.5,1452.6)
def smooth(x):
    t=min(1.,max(0.,x));return t*t*(3-2*t)
def ramp(f,a,b):return smooth((f-a)/(b-a))
for f in range(1,289):
    k=ramp(f,1,115);s=ramp(f,99,202);t=ramp(f,190,300);u=ramp(f,1,61)
    a=radians(38-51*k-6*s+49*t);e=radians(30-13.5*k+13*s-5*t)
    data.ortho_scale=80+6*ramp(f,1,32)-19*ramp(f,40,90)+13*ramp(f,91,126)+109*ramp(f,116,180)+4*t
    tgt=Vector((mx,my-1.5,2.8+5.42*ramp(f,1,41)+2.57*ramp(f,93,124)-1.95*s))
    v=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    cam.location=tgt+v*230;cam.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    for prop in ('location','rotation_euler'):cam.keyframe_insert(data_path=prop,frame=f)
    data.keyframe_insert(data_path='ortho_scale',frame=f)

# Capture real, material-assigned south.py parts before core batches meshes.
parts=defaultdict(list);orig_put=C.put;orig_pane=A.Wall.pane
cat=None;idx=1
def pane(self,u,z,*args,**kwargs):
    global cat
    q=self.at(u,0,z)
    cat=('win',max(0,min(3,int((z-A.F)/A.H))),round((q[0]-mx+24)/2.74),round(self.s),round(-self.c))
    orig_pane(self,u,z,*args,**kwargs);cat=None
def collect(v,f,m):
    z0=min(p[2] for p in v);z1=max(p[2] for p in v)
    if idx==3:
        key=('bridge',int(v[0][0]>mx))
    elif cat and idx==1:key=cat
    elif z0>15.745 or m in ('tile','tileDark'):key=('roof',)
    elif z1-z0>4.01 and z0<1.5:
        for j in range(4):
            lo=max(z0,(A.F+j*A.H) if j else -.3);hi=min(z1,A.F+(j+1)*A.H if j!=3 else 16.3)
            if hi-lo<.002:continue
            part=[(x,y,max(lo,min(hi,z))) for x,y,z in v]
            parts[idx,('wall',j)].append((part,f,m))
        return
    else:key=('wall',max(0,min(3,int(((z0+z1)/2-A.F)/A.H))))
    parts[idx,key].append((v,f,m))
def emit(points,m):collect(points,[tuple(range(len(points)))],m)
A.Wall.pane=pane;A.face=emit;C.put=collect
A.R.seed(906)
coords=[(431,1512),(574,1481),(714,1449)]
for idx,(u,v) in enumerate(coords):A._school(u,v,idx+1)
idx=3;A._bridges()
C.put=orig_put;A.Wall.pane=orig_pane

def anim(ob,a,b,dz=0,off=(0,0),mode='bottom'):
    basepos=ob.location.copy()
    bottom=min(v[2] for v in ob.bound_box)
    for f in range(a-1,b+1):
        r=ramp(f,a,b)
        if f<=a:
            ob.scale=(.001,.001,.001);ob.location=(basepos.x,basepos.y,-22)
        else:
            scale=1 if mode=='fall' else r
            q=1 if mode!='fall' else .89+.11*r
            ob.scale=(q,q,scale)
            ob.location=(basepos.x+off[0]*(1-r),basepos.y+off[1]*(1-r),
                         basepos.z+dz*(1-r)+(bottom*(1-scale) if mode=='bottom' else 0))
        ob.keyframe_insert(data_path='scale',frame=f);ob.keyframe_insert(data_path='location',frame=f)

for (i,key),chunks in parts.items():
    C.group(str((i,key)))
    for v,faces,m in chunks:orig_put(v,faces,m)
    ob=C.flush()
    if key[0]=='bridge':anim(ob,191+10*key[1],208+10*key[1],5.,mode='center')
    elif key[0]=='roof':
        a=[174,102,185][i]
        anim(ob,a,a+22,5.9,mode='center')
    elif key[0]=='win':
        j,k,dx,dy=key[1:]
        a=53+round(k*1.76)+4*j
        anim(ob,a,a+14,0.,(1.23*dx,1.23*dy),'center')
    else:
        j=key[1]
        if i==1:
            if j:anim(ob,3+13*(j-1),30+13*(j-1),2.95)
        else:
            a=141+(12 if i==2 else 0)+6*j
            anim(ob,a,a+22,1.8)

# A single unbroken finish front runs west to east across the original shaders.
for name,mat in list(C.cache.items()):
    tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF');b=bs.inputs['Base Color']
    tint='#efe7d7'
    if name in ('dark','stone','roof','steel'):tint='#b9ac98'
    if name in ('tile','tileDark'):tint='#d9c8ae'
    if name in ('glass','glass1','glass2','curtain'):
        tint={'glass':'#63808b','glass1':'#89a3a8','glass2':'#516979','curtain':'#b1b8af'}[name]
    orig=b.links[0].from_socket if b.links else tuple(b.default_value)
    g=C.node(tree,'ShaderNodeNewGeometry');xyz=C.node(tree,'ShaderNodeSeparateXYZ')
    C.connect(tree,g.outputs[0],xyz.inputs[0])
    signed=C.mathnode(tree,'SUBTRACT',xyz.outputs[0],C.mathnode(tree,'MULTIPLY',xyz.outputs[2],.39,0,0),0,0)
    wipe=C.node(tree,'ShaderNodeMapRange');wipe.clamp=True;wipe.interpolation_type='SMOOTHERSTEP'
    C.connect(tree,signed,wipe.inputs[0]);wipe.inputs[3].default_value=1.;wipe.inputs[4].default_value=0.
    for f,p in [(208,mx-113),(272,mx+102)]:
        for j,k in [(1,p-12),(2,p+12)]:
            wipe.inputs[j].default_value=k;wipe.inputs[j].keyframe_insert(data_path='default_value',frame=f)
    C.connect(tree,C.mix(tree,wipe.outputs[0],tint,orig,-45,0),b)

C.group('素台')
C.block(mx,my,-3.,1000,1000,2.3,'#d5c8b1')
for i in range(-32,33):
    C.box(mx+5*i,my,-.695,.043 if i%5 else .067,350,.015,'#bcac98')
    C.box(mx,my+5*i,-.695,350,.043 if i%5 else .067,.015,'#bcac98')
C.flush()
def rounded(x,y,w,d,z,h,r,m):
    pt=[]
    for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for j in range(9):
            t=pi*.5*(i+j/8);pt.append((x+u*(w/2-r)+r*cos(t),y+v*(d/2-r)+r*sin(t)))
    C.poly(pt,z,h,m)
for i,(u,v) in enumerate(coords):
    x,y=C.P(u+65.5,v-28.4)
    C.group('砂岩台 '+str(i))
    rounded(x,y,53.67,29.63,-.706,.465,1.16,'#b8a38d')
    rounded(x,y,53.64,29.585,-.251,.086,1.103,'#976a40')
    rounded(x,y,53.79,29.73,-.165,.241,1.18,'#f4eddc')
    for s in [-1,1]:
        C.box(x,y+s*13.93,.083,51.49,.037,.012,'#b9a883')
        for k in range(-24,25):
            a=.394 if k%6==0 else .192
            C.box(x+k,y+s*(13.93-a*.5),.083,.036,a,.014,'#a08255')
        for l in [-1,1]:
            C.cyl(x+s*25.97,y+l*13.927,.091,.132,.026,'#bc935f',18)
    slab=C.flush()
    if i!=1:anim(slab,126 if i==0 else 136,143 if i==0 else 153,.0)

if render:
    (base/'frames').mkdir(exist_ok=True)
    sc.render.filepath=str(base/'frames'/'f')
    bpy.ops.render.render(animation=True)
else:
    for f in [1,36,72,99,116,144,181,211,238,267,288]:
        sc.frame_set(f);sc.render.filepath=str(base/f'p{f:03}.png')
        bpy.ops.render.render(write_still=True)
