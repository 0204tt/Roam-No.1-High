import bpy,sys
from pathlib import Path
home=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(home/'Blender'/'src'))
from director import *
configure()
cams.update({o.name[:2]:o for o in scene.objects if o.type=='CAMERA'})
r=scene.render;r.filepath=str(home/'gamebuild'/'v4'/'plan.jpg')
r.image_settings.file_format='JPEG';r.image_settings.quality=95
r.resolution_x=1800;r.resolution_y=1944;scene.camera=cams['10']
scene.cycles.samples=12;scene.use_nodes=False;balance('10')
bpy.ops.render.render(write_still=True)
