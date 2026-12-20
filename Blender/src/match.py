"""Screen-space match notes; anchors hand-picked on the supplied screenshots, not surveyed."""
import bpy,os,sys,statistics
from math import hypot
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import P,Vector,ROOT
a,b=sorted(bpy.data.scenes,key=lambda s:s.name)
assert a.camera.name.startswith('01') and b.camera.name.startswith('00')
assert len(b.objects)==len(a.objects)
assert b.render.image_settings.file_format=='FFMPEG' and b.render.ffmpeg.codec=='H264'
assert (b.render.resolution_x,b.render.resolution_y)==(1920,1080)
assert len(b.timeline_markers)==5
for scene in [a,b]:
    print('COMPOSITOR',scene.name,[n.scene.name if n.scene else 'current' for n in scene.node_tree.nodes if n.type=='R_LAYERS'])
    print('MARKERS',[(k.frame,k.name) for k in scene.timeline_markers])
bpy.context.window.scene=b
poses=[]
for f in [1,72,73,148,149,224,225,304,305,384]:
    b.frame_set(f)
    b.view_layers[0].update()
    cam=b.camera.evaluated_get(b.view_layers[0].depsgraph)
    poses.append(tuple(round(v,3) for v in cam.matrix_world.translation))
    print('VIEW',bpy.context.scene.name,'ACT',cam.animation_data.action.name if cam.animation_data else None, f,poses[-1],cam.data.lens)
assert len(set(poses))==10
bpy.context.window.scene=a
a.frame_set(1);a.render.resolution_x=1206;a.render.resolution_y=679
tower=(*P(575.4,1165),.47+8*3.96+2.8+7.08+.234+5.772)
dome=(*P(1229,1196),.59+4*3.86+1.33+5.49)
chimney=(-109.57,560.,114.907)
pool=(0,0,.465)
checks=[
('5454','01',[
('校名石中心',(0,-96.45,1.2),594,692),
('五星花坛中心',(0,-62.6,.55),591,615),
('椭圆池平面中心',pool,585,502),
('西门房圆顶中心',(-28.2,-95.95,4.07),455,682),
('东门房圆顶中心',(28.2,-95.95,4.07),733,677),
('塔楼红顶尖',tower,480,232),
('艺术楼银顶最高处',dome,1014,304)]),
('5452','03',[
('校名石正面左上',(-7.55,-96.45,2.249),258,645),
('校名石正面右上',(7.55,-96.45,2.249),960,645),
('校名石正面底边中点',(0,-96.45,.185),611,734),
('旗杆顶端',(0,-47.45,19.97),616,190),
('塔楼红顶尖',tower,453,200),
('背景烟囱顶',chimney,450,151)]),
('5453','28',[
('椭圆池平面中心',pool,72,564),
('塔楼红顶尖',tower,463,296),
('艺术楼银顶最高处',dome,1142,447),
('背景烟囱顶',chimney,727,163)])]
lines=['# 影像对位记录','',
'以下按用户提供的三张截屏目测选点，用 Blender 的相机矩阵把对应三维点投回画面。参考区域宽 1206、高 679 像素，截屏中从第 137 行开始；下表坐标以画幅左上为原点，右、下为正。三幅画面均参与过建模与机位调整，故这不是独立测量，也不代表整体模型精度。','',
'池中心按水面估算，近景透视、树冠遮挡、原片剪裁、季节更替都会带来误差。数值是画面上的像素差，不是实地距离。']
for ref,i,tests in checks:
    cam=next(o for o in a.objects if o.type=='CAMERA' and o.name[:2]==i)
    lines+=['','## 机位 '+i+' · IMG_'+ref+' / [模型](renders/Final_'+i+'.png)','',
            '| 特征点 | 参考 x, y | 渲染 x, y | 平面偏差 px |','|---|---:|---:|---:|']
    errors=[]
    for tag,p,x,y in tests:
        u,v,z=world_to_camera_view(a,cam,Vector(p))
        u*=1206;v=(1-v)*679;y-=137
        d=hypot(u-x,v-y);errors.append(d)
        lines.append('| %s | %d, %d | %.1f, %.1f | %.1f |'%(tag,x,y,u,v,d))
    lines+=['','这组特征点的偏差中位数为 **%.1f px**，最大偏差为 **%.1f px**。'%(statistics.median(errors),max(errors))]
(ROOT/'comparison.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
