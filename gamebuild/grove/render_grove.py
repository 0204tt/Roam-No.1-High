import bpy,math,sys,os,json
from pathlib import Path
from mathutils import Vector,Euler
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'Blender'/'src'))
from director import configure
configure()
s=bpy.context.scene
s.use_nodes=False
for l in s.collection.children:l.hide_render=True
meshes=sorted([m for m in bpy.data.meshes if m.name.startswith('Plant.')],key=lambda m:m.name)
print([m.name for m in meshes])
s.world=bpy.data.worlds.new('Diffuse')
s.world.use_nodes=True
world=s.world.node_tree.nodes.get('Background')
world.inputs[0].default_value=(.96,.99,1,1);world.inputs[1].default_value=1.15
light=bpy.data.lights.new('sun','SUN')
sun=bpy.data.objects.new('sun',light)
s.collection.objects.link(sun);light.energy=2.42;light.angle=math.radians(8.)
sun.rotation_euler=Vector((.52,.65,-1)).to_track_quat('-Z','Y').to_euler()
lens=bpy.data.cameras.new('Lens')
cam=bpy.data.objects.new('canopy',lens)
s.collection.objects.link(cam)
s.camera=cam
lens.type='ORTHO'
cell=12.5;N=5;M=4
lens.ortho_scale=cell*N
cam.location=(0,-130,0);cam.rotation_euler=(math.pi/2,0,0)
r=s.render;c=s.cycles
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.65
r.resolution_x=480*N;r.resolution_y=480*M;r.resolution_percentage=100
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.film_transparent=True
c.samples=18;c.use_denoising=False;c.max_bounces=2;c.diffuse_bounces=1;c.use_adaptive_sampling=False
r.use_compositing=False
rows=[]
for i,m in enumerate(meshes):
    ob=bpy.data.objects.new('Atlas '+m.name,m)
    s.collection.objects.link(ob)
    x,y=(i%N-(N-1)*.5)*cell,((M-1)*.5-i//N)*cell
    ob.scale=(10,10,10)
    ob.location=(x,0,y-5.)
    ob.color=(.51,.51,.51,1)
    rows.append((ob,x,y))
r.filepath=str(here/'side.png')
bpy.ops.render.render(write_still=True)
for ob,x,y in rows:ob.location=(x,y,0)
cam.location=(0,0,160);cam.rotation_euler=(0,0,0)
r.filepath=str(here/'top.png')
bpy.ops.render.render(write_still=True)
