"""Campus build replay from the native file. No changes written to the school model."""
import bpy,sys,os
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'src'))
from director import *
mode=sys.argv[-1]
configure()
c=scene.cycles;r=scene.render
width=1920 if mode=='film' else 960
r.resolution_x=width;r.resolution_y=int(width*9/16)
r.resolution_percentage=100;r.fps=24
r.use_persistent_data=True;r.use_compositing=False
c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=0;c.samples=10 if mode=='film' else 4
c.adaptive_threshold=.08;c.use_animated_seed=False
scene.use_nodes=False;scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.1
cam=shot('95 形成中的校园',(0,-360,460),(0,110,0),42,ortho=768)
scene.camera=cam
sun=next(o for o in scene.objects if o.type=='LIGHT')
sun.data.energy=4.75;sun.data.angle=radians(4.8);sun.data.color=(1,.88,.74)
sun.rotation_euler=Vector((-.8,-.48,.84)).to_track_quat('Z','Y').to_euler()
world=bpy.data.worlds.new('陶土模型 · 影棚');world.use_nodes=True
scene.world=world
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.73,.82,1.,1.);bg.inputs[1].default_value=.86
def flat(name,tint):
    m=bpy.data.materials.new(name);m.diffuse_color=col(tint);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    surf=nt.nodes.new('ShaderNodeBsdfDiffuse');surf.inputs[0].default_value=col(tint)
    nt.links.new(surf.outputs[0],out.inputs[0]);return m
# model-maker's materials / distinguish roofs, streets and planted strips
clay=flat('陶瓷','#f4ebd7');porcelain=flat('陶瓷白','#fff9ed')
charcoal=flat('青灰','#748588');shade=flat('浅灰','#bdc2bc');oxide=flat('陶红','#c25836')
blue=flat('蓝','#65a1a2');sage=flat('草','#abb18d')
plaster=flat('暖白','#d8cdb9');wood=flat('木','#bf8759')
def pick(n,group):
    if n in ('pool','water','sport','sport2'):return blue
    if n in ('track','flag','red','inscription','tile','tileDark','russet','#c32831','#922433','#d04b4a'):return oxide
    if n in ('brick',):return clay
    if n in ('glass','glass1','glass2','teal','solar','curtain','black','mesh','dark'):return charcoal
    if n in ('road',):return flat_road
    if n in ('stone','pavers','steel','gravel','roof','soil','turf2'):return shade
    if n in ('dry','grass','turf','privet','hedge'):return sage
    if n in ('brass','gold','lacquer'):return wood
    if n in ('sill','white','mark','marble','frame','cream'):return porcelain
    return clay
flat_road=flat('路面','#8a9696')
def slab(n,x,y,z,w,d,h,material,bevel=0):
    vs=[(i*.5*w,j*.5*d,k*.5*h) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mesh=bpy.data.meshes.new(n);mesh.from_pydata(vs,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    ob=bpy.data.objects.new(n,mesh);scene.collection.objects.link(ob)
    mesh.materials.append(material);ob.location=(x,y,z)
    if bevel:
        b=ob.modifiers.new('圆角','BEVEL');b.segments=3;b.width=bevel
    return ob
def step(o,st,span=20,kind=0):
    x,y,z=o.location;sz=o.scale.z
    # A physical lift from beneath the table. Flat zones are laid down like sheets.
    if kind==1:
        ext=o.dimensions.z/2+z+.5
        for f,dis in [(st-1,-ext),(st+span,0)]:
            o.location.z=z+dis;o.keyframe_insert(data_path='location',index=2,frame=f)
    elif kind==2:
        for f,sc in [(st-1,.00002),(st+span,1.)]:
            o.scale=(sc,sc,sc);o.keyframe_insert(data_path='scale',frame=f)
    else:
        for f,sc in [(st-1,.00001),(st+span,1.)]:
            o.scale.z=sz*sc;o.location.z=z*sc
            o.keyframe_insert(data_path='scale',index=2,frame=f)
            o.keyframe_insert(data_path='location',index=2,frame=f)
    for f,hide in [(st-1,True),(st,False)]:
        o.hide_render=hide;o.keyframe_insert(data_path='hide_render',frame=f)
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            if fc.data_path!='hide_render':
                k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
for layer_ in list(scene.collection.children):
    g=layer_.name[:2]
    if g in ('林木','远景','70','60'):
        layer_.hide_render=True;continue
    if g not in ('10','11','12','20','30','体育','50'):continue
    for i,o in enumerate(layer_.objects):
        n=o.name
        if (g=='10' and i>7) or len(n)<3 or '落叶' in n or '纪念园' in n or '漂叶' in n or '自行车' in n or '衣襟' in n or '乌篷' in n or '系舟' in n or '坚持' in n or '接班' in n or '育发' in n or '全面发展' in n:
            o.hide_render=True;continue
        for j,m in enumerate(o.data.materials):
            o.data.materials[j]=pick(m.name,g)
        if g=='11':continue
        if g=='10':
            start=[12,7,14,18,18,27,36,35][i]
            step(o,start,25,2 if i in [5,7] else 0)
        if g=='体育':
            if '篮球' in n or '排球' in n or '球场 · 墨绿' in n:step(o,63+i*3,16,1)
            elif '主看台' in n:step(o,78+i*2,18,1)
            elif '足球场' in n:step(o,66+i*2,14,1)
            else:step(o,61+2*i,16,1)
        if g=='12':step(o,45+i*2,19,0 if '水面' in n else 1)
        if g=='50':step(o,85+i*4,20,1)
        if g=='30':
            start=[109,122,102,110,127,133,139,145,151,157,163,118,122,123,165,170,175]
            step(o,start[i] if i<len(start) else 169,27,1)
        if g=='20':
            start=[162,171,180,191,148,140,156,163,137,134,145,145]
            step(o,start[i],27,1)
# sandwich board with a scale rule outside the site, recess beneath the lakes
slab('桌面',0,120,-10.2,6000,6000,1.,flat('影棚纸','#dbd7ce'))
slab('底座阴缝',-2,133.5,-7.,445,495,5.,charcoal,1.28)
slab('底座',-2,133.5,-3.85,466,532,6.2,porcelain,1.)
slab('下沉湖床',192,74,-3.186,56,335,.018,porcelain)
lake=next(o for o in scene.objects if o.name.startswith('水面 · 北塘'))
# This table sits slightly below the submerged bank.
for o in scene.collection.objects:
    if o.name=='底座':o.location.z=-6.3;o.scale.z=.92
# 10m engraving marks run the two long sides
for s in (-1,1):
    for j in range(50):
        w=4.23 if j%5==0 else 1.9
        slab('刻度',-2+s*(229-w*.5),-108+j*10,-3.41,w,.279,.12,oxide if j%5==0 else charcoal)
    slab('细线',-2+s*229,-107+245,-3.41,.24,492,.12,charcoal)
moves=[(1,-6,75,-11,318),(55,-1,51,40,493),(94,10,39,121,782),(142,24,34,145,852),(184,32,31,135,814),(223,31,29,112,737),(255,25,28,81,548),(288,18,26,59,306)]
def channel(f,k):
    for i in range(len(moves)-1):
        a,b=moves[i:i+2]
        if a[0]<=f<=b[0]:break
    pre=moves[max(0,i-1)];post=moves[min(i+2,len(moves)-1)]
    h=b[0]-a[0];t=(f-a[0])/h
    m0=(b[k]-pre[k])*h/(b[0]-pre[0]);m1=(post[k]-a[k])*h/(post[0]-a[0])
    return (1-3*t*t+2*t*t*t)*a[k]+(3*t*t-2*t*t*t)*b[k]+t*(1-t)*((1-t)*m0-t*m1)
for f in range(1,289):
    az,el,y,w=(channel(f,k) for k in (1,2,3,4))
    az,el=radians(az),radians(el)
    t=Vector((-4,y,0))
    point(cam,t+Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))*880,t)
    cam.data.ortho_scale=w
    cam.data.keyframe_insert(data_path='ortho_scale',frame=f)
    for prop in ('location','rotation_euler'):cam.keyframe_insert(data_path=prop,frame=f)
scene.frame_start=1;scene.frame_end=288;scene.frame_set(1)
if mode=='film':
    r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
    r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.gopsize=24
    r.filepath=str(here/'shots'/'assembly.mp4')
    bpy.ops.render.render(animation=True)
else:
    for fr in [1,27,51,86,115,142,172,210,251,288]:
        scene.frame_set(fr);r.filepath=str(here/'working'/('draft_%03d.png'%fr));bpy.ops.render.render(write_still=True)
