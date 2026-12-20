"""Online finish: render timed graphics, score and chapter marks in a flat H.264/AAC MP4."""
from edit import *
import titles
def finish(mode='preview'):
    titles.write()
    names=['秋在一中','从卫星图定比例','校园分层搭建','教学楼与连廊','校名石题字','水杉路布光','东湖水面材质','南门机位校准','五段运镜','秋日校园漫游']
    start=[0,6,15,27,39,48,57,66,75,78,96]
    meta=';FFMETADATA1\ntitle=秋在一中｜山东省平度第一中学 · Blender 建模手记\ncomment=依据校园影像和 Blender 工程重演建模过程，含历版试渲与成片。\n'
    for i,name in enumerate(names):
        meta+='[CHAPTER]\nTIMEBASE=1/1000\nSTART=%i\nEND=%i\ntitle=%s\n'%(1000*start[i],1000*start[i+1],name)
    Path('chapters.txt').write_text(meta,encoding='utf8')
    vf="settb=1/24,setpts=N,ass=graphics.ass"
    if mode=='preview':
        target=work/'screening.mp4'
        vf+=',scale=1280:720:flags=lanczos'
        h=['-c:v','h264_nvenc','-preset','p4','-rc','vbr','-cq','19','-b:v','0','-g','48']
    elif mode=='mobile':
        target=here.parent/'Pingdu_MakingOf_720p.mp4'
        vf+=',scale=1280:720:flags=lanczos'
        h=['-c:v','libx264','-threads','10','-crf','21','-preset','fast','-profile:v','high','-level:v','3.1','-maxrate','2900k','-bufsize','4M','-g','48','-keyint_min','12','-force_key_frames',','.join(map(str,start[:-1]))]
    else:
        target=video
        h=['-c:v','libx264','-threads','12','-crf','16.5','-preset','fast','-profile:v','high','-level:v','4.1','-maxrate','36M','-bufsize','48M','-g','48','-keyint_min','12','-force_key_frames',','.join(map(str,start[:-1]))]
    ffmpeg(*playlist(),'-i','music/score.wav','-f','ffmetadata','-i','chapters.txt',
           '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-metadata:s:a:0','language=zho','-metadata:s:v:0','language=zho',
           '-vf',vf,'-r','24','-fps_mode','cfr','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
           *h,'-c:a','aac','-ar','48000','-b:a','160k' if mode=='mobile' else '256k','-movflags','+faststart','-video_track_timescale','24000','-t','96',target,log=mode)
    print(mode,target.stat().st_size,flush=True)
    if mode=='final':
        ffmpeg('-ss','2.75','-i',target,'-frames:v','1','-q:v','2','-update','1','cover.jpg',quiet=True)
if __name__=='__main__':finish(sys.argv[1] if len(sys.argv)>1 else 'preview')
