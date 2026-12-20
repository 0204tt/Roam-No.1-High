"""Nine seconds: digitized calligraphy > dimensional lacquer > seated relief.
Blender 4.5 -b -t 4 -P stone.py -- preview / final.
"""
import bpy,sys,json
sys.dont_write_bytecode=True
from math import *
from mathutils import Vector
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'src'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.view.language='en_US'
from core import *
import landmarks
s=scene; r=s.render; c=s.cycles
preview=sys.argv[-1]!='final'
r.engine='CYCLES'
pr=bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type='OPTIX';pr.refresh_devices()
for d in pr.devices:d.use=d.type=='OPTIX'
c.device='GPU'; c.samples=6 if preview else 5;c.use_adaptive_sampling=False
c.max_bounces=1;c.transparent_max_bounces=8;c.use_denoising=True;c.denoiser='OPTIX';c.denoising_use_gpu=True
c.sample_clamp_indirect=3.;r.use_persistent_data=True
r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
s.frame_start=1;s.frame_end=216;r.fps=24;r.fps_base=1.
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=0
def link(name,data):
    o=bpy.data.objects.new(name,data);s.collection.objects.link(o);return o
def key(o,attr,f,v):
    setattr(o,attr,v);o.keyframe_insert(data_path=attr,frame=f)
def ease(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def ramp(f,a,b):return ease((f-a)/(b-a))
def lamp(name,position,target,power,size,color):
    a=bpy.data.lights.new(name,'AREA');a.energy=power;a.shape='DISK';a.size=size;a.color=color
    o=link(name,a);o.location=position;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
lamp('柔光',(-5,-7,9),(0,0,1),1450,3.65,(1,.88,.72))
lamp('轮廓',(3,3,6),(1,0,1),1000,3.4,(1,.93,.84))
lamp('反光板',(8,-5,6),(1,0,1),700,4,(.84,.89,1))
w=s.world=bpy.data.worlds.new('摄影棚');w.use_nodes=True
next(t for t in w.node_tree.nodes if t.type=='BACKGROUND').inputs[0].default_value=(.92,.89,.83,1)
next(t for t in w.node_tree.nodes if t.type=='BACKGROUND').inputs[1].default_value=.44
def basic(name,color,rough=.46,metal=0.,strength=0.):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree
    bs=next(t for t in nt.nodes if t.type=='BSDF_PRINCIPLED');inputs=bs.inputs
    for k,v in [('Base Color',col(color)),('Roughness',rough),('Metallic',metal),('Emission Color',col(color)),('Emission Strength',strength)]:inputs[k].default_value=v
    return m
# Import exactly the four blocks and original polyline relief; omit the flowerbed and gates.
plate=link('条石',None)
ng=material('granite').node_tree
surface_coords=node(ng,'ShaderNodeTexCoord').outputs['Object']
for n in ng.nodes:
    if n.type=='TEX_NOISE':connect(ng,surface_coords,n.inputs['Vector'])
    if n.type=='BUMP':n.inputs['Strength'].default_value=.68;n.inputs['Distance'].default_value=.033
sun=bpy.data.lights.new('暖阳','SUN');sun.energy=1.05;sun.angle=radians(14);sun.color=(1.,.93,.83)
keylight=link('暖阳',sun);keylight.rotation_euler=Vector((-.72,-.8,1.)).to_track_quat('Z','Y').to_euler()
class EndPlate(Exception):pass
def slab(*args):
    if len(plate.children)==4:raise EndPlate
    block(*args);ob=flush();ob.location.y+=96.45;ob.parent=plate
    b=ob.modifiers.new('手工斜边','BEVEL');b.width=.012 if args[5]>.1 else .004;b.segments=3
    b.harden_normals=True
landmarks.block=slab
try:landmarks.nameplate()
except EndPlate:pass
relief=next(o for o in bpy.data.objects if o.type=='CURVE')
relief.data.bevel_depth=.00175;relief.data.bevel_resolution=2
red=basic('朱漆','#960307',.365,.235);nt=red.node_tree
bs=next(t for t in nt.nodes if t.type=='BSDF_PRINCIPLED');bs.inputs['Coat Weight'].default_value=.125;bs.inputs['Coat Roughness'].default_value=.3
g=node(nt,'ShaderNodeNewGeometry');xyz=node(nt,'ShaderNodeSeparateXYZ');connect(nt,g.outputs[0],xyz.inputs[0])
sweep=node(nt,'ShaderNodeValue').outputs[0]
a=mathnode(nt,'MULTIPLY',xyz.outputs[2],-.31,0,0)
edge=mathnode(nt,'ADD',xyz.outputs[0],a,0,0)
mask=mathnode(nt,'LESS_THAN',edge,sweep,0,0)
mixs=node(nt,'ShaderNodeMixShader');connect(nt,mask,mixs.inputs[0]);connect(nt,node(nt,'ShaderNodeBsdfTransparent').outputs[0],mixs.inputs[1]);connect(nt,bs.outputs[0],mixs.inputs[2]);connect(nt,mixs.outputs[0],next(t for t in nt.nodes if t.type=='OUTPUT_MATERIAL').inputs[0])
relief.data.materials[0]=red
# Cyclorama
pairs=[(-90,0),(6,0)]+[(6+6*sin(i*pi/64),6-6*cos(i*pi/64)) for i in range(1,33)]+[(12,50)]
for (a,b),(d,e) in zip(pairs,pairs[1:]):
    face([(-80,a,b),(80,a,b),(80,d,e),(-80,d,e)],'white')
studio=flush();studio.data.materials[0]=basic('米白无缝纸','#f5ebdd',.82,0,.32)
for p in studio.data.polygons:p.use_smooth=True
def strokes(title,paths,m,radius,depth):
    cu=bpy.data.curves.new(title,'CURVE');cu.dimensions='3D';cu.bevel_depth=radius;cu.bevel_resolution=1;cu.use_fill_caps=True
    for path in paths:
        sp=cu.splines.new('POLY');sp.points.add(len(path)-1)
        for p,(x,z) in zip(sp.points,path):p.co=(x,z,0,1)
    cu.materials.append(m);o=link(title,cu);o.rotation_euler.x=pi/2;o.location=(0,depth,.22)
    o.visible_shadow=False
    return o
paths=json.loads((ROOT/'assets/stone.json').read_text())
outlines=strokes('实测轮廓',[p+[p[0]] for p in paths],basic('胭脂线','#9b291d'),.0072,-1.17)
register=[];marks=[]
for z in (.38,1.81):register.append([(-9,z),(9,z)])
for i in range(-6,6):
    x=-.43+1.615*i
    register.append([(x,-.5),(x,2.8)])
    for z in (.38,1.81):
        marks.extend([[(x-.044,z),(x+.044,z)],[(x,z-.044),(x,z+.044)]])
    for j in range(16):
        k=x+j*1.615/16
        register.append([(k,1.883),(k,1.915 if j%4==0 else 1.901)])
guides=strokes('定位线',register,basic('淡茶','#b69879'),.0021,-1.145)
ticks=strokes('对位',marks,basic('棕墨','#76503d'),.0034,-1.15)
camera=s.camera=link('特写',bpy.data.cameras.new('镜头'));camera.data.clip_end=200
for f in range(1,217):
    do=ramp(f,21,96); pull=ramp(f,81,212); seat=ramp(f,104,157)
    ext=.002+.113*ramp(f,65,93)-.092*ramp(f,113,158)
    yy=-1.16+1.143*seat
    key(relief.data,'extrude',f,ext)
    key(relief,'location',f,(0,yy,.22))
    key(sweep,'default_value',f,-5.3+11.85*ramp(f,16,101))
    key(outlines.data,'bevel_factor_end',f,.16+.84*ramp(f,-4,39))
    key(outlines.data,'bevel_depth',f,.0072*(1-ramp(f,65,80)))
    key(outlines,'location',f,(0,yy-ext-.002,.22))
    key(guides.data,'bevel_depth',f,.0021*(1-ramp(f,33,67)))
    key(ticks.data,'bevel_depth',f,.0034*(1-ramp(f,33,67)))
    for o,end in [(guides,67),(ticks,67),(outlines,80)]:key(o,'hide_render',f,f>=end)
    key(plate,'location',f,(0,0,-4.3*(1-ramp(f,79,121))))
    key(studio,'location',f,(0,-39.,25+.064-4.3*(1-ramp(f,79,121))))
    x=-.43+1.65*do-1.335*pull
    width=3.58+.86*do+12.63*pull
    yaw=radians(1+43*ramp(f,21,99)-51*ramp(f,102,222))
    elev=radians(1+12*ramp(f,21,105)-6*ramp(f,125,215))
    lens=56-10*do+11*pull
    dist=width*lens/36
    aim=Vector((x,yy,1.18-.64*pull))
    pos=aim+Vector((sin(yaw)*cos(elev),-cos(yaw)*cos(elev),sin(elev)))*dist
    key(camera,'location',f,pos)
    key(camera,'rotation_euler',f,(aim-pos).to_track_quat('-Z','Y').to_euler())
    key(camera.data,'lens',f,lens)
if preview:
    for f in [37,65,107,138,206]:
        s.frame_set(f);r.filepath=str(HERE/('p%03d.png'%f));bpy.ops.render.render(write_still=True)
else:
    r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
    r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
    r.filepath=str(HERE/'stone.mp4');bpy.ops.render.render(animation=True)
