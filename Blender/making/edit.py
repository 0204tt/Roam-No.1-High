"""Build 24p edit decisions, preserve source cuts. Run with python making/edit.py all, then titles.py and finish."""
import sys, subprocess as sp, re, os, json, time, math
from pathlib import Path
here=Path(__file__).resolve().parent
os.chdir(here)
ff=os.environ.get('FFMPEG') or str(next((here/'tools').rglob('ffmpeg*.exe'), 'ffmpeg'))
work=here/'working'
work.mkdir(exist_ok=True)
video=here.parent/'Pingdu_MakingOf.mp4'
bg='0x102130'
render='../renders/'
map_ref=os.environ.get('PINGDU_MAP', '../refs/5460.webp')
shots=[
('01_title',0,6),('02_atlas',6,15),('03_site',15,27),('04_class',27,39),('05_inscription',39,48),
('06_volume',48,49.5),('07_axis',49.5,51),('08_arch',51,52.5),('09_sun',52.5,57),
('10_water',57,66),('11_camera',66,75),('12_sequence',75,78),('13_movie',78,94),('14_end',94,96)]
starts=[round(24*a) for t,a,b in shots]
spans=[round(24*(b-a)) for t,a,b in shots]
def ffmpeg(*args,log=None,quiet=False):
    call=[ff,'-hide_banner','-nostdin','-y','-loglevel','error' if quiet else 'info','-nostats',*map(str,args)]
    if log is None: sp.run(call,check=True);return
    with open(work/(log+'.log'),'wb') as f:
        proc=sp.run(call,stdout=f,stderr=sp.STDOUT)
    if proc.returncode:
        print((work/(log+'.log')).read_text(encoding='utf8',errors='replace')[-1600:])
        raise RuntimeError('encoder failed: '+str(proc.returncode))
def seg(i):return work/(shots[i][0]+'.mp4')
def make(i,inputs,graph):
    t=shots[i][0];tic=time.time()
    print('▶',t,' |',spans[i],'frames', flush=True)
    inf=[]
    for inp in inputs:inf.extend(['-i',inp])
    graph=graph.strip().rstrip(';')+'[stem];[stem]fps=24,setsar=1,format=yuv420p,settb=1/24,setpts=N[v]'
    (work/(t+'.ffgraph')).write_text(graph,encoding='utf8')
    ffmpeg('-filter_complex_threads','6',*inf,'-filter_complex',graph,
           '-map','[v]','-an','-frames:v',spans[i],'-r','24','-fps_mode','cfr',
           '-video_track_timescale','24000','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
           '-c:v','h264_nvenc','-preset','p4','-rc','vbr','-cq','12','-b:v','0','-g','24','-bf','2',seg(i),log=t)
    detail=(work/(t+'.log')).read_text(encoding='utf8',errors='replace')
    found=re.findall(r'frame=\s*(\d+)',detail)[-1]
    if int(found)!=spans[i]:raise ValueError('Unexpected frame count: '+found+' vs '+str(spans[i]))
    print('✓',t,' |',found,'frames • %.1fs'%(time.time()-tic),flush=True)
def still(n,z0=1.,z1=1.06,x=.5,y=.5,offset=0,k=0,big=3):
    # Use high-res 4:4:4 subpixel overscan while animating the lens to reduce pixel stepping.
    return (f'[{k}:v]scale={1920*big}:{1080*big}:flags=lanczos:out_color_matrix=bt709,format=yuv444p,'
        f"zoompan=z='{z0}+({z1-z0})*(on+{offset})/{n-1}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d={n-offset}:s=1920x1080:fps=24,"
        'setsar=1,format=yuv420p,settb=1/24,setpts=N')
def slide(i,one,two,st,dur,kind='wipeleft',z=(1,1.06,.5,.5),add=''):
    n=spans[i]
    f=still(n,*z)+'[A];'+still(n,*z,offset=round(st*24),k=1)+f'[B];[A][B]xfade=transition={kind}:offset={st}:duration={dur}'+add
    make(i,[one,two],f)
def cut(i):
    n=spans[i]
    if i==0:
        slide(i,'shots/wire28.png',render+'Final_28.png',1.5,2.5,'wipeleft',(1.005,1.085,.54,.43),',fade=t=in:s=0:n=10:color=0x0c1926')
    if i==1:
        # Equal scales and fixed projection; top and bottom edges stop inside the original map.
        plate=('color=c='+bg+':s=1920x1080:r=24:d=9,drawgrid=w=96:h=96:x=0:y=0:t=1:c=0xffffff@0.036[paper];'
            '[0:v]crop=1188:1282:90:600,scale=720:776:flags=lanczos:out_color_matrix=bt709,setsar=1,format=yuv420p[map];')
        each='crop=2722:2936:226:208,scale=720:776:flags=lanczos:out_color_matrix=bt709,setsar=1,format=yuv420p,loop=loop=215:size=1:start=0,settb=1/24,setpts=N,fps=24'
        g=plate+f'[1:v]{each}[w];[2:v]{each}[c];[w][c]xfade=transition=wiperight:offset=4.5:duration=2.25,trim=end_frame=216,fade=t=in:st=0.55:d=0.65:color={bg}[plan];'
        g+='[paper][map]overlay=x=164:y=140:format=yuv420[a];[a][plan]overlay=x=1036:y=140:format=yuv420'
        make(i,[map_ref,'shots/wire10.png',render+'Final_10.png'],g)
    if i in (2,3,4,12):
        name={2:'shots/assembly.mp4',3:'classroom/class.mp4',4:'stone/stone.mp4',12:'../Pingdu.mp4'}[i]
        g='[0:v]setpts=PTS-STARTPTS,trim=end_frame='+str(n)
        if i==12:g+=',fade=t=out:s=367:n=17:color='+bg
        make(i,[name],g)
    if i in (5,6,7):
        file=['arch_01','axis_01','r1_01'][i-5]
        make(i,[render+file+'.png'],still(n,1.001,1.034,.5,.5,big=2))
    if i==8:
        slide(i,render+'r2_09.png',render+'Final_09.png',1.458333333,0.041667,'fade',(1.00,1.088,.5,.56))
    if i==9:
        slide(i,render+'r4_06.png',render+'Final_06.png',2.5,3,'wiperight',(1.,1.135,.433,.67))
    if i==10:
        # fixed 1440 x 810 frame from reference and matching view; no digital crop on the render
        each='scale=1440:810:flags=lanczos:out_color_matrix=bt709,format=yuv420p,setsar=1,loop=loop=215:size=1:start=0,settb=1/24,setpts=N,fps=24'
        g=f'[0:v]crop=1206:678:0:138,{each}[A];[1:v]scale=1440:810:flags=lanczos,format=yuv420p,setsar=1,tpad=start_mode=clone:start=18:stop_mode=clone:stop=155,settb=1/24,setpts=N,fps=24[B];[2:v]{each}[C];'
        g+='[A][B]xfade=transition=fade:offset=2.5:duration=0.5[p];[p][C]xfade=transition=wipeleft:offset=5:duration=2,trim=end_frame=216,format=yuv420p,pad=1920:1080:240:132:color='+bg
        make(i,['../refs/5454.png','shots/solve.mp4',render+'Final_01.png'],g)
    if i==11:
        g='[0:v]split=5[A][B][C][D][E];'
        for j,(p,cx) in enumerate([(0,.5),(72,.51),(148,.45),(224,.63),(304,.482)]):
            g+=(f'[{chr(65+j)}]trim=start_frame={p}:end_frame={p+72},setpts=PTS-STARTPTS,scale=1152:648:flags=lanczos,'
                f'crop=336:648:{2*round((cx*1152-168)/2)}:0,setsar=1,fade=t=in:s={2*j}:n=7:color={bg}[cut{j}];')
        g+='[cut0][cut1][cut2][cut3][cut4]xstack=inputs=5:layout=0_0|352_0|704_0|1056_0|1408_0:fill='+bg+',pad=1920:1080:88:174:color='+bg
        make(i,['../Pingdu.mp4'],g)
    if i==13:make(i,[],f'color=c={bg}:s=1920x1080:r=24:d=2')
def playlist():
    entries=''.join("file '"+p[0]+".mp4'\nduration %.6f\n"%(p[2]-p[1]) for p in shots)
    (work/'reel.txt').write_text(entries,encoding='utf8')
    return ['-f','concat','-safe','0','-i','working/reel.txt']
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    for num in sys.argv[1:]:
        if num=='all':
            for i in range(len(shots)):cut(i)
        elif num=='still':
            for i in (0,1,5,6,7,8,9,10,11,12,13):cut(i)
        elif num=='native':
            for i in (2,3,4):cut(i)
        else:cut(int(num)-1)
    playlist()
