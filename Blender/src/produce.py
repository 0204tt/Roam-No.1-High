"""Render the packed .blend without rebuilding geometry. Run from Blender in background mode."""
import bpy,sys,os,json
from pathlib import Path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from director import scene,ROOT,configure,cams,balance,render
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['audit']
configure()
cams.update({o.name[:2]:o for o in scene.objects if o.type=='CAMERA'})
(ROOT/'renders').mkdir(exist_ok=True)
def audit():
    data=bpy.data
    report=dict(version=bpy.app.version_string,scenes={s.name:s.camera.name for s in data.scenes},objects=len(scene.objects),meshes=len(data.meshes),
        vertices=sum(len(m.vertices) for m in data.meshes),
        polygons=sum(len(m.polygons) for m in data.meshes),
        triangles=sum(len(m.loop_triangles) for m in data.meshes),
        materials=len(data.materials),actions=len(data.actions),
        images={i.name:bool(i.packed_file) for i in data.images if i.source=='FILE'},
        fonts=[f.name for f in data.fonts if f.users and f.filepath!='<builtin>'],
        cameras=[cams[i].name for i in sorted(cams)],
        shots=[[m.name,m.frame] for m in scene.timeline_markers],
        layers={c.name:len(c.all_objects) for c in scene.collection.children},
        invalid=[m.name for m in data.meshes if m.validate(verbose=False,clean_customdata=False)])
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
    (ROOT/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    assert all(report['images'].values()) and len(report['cameras'])==29
    assert not report['invalid'] and len(report['scenes'])==2 and not report['fonts']
def anim(width=1920,samples=12):
    scene.camera=cams['00'];scene.use_nodes=True
    scene.frame_set(1);balance('01')
    c=scene.cycles
    c.samples=int(samples);c.adaptive_threshold=.061
    c.diffuse_bounces=1;c.max_bounces=4
    c.use_animated_seed=False
    r=scene.render
    r.resolution_x=int(width);r.resolution_y=round(int(width)*9/16)
    r.use_persistent_data=True
    if args[0]=='proof':
        for f in [1,38,72,73,148,149,185,224,225,304,305,384]:
            scene.frame_set(f)
            r.filepath=str(ROOT/'renders'/('take_%03d.png'%f))
            bpy.ops.render.render(write_still=True)
    else:
        r.image_settings.file_format='FFMPEG';f=r.ffmpeg
        f.format='MPEG4';f.codec='H264';f.constant_rate_factor='PERC_LOSSLESS';f.ffmpeg_preset='GOOD'
        f.gopsize=24;f.audio_codec='NONE'
        r.filepath=str(ROOT/'Pingdu.mp4')
        r.use_file_extension=True
        if len(args)>3:scene.frame_end=int(args[3]);r.filepath=str(ROOT/'temp'/'take_test.mp4')
        bpy.ops.render.render(animation=True)
if args[0]=='audit':audit()
elif args[0]=='stills':
    render(args[1],int(args[2]),int(args[3]),args[4] if len(args)>4 else 'Final_')
elif args[0]=='portfolio':
    render('01,03,06,28',3840,36,'Final_')
    render('02,04,05,07,08,09,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27',2560,28,'Final_')
    render('10',3200,26,'Final_')
elif args[0] in ['proof','movie']:anim(*args[1:3])
else:raise ValueError('Expected audit / stills / proof / movie / portfolio')
