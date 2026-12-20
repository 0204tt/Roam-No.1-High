import bpy,sys
from pathlib import Path
home=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(home/'Blender'/'src'))
from director import *
configure()
cams.update({o.name[:2]:o for o in scene.objects if o.type=='CAMERA'})
r=scene.render;r.filepath=str(home/'gamebuild'/'plan.jpg')
r.image_settings.file_format='JPEG';r.image_settings.quality=95
r.resolution_x=1800;r.resolution_y=1944;scene.camera=cams['10']
scene.cycles.samples=13;scene.use_nodes=False;balance('10')
bpy.ops.render.render(write_still=True)
for i,pos,target in [('west',(-9,170,1.87),(-24,166,5.3)),('liu',(134,174,1.7),(136,188,1.32)),('luo',(45.5,201,1.66),(47.45,211,1.43)),('stone',(133,145,1.91),(127,153,1.83)),('north',(-152,212,131),(-36,284,4))]:
    r.resolution_x=900;r.resolution_y=504;scene.cycles.samples=6
    scene.camera=shot('96 '+i,pos,target,23)
    r.filepath=str(home/'gamebuild'/(i+'.jpg'));bpy.ops.render.render(write_still=True)
