"""Tween the real two parameter sets used for southern shot, at 24 fps."""
from pathlib import Path
here=Path(__file__).resolve().parent
src=(here/'wire.py').read_text(encoding='utf-8-sig').split('for nd in (')[0]
exec(src)
cam=scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name[:2]=='01')
r.resolution_x=1600;r.resolution_y=900
scene.frame_start=1;scene.frame_end=37
beg=np.array([-2,-248,111,-2,0,5.4,28,0])
end=np.array([-2.68358,-248.841,115.548,4.71228,.0948612,7.24385,27.1487,.00102904])
c.samples=12
for fr in range(1,38):
    x=(fr-1)/36
    p=beg+(end-beg)*x*x*(3-2*x)
    point(cam,p[:3],p[3:6])
    cam.data.lens=p[6];cam.data.shift_y=p[7]
    for prop in ('location','rotation_euler'):cam.keyframe_insert(data_path=prop,frame=fr)
    for prop in ('lens','shift_y'):cam.data.keyframe_insert(data_path=prop,frame=fr)
r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.gopsize=24
r.filepath=str(here/'shots'/'solve.mp4')
bpy.ops.render.render(animation=True)
