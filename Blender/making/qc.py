"""Decode the two deliverables to check streams, cue duration, and sync."""
from edit import *
def verify(path,res):
    name='qc_'+str(res)
    ffmpeg('-xerror','-i',path,'-map','0:v:0','-map','0:a:0','-vf','blackdetect=d=0.45:pix_th=0.03','-af','volumedetect','-f','null','-',log=name)
    x=(work/(name+'.log')).read_text(encoding='utf8',errors='replace')
    streams=[l.strip() for l in x.splitlines() if 'Stream #' in l and ('Video: h264' in l or 'Audio: aac' in l)]
    assert 'time=00:01:36.00' in x and 'Duration: 00:01:36.00' in x and int(re.findall(r'frame=\s*(\d+)',x)[-1])==2304
    assert str(res)+'x' in streams[0] and '24 fps' in streams[0]
    assert len(streams)==2 and '48000 Hz, stereo' in streams[1]
    assert 'black_start:' not in x
    assert 'Chapter #0:9' in x
    print(path.name,round(path.stat().st_size/1000000,1),'MB, full decode 2304 frames; chapters verified')
    print(*streams,sep='\n')
    print('Levels:',[l.split(']')[-1].strip() for l in x.splitlines() if 'max_volume:' in l or 'mean_volume:' in l])
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    for p,r in ((video,1920),(here.parent/'Pingdu_MakingOf_720p.mp4',1280)):
        if len(sys.argv)==1 or str(r) in sys.argv[1:]:verify(p,r)
