"""Mux all 288 Cycles frames in order. Can run concurrently with classroom.py."""
from pathlib import Path
from subprocess import Popen,PIPE,run
import time
root=Path(__file__).resolve().parent
import os
ffmpeg=os.environ.get('FFMPEG') or 'ffmpeg'
movie=root/'class.mp4'
cmd=[ffmpeg,'-y','-hide_banner','-loglevel','error','-framerate','24','-f','image2pipe','-vcodec','png','-i','-',
     '-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,setsar=1,format=yuv420p',
     '-fps_mode','cfr','-r','24','-threads','5','-c:v','libx264','-preset','medium','-crf','15',
     '-g','48','-profile:v','high','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
     '-movflags','+faststart','-video_track_timescale','24000',str(movie)]
p=Popen(cmd,stdin=PIPE)
for i in range(1,289):
    f=root/'frames'/f'f{i:04d}.png'
    for _ in range(2000):
        if f.exists() and f.stat().st_size>1000:
            png=f.read_bytes()
            if png.endswith(b'IEND\xaeB\x60\x82'): break
        time.sleep(.15)
    else:raise RuntimeError('Missing '+str(f))
    p.stdin.write(png)
    if i%48==0:print('Frames:',i,flush=True)
p.stdin.close()
if p.wait():raise RuntimeError('Encode failed')
check=run([ffmpeg,'-hide_banner','-nostats','-i',str(movie),'-map','0:v','-f','null','-'],capture_output=True)
log=check.stderr.decode(errors='replace')
print(log[-1800:])
assert check.returncode==0 and '1920x1080' in log and '24 fps' in log and '00:00:12.00' in log and '288' in log
run([ffmpeg,'-y','-hide_banner','-loglevel','error','-i',str(movie),'-vf',
     'select=not(mod(n\\,24)),scale=480:270,tile=3x4','-frames:v','1',str(root/'contact.png')],check=True)
