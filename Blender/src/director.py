"""Cycles daylight rig, editorial cameras and reproducible framing."""
from core import *
import sys,time
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def configure():
    scene.render.engine='CYCLES'
    c=scene.cycles
    pr=bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:
            pr.compute_device_type=backend;pr.refresh_devices()
            if any(d.type==backend for d in pr.devices):
                for d in pr.devices:d.use=(d.type==backend)
                c.device='GPU';print('DEVICE',backend,flush=True);break
        except: pass
    c.samples=40;c.use_denoising=True;c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3
    c.transmission_bounces=2;c.transparent_max_bounces=4;c.volume_bounces=0
    c.use_adaptive_sampling=True;c.adaptive_threshold=.024
    if pr.compute_device_type=='OPTIX':
        c.denoiser='OPTIX';c.denoising_use_gpu=True
    c.sample_clamp_indirect=5.;c.blur_glossy=.5
    scene.render.resolution_percentage=100
    scene.render.fps=24;scene.frame_start=1;scene.frame_end=384
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.compression=22
    scene.render.resolution_x=2560;scene.render.resolution_y=1440
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.26
    scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS'
    scene.render.use_persistent_data=True
    scene.render.film_transparent=False
    bpy.context.preferences.filepaths.save_version=0
def light():
    world=bpy.data.worlds.new('薄云 · 午后');world.use_nodes=True;scene.world=world
    nt=world.node_tree;nt.nodes.clear()
    out=node(nt,'ShaderNodeOutputWorld',580,240)
    bg=node(nt,'ShaderNodeBackground',315,220)
    # Bounce compensation for deeply shaded subjects without lifting the sky itself.
    path=node(nt,'ShaderNodeLightPath',-981,-235)
    dif=mathnode(nt,'MULTIPLY',path.outputs['Is Diffuse Ray'],.245,-685,-80)
    adjust=mathnode(nt,'ADD',dif,1.,-461,-80)
    gain=node(nt,'ShaderNodeMath',-148,-80,operation='MULTIPLY');gain.name='Sky fill'
    gain.inputs[0].default_value=.985
    connect(nt,adjust,gain.inputs[1]);connect(nt,gain.outputs[0],bg.inputs[1])
    nt.links.new(bg.outputs[0],out.inputs[0])
    tc=node(nt,'ShaderNodeTexCoord',-1240,270)
    mp=node(nt,'ShaderNodeMapping',-1020,270)
    az=radians(-42);el=radians(30)
    mp.inputs[2].default_value=(0.,0.,-.597-az)
    nt.links.new(tc.outputs['Generated'],mp.inputs[0])
    env=node(nt,'ShaderNodeTexEnvironment',-760,260)
    env.image=bpy.data.images.load(str(ROOT/'assets/sky.hdr'))
    nt.links.new(mp.outputs[0],env.inputs[0])
    sky=node(nt,'ShaderNodeVectorMath',-445,230,operation='MINIMUM')
    nt.links.new(env.outputs[0],sky.inputs[0]);sky.inputs[1].default_value=(6.,6.3,6.7)
    connect(nt,sky.outputs[0],bg.inputs[0])
    sun=bpy.data.lights.new('午后斜阳','SUN');sun.energy=5.14;sun.angle=radians(.88)
    sun.color=(1.0,.86,.705)
    ob=bpy.data.objects.new('日光  ·  午后',sun);layer('90 · 光线与摄影').objects.link(ob)
    ob.location=(55,-120,120);ob.rotation_euler=Vector((cos(az)*cos(el),sin(az)*cos(el),sin(el))).to_track_quat('Z','Y').to_euler()
def grade():
    scene.use_nodes=True;t=scene.node_tree;t.nodes.clear()
    bpy.context.view_layer.use_pass_z=True
    rl=node(t,'CompositorNodeRLayers',-960,320)
    depth=rl.outputs['Depth']
    m=node(t,'CompositorNodeMapRange',-645,0);m.use_clamp=True
    t.links.new(depth,m.inputs[0])
    for i,v in enumerate([194,1870,0.,.269]):m.inputs[i+1].default_value=v
    cut=node(t,'CompositorNodeMath',-635,-260,operation='LESS_THAN');cut.inputs[1].default_value=4700
    t.links.new(depth,cut.inputs[0])
    amt=node(t,'CompositorNodeMath',-400,0,operation='MULTIPLY')
    t.links.new(cut.outputs[0],amt.inputs[1]);t.links.new(m.outputs[0],amt.inputs[0])
    soft=node(t,'CompositorNodeBlur',-208,-80);soft.filter_type='GAUSS';soft.size_x=2;soft.size_y=2
    t.links.new(amt.outputs[0],soft.inputs[0])
    air=node(t,'CompositorNodeMixRGB',-140,380)
    t.links.new(rl.outputs[0],air.inputs[1]);t.links.new(soft.outputs[0],air.inputs[0])
    air.inputs[2].default_value=(.51,.63,.83,1.)
    hs=node(t,'CompositorNodeHueSat',100,400);hs.inputs['Saturation'].default_value=1.005
    t.links.new(air.outputs[0],hs.inputs[0])
    c=node(t,'CompositorNodeComposite',395,400);t.links.new(hs.outputs[0],c.inputs[0])
cams={}
def point(cam,xyz,at):
    cam.location=xyz;cam.rotation_euler=(Vector(at)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
def shot(name,pos,at,lens=40,shift=0,ortho=0):
    d=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,d);layer('90 · 光线与摄影').objects.link(cam)
    d.lens=lens;d.clip_start=.08;d.clip_end=5500;d.shift_y=shift
    point(cam,pos,at)
    if ortho:d.type='ORTHO';d.ortho_scale=ortho
    cams[name.split()[0]]=cam
    return cam
def cameras():
    # Matched to 5454 / 5453 and opening aerial of the supplied video
    shot('01 南门中轴 · 远眺',(-2.68358,-248.841,115.548),(4.71228,.0948612,7.24385),27.1487,.00102904)
    shot('02 临水 · 东南斜俯',(252,-146,106),(8,129,12),37,.068)
    shot('03 校名石 · 入校',(.279441,-120.167,8.54627),(-1.87321,6.99579,5.09038),32.9195,-.0777816)
    shot('04 秋水 · 广场',(-26,-62,24),(1,44,5),30,.014)
    shot('05 崇楼 · 塔前',(*P(493,1057),1.95),(*P(582,1163),16.2),18.35,.054)
    shot('06 东湖 · 艺术楼',(*P(1241,1847),.8),(*P(1113,1363),2.89),24)
    shot('07 西看台 · 运动场',(-265,421,127),(-130,271,2),32)
    shot('08 校史庭院 · 北望',(*P(1197.5,1022),8.1),(*P(1197.5,919),2.22),23.85,-.014)
    shot('09 林间 · 水杉路',(*P(1103,1718),1.68),(*P(1106,1433),5.2),31)
    shot('10 总图 · 正射',(-4,143,710),(-4,143,0),50,0,580)
    shot('11 教学楼 · 侧光',(-58,5,3.4),(-16,64,8.17),36)
    shot('12 西苑 · 回望',(-246,-138,87),(21,66,8),35)
    shot('13 走读 · 交通岛',(*P(803,1336),2.05),(*P(601,1250),4.4),29,.08)
    shot('14 湖西望 · 红瓦',(232,2,76),(-37,41,9),40)
    shot('15 艺术楼 · 金属雨棚',(*P(1138,1394),1.4),(*P(1172,1346),9.24),14.7,.012)
    shot('16 校史馆 · 门廊',(*P(1198,940),1.95),(*P(1197.5,911),5.75),17.5)
    shot('17 卷纹花坛 · 中轴北望',(-2.8,-84,19.4),(0,7,9.4),37.5,-.009)
    shot('18 水岸 · 曲桥',(*P(1221,1522),21),(*P(1163,1393),6.36),31)
    shot('19 抬头 · 砖影',(-81.0,167.,1.96),(-42,184,18),16,.046)
    shot('20 湖上 · 临风',(232,-109,76),(4,99,1),39,.032)
    shot('21 看台 · 午后',(-249,424,138),(-124,283,3),28)
    shot('22 连廊 · 落日',(-71,-22,21),(-15,61,8),39,.045)
    shot('23 秋日 · 飞越',(-30,-328,168),(0,119,6),32)
    shot('24 馨园 · 月洞门',(*P(311,1719),1.28),(*P(315,1680),1.79),34)
    shot('25 北苑 · 花径',(*P(761,1050),51),(*P(718,1007),2),32)
    shot('28 东南 · 湖岸对照',(205.417,-74.1713,80.1472),(91.6244,89.1699,14.9911),24.3431,.0018554)
    shot('26 东园 · 春华',(*P(995,1188),1.19),(*P(1010,1154),1.97),38)
    shot('27 西园 · 松涛',(*P(270,1697),1.92),(*P(279,1654),1.86),38)
def flight():
    takes=[
      ((-.16,-125,7.2),(-.06,7,-5.58),(0,-113,12.7),(0,23,4.6),31,'校名 · 大门'),
      ((-29,-64,26),(3,40,7.6),(-13,-51,30),(6,40,7.26),28,'向学 · 广场'),
      ((*P(1241,1847),1.21),(*P(1113,1363),2.96),(*P(1227,1811),2.87),(*P(1115,1361),4.3),25,'临湖 · 秋水'),
      ((208.6,-73.95,80.5),(93.5,89.6,14.2),(194,-88,84),(83,87,17),24.22,'东翼 · 飞越'),
      ((-14,-237,102),(-2,0,5.4),(-2,-261,117),(-2,2,5.6),28,'全景 · 回望')]
    cam=shot('00 秋日航线 · 16s',takes[0][0],takes[0][1])
    for i,(p,a,p1,a1,lens,title) in enumerate(takes):
        length=(72,76,76,80,80)
        f=1+sum(length[:i])
        scene.timeline_markers.new(title,frame=f)
        for j in range(6):
            k=j/5;fr=f+round(k*(length[i]-1))
            loc=Vector(p).lerp(Vector(p1),k);loc.z+=.27*sin(k*pi)
            point(cam,loc,Vector(a).lerp(Vector(a1),k))
            cam.data.lens=lens
            cam.data.keyframe_insert(data_path='lens',frame=fr)
            for prop in ('location','rotation_euler'):cam.keyframe_insert(data_path=prop,frame=fr)
    for actor in (cam,cam.data):
        for fc in actor.animation_data.action.fcurves:
            for p in fc.keyframe_points:p.interpolation='LINEAR'
    scene.frame_set(1)
def setupview():
    scene.camera=cams['01']
    # Keep animation, silhouettes and shadows while reducing editor overhead in the far field.
    offsite=layer('远景林 · 仅渲染（视口按需开启）')
    for o in list(layer('林木 · 秋色').all_objects):
        if o.location.x<-247 or o.location.x>246 or o.location.y>398 or o.location.y<-121:
            for c in list(o.users_collection): c.objects.unlink(o)
            offsite.objects.link(o)
    offsite.hide_viewport=True
    scene['平度一中']='秋景 · 校园外观重建  |  01 南门中轴   ·   00 秋日航线'
    scene['尺寸依据']='IMG_5460 比例尺，中心水池为局部原点。尺寸为影像估算值。'
    scene['动画']='00 秋日航线 · 16s  |  1—384 帧 · 24 fps · 五个运镜段落'
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            s=a.spaces.active;s.clip_end=5200;s.clip_start=.13
            s.region_3d.view_distance=438;s.region_3d.view_location=(0,120,5)
            s.region_3d.view_rotation=cams['01'].rotation_euler.to_quaternion()
            s.region_3d.view_perspective='CAMERA';s.overlay.show_overlays=False
            s.shading.type='SOLID';s.shading.color_type='MATERIAL';s.shading.show_cavity=False
            s.shading.cavity_type='WORLD';s.shading.studiolight_rotate_z=radians(32)
    scene.render.filepath='//renders/shot_'
def save(filename):
    scene.camera=cams['01']
    scene.name='01  |  平度一中 · 静帧'
    notes=bpy.data.texts.new('读我 · 校园模型')
    notes.write("""山东省平度第一中学   /   秋
01 静帧：F12 渲染。点选相机，Ctrl + 数字小键盘 0 切换机位，或在场景属性指定相机。
02 漫游：右上方场景列表切换到 02，数字小键盘 0 查看相机，空格预览，Ctrl+F12 渲染动画。
镜头 00 是关键帧航线，1—384 帧，24 fps。相机 10 为正射，渲染建议 3200×3456、关合成器。
校园栏位按用途分组；树木共享网格，按对象着色；远景林在工作视口默认隐藏，仍参与最终渲染。
真实纹理与天空已打包，无需下载依赖项。模型按照片与示意图估算，非实测，重点为建筑外观与空间关系。
""")
    flightscene=scene.copy()
    flightscene.name='02  |  秋日航线 · 16s'
    flightscene.camera=cams['00']
    for n in flightscene.node_tree.nodes:
        if n.type=='R_LAYERS':n.scene=flightscene
    r=flightscene.render
    r.filepath='//renders/Flight.mp4';r.resolution_x=1920;r.resolution_y=1080
    r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
    r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD'
    r.ffmpeg.gopsize=24;r.ffmpeg.audio_codec='NONE'
    c=flightscene.cycles;c.samples=12;c.adaptive_threshold=.061;c.max_bounces=4;c.diffuse_bounces=1
    flightscene.use_fake_user=True
    c.use_animated_seed=False
    flightscene.frame_set(1)
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath and not im.packed_file:im.pack()
    for font in list(bpy.data.fonts):
        if not font.users and font.filepath!='<builtin>':bpy.data.fonts.remove(font)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(filename+'.blend')),compress=True)
def balance(i):
    az,el,sun,fill,ev=(-42,30,5.14,.985,.26)
    if i=='24':az,el,sun,fill,ev=(-141,58,3.1,1.85,1.69)
    elif i=='27':az,el,sun,fill,ev=(-40,52,3.4,1.87,1.32)
    elif i=='25':az,el,sun,fill,ev=(-60,49,4.48,1.27,.54)
    elif i=='09':az,el,sun,fill,ev=(-99,53,3.8,1.27,1.36)
    elif i=='26':az,el,sun,fill,ev=(-126,45,4.11,1.36,.58)
    elif i in ('05','19'):az,el,sun,fill,ev=(-139,36,3.9,1.38,.58)
    elif i in ('06','18'):az,el,sun,fill,ev=(-79,43,4.38,1.13,.42)
    elif i in ('03','15','08','16','17'):az,el,sun,fill,ev=(-63,43,4.17,1.19,.28)
    elif i in ('07','10','21'):az,el,sun,fill,ev=(-116,39,4.23,1.26,.32)
    elif i in ('12','13','14','22'):az,el,sun,fill,ev=(-126,27,4.83,1.22,.31)
    so=next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN')
    az=radians(az);el=radians(el)
    so.rotation_euler=Vector((cos(az)*cos(el),sin(az)*cos(el),sin(el))).to_track_quat('Z','Y').to_euler()
    so.data.energy=sun
    bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    scene.world.node_tree.nodes['Sky fill'].inputs[0].default_value=fill
    mp=next(n for n in scene.world.node_tree.nodes if n.type=='MAPPING')
    mp.inputs[2].default_value=(0.,0.,-.597-az)
    scene.view_settings.exposure=ev
def render(ids,width,samples,prefix):
    for i in ids.split(','):
        scene.use_nodes= i!='10';scene.camera=cams[i];scene.render.resolution_x=width;scene.render.resolution_y=round(width*(1.08 if i=='10' else .5625))
        scene.cycles.samples=samples;balance(i)
        scene.render.filepath=str(ROOT/'renders'/(prefix+i+'.png'))
        print('START SHOT',i,flush=True)
        bpy.ops.render.render(write_still=True)
def run(what,ids='01',w='1056',samples='4',prefix='v1_',saveas=''):
    configure(); light(); grade(); cameras(); flight()
    if 'axis' in what:
        import landmarks
        group('底板');block(0,120,-.08,600,600,.16,'pave')
        landmarks.build()
    if 'ground' in what or 'all' in what:
        import campus
        campus.build()
    for item,name in [('north','30 · 高塔与北区'),('south','20 · 教学区与艺术楼'),('sports','40 · 运动区')]:
        if item in what or 'all' in what:
            print('START',item,flush=True);zone(name);__import__(item).build();flush()
    if 'town' in what or 'all' in what:
        import town
        town.build()
    if 'all' in what:
        import lake, flora, life
        lake.build();flush();life.build();flush()
        import finish
        finish.city_detail();finish.floor_wear();finish.apply()
        flora.breeze(132,1.22)
    flush();bake_labels();setupview()
    print('SCENE',len(scene.objects),sum(len(a.vertices) for a in bpy.data.meshes),sum(len(a.polygons) for a in bpy.data.meshes),flush=True)
    if saveas:save(saveas)
    if ids!='none':render(ids,int(w),int(samples),prefix)
