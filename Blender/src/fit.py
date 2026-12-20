"""Apply the three adjusted stills to the working file. Animation is unaffected."""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from director import *
import director
cams.update({o.name[:2]:o for o in scene.objects if o.type=='CAMERA'})
def apply(name,pos,at,lens=40,shift=0,ortho=0):
    k=name[:2]
    if k not in ('01','03','28'):return
    cam=cams[k]
    point(cam,pos,at);cam.data.lens=lens;cam.data.shift_y=shift
director.shot=apply
director.cameras()
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Pingdu_Campus.blend'),compress=True)
configure()
render('01,03,28',3840,36,'Final_')
