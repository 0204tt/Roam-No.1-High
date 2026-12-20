"""抬头，树梢是金色的   |   original cue for 从平面图到秋日校园

32 bars · 80 bpm · concert D. Stereo, 48 kHz. All instrumental voices,
transients, pitch drift, early reflections and room responses are generated
here. No samples, MIDI files, online assets or plug-ins. Run: python score.py
"""
from pathlib import Path
from functools import lru_cache
import math, wave, time
import numpy as np

SR, B, LENGTH = 48000, .75, 96
N = SR * LENGTH
TAU = math.tau
R = np.random.default_rng(190217)
U = R.uniform
music = np.zeros((2, N), np.float32)
send = np.zeros(N, np.float32)


def pitch(n):
    return 440 * (2 ** ((n - 69) / 12))


def seconds(d):
    return np.arange(round(SR*d), dtype=np.float32) / SR


def smooth(x):
    u = np.clip(x, 0, 1)
    return u*u*(3-2*u)


def noise(n):
    return R.standard_normal(n, dtype=np.float32)


def band(n, lo, hi):
    f = np.fft.rfftfreq(n, 1/SR).astype('f')
    gain = 1/np.sqrt((1+(lo/(f+1))**4)*(1+(f/hi)**6))
    a = np.fft.irfft(np.fft.rfft(noise(n))*gain, n)
    return a/max(1e-7,a.std())


def mix(t, a, level, pan=0., room=.2):
    offset = round(t*SR)
    start = max(0, -offset)
    end = min(len(a), N-offset)
    if end<=start:return
    v = a[start:end]*level
    i = slice(offset+start,offset+end)
    music[0,i] += v*math.sqrt(1-pan)
    music[1,i] += v*math.sqrt(1+pan)
    send[i] += v*room


def formant(f):
    def peak(c,w):
        return math.exp(-.5*((f-c)/w)**2)
    return .83 + .29*peak(252,73)+.24*peak(496,100)+.20*peak(723,82)-.18*peak(901,70)+.21*peak(1284,245)


@lru_cache(60)
def wire(n, pluck=False):
    """Two slightly offset strings. Stretched, two-stage decaying harmonics,
    prominent low-mid partials, weak upper partials near the hammer node."""
    f = pitch(n)
    t = seconds(4.9 if not pluck else 2.45)
    low = max(0, min(1,(57-n)/23))
    out = np.zeros((2,len(t)), 'f')
    stiffness = (.000148 + .000052*2**((n-51)/7.5)) if not pluck else .000018
    damping = (.97+.00279*f) if not pluck else (2.32+.0024*f)
    partials = [1.0,.54,.33,.22,.14,.096,.066,.028,.046,.051,.031,.024,.017,.012,.009]
    for k,amp in enumerate(partials,1):
        freq=f*k*math.sqrt(1+stiffness*(k*k-1))
        if freq>8800:break
        if pluck:
            amp = math.sin(.215*math.pi*k)/(k**1.52)
        amp *= U(.80,1.145)*formant(freq)*(1+.18*low*min(k-1,3))
        rate=damping*(.88+.364*(k-1)**1.19)
        envelope = .6*np.exp(-rate*t)+.4*np.exp(-rate*.51*t)
        if not pluck:envelope += min(3.17,.257*(k-1)+.46)*np.exp(-t*(11.74+1.13*k))
        envelope *= .92+.08*np.exp(-.5*t)
        initial = U(-.93,.93) + (math.pi if (not pluck and k>=8) else 0)
        for j in (0,1):
            detune = (-1 if j==0 else 1)*(.086+f*.000695)*k * (.63 if pluck else 1)
            phase = (TAU*(freq+detune))*t + initial + (.07*k*j)
            out[j] += amp*envelope*np.sin(phase)
    # The hammer and bridge settle before the free string oscillation.
    attack=(.0029+.0023*low if not pluck else .0029)
    out *= (1-np.exp(-t/attack))*(1-smooth((t-t[-1]+.32)/.32))
    return out


def piano(beat,n,length,velocity,pluck=False):
    t0=beat*B+U(-.014,.014)
    dry=wire(n,pluck)
    release=.23 if pluck else .55+.14*(n<53)
    dur=min(dry.shape[1]/SR,B*length+release)
    t=seconds(dur)
    damping=1-smooth((t-dur+release)/release)
    v=velocity*U(.88,1.087)*(.87 if n<48 else 1)
    pos=np.clip((n-58)*.008+U(-.038,.038),-.32,.32) if not pluck else -.31+U(-.04,.04)
    for j in (0,1):
        mix(t0,dry[j,:len(t)]*damping,v*(.524 if j==0 else .476),
            pos+.253*(2*j-1),.32 if pluck else .34)
    # Felt contact, soft keybed, and quiet damper return.
    u=seconds(.15)
    thud=band(len(u),84,466)*np.exp(-u*48)
    strike=band(len(u),550,3900)*np.exp(-u*122)
    mix(t0-.0018,(thud*.565+strike*.28)*(1-np.exp(-u*965)),v,pos,.09)
    if length>.9 and not pluck:
        mix(t0+length*B,band(len(u),280,1780)*np.exp(-u*47)*smooth(u/.009),.012*v,pos,.16)


def strings(t0,n,dur,lev,pan,low=False):
    """Small divisi ensemble, not a looped pad. Each bow has independent
    attacks, finger drift, subtle vibrato, a diffuse halo and a bow change."""
    freq=pitch(n)
    for j in range(3 if not low else 2):
        span=dur+U(.52,.96)
        t=seconds(span)
        drift=np.interp(t,np.linspace(0,span,round(span*3)+3),R.normal(0,.0012,round(span*3)+3)).astype('f')
        drift+=U(-.00255,.00255)+.00183*np.sin(TAU*t*U(4.6,5.45)+U(0,6.28))*smooth(t/.6)
        phase=(t+np.cumsum(drift,dtype=np.float64).astype('f')/SR)*(TAU*freq)+U(0,TAU)
        a=np.zeros_like(t)
        for k in range(1,14):
            f=k*freq
            if f>7200:break
            gain = (k**(-1.29 if low else -1.17))*U(.74,1.19)*formant(f)
            gain *= (.74 if k==1 and not low else 1) * math.exp(-f/3000)
            a+=gain*np.sin(k*phase+U(0,TAU))
        env=smooth(t/U(.54,1.18))*smooth((span-t)/U(.82,1.44))
        env*=.93+.092*np.sin(t*U(1.45,2.9)+U(0,TAU))
        # A single slow bow change keeps longer sustained notes breathing.
        if dur>4:env*=1-.15*np.exp(-((t-U(2.05,3.16))/.17)**2)
        mix(t0+U(-.32,-.061),a*env,lev*(.54 if low else .49),
            np.clip(pan+U(-.245,.245),-.72,.72),.36)
    t=seconds(dur+.65)
    env=smooth(t/.76)*smooth((dur+.65-t)/1.24)
    mix(t0-.12,band(len(t),620,3470)*env,lev*.037,pan,.45)


def pulse(beat,v):
    t=seconds(.46)
    knock=np.sin(TAU*(54*t+.86*(1-np.exp(-43*t))))*np.exp(-13.9*t)
    edge=band(len(t),114,340)*.38*np.exp(-40*t)
    mix(beat*B+.012,(knock+edge)*smooth(t/.009),v,0,.083)


def brush(beat,v,side):
    t=seconds(U(.131,.20))
    swish=band(len(t),2400,U(4800,7600))*np.exp(-24*t)*smooth(t/U(.01,.025))*smooth((t[-1]-t)/.03)
    mix(beat*B+U(-.019,.023),swish,v,side,.21)


def breath(end,level):
    t=seconds(3.05)
    env=smooth(t/2.55)**2*smooth((3.05-t)/.72)
    for p in (-.61,.61):
        mix(end-2.52,band(len(t),660,4150)*env,level,p,.33)


# Bass, open fifth / suspended bass, tenor, alto, upper colour. No sampled
# performances. All melody entries are (beat, MIDI pitch, held beats).
H = [
 (38,45,54,57,64),(43,50,54,59,62),                 # 0–6 · autumn light
 (47,54,57,62,66),(49,52,57,59,64),(42,50,54,57,64),
 (43,50,54,59,62),(42,50,57,62,64),(40,47,55,59,62),(45,52,57,61,64),
 (38,45,54,57,64),(47,54,57,62,66),(43,50,55,59,66),(45,52,57,61,64),
 (42,49,52,57,61),(43,50,54,59,62),(45,50,54,57,62),
 (40,47,54,55,62),(38,47,54,59,62),(43,50,54,59,62),
 (45,52,57,61,64),(47,54,61,62,66),(42,49,52,57,61),
 (43,50,54,59,62),(42,50,57,62,64),(40,47,55,59,66),(45,52,57,62,64),
 (38,45,54,57,64),(49,52,57,61,64),(47,54,57,62,66),(43,50,54,59,62),
 (38,45,54,57,64),(38,45,50,54,62)
]
M = [
 [(0,66,1.3),(1.47,69,.49),(2,76,.84),(3,74,1.4)],
 [(.51,71,.87),(1.53,69,2.18)],
 [(.04,62,1.34),(1.51,66,.79),(2.52,69,1.12)],
 [(.03,64,1.96),(2.51,61,.83),(3.46,59,.51)],
 [(0,57,1.63),(2.01,62,.77),(3.03,64,.68)],
 [(0,66,1.38),(1.51,67,.47),(2.04,71,1.72)],
 [(.46,69,1.87),(2.58,66,.59),(3.49,62,.56)],
 [(0,64,1.58),(1.98,59,.84),(3.01,62,1.37)],
 [(.52,64,1.35),(2.05,61,.72),(3.47,64,.46)],
 [(0,66,.86),(1,69,.86),(2.47,76,.53),(3.02,74,.94)],
 [(0,73,.8),(1.06,71,1.08),(2.55,66,1.46)],
 [(.03,67,1.02),(1.49,71,.53),(2.02,74,1.16),(3.52,78,.46)],
 [(0,76,1.34),(1.5,73,.43),(2,69,1.7)],
 [(.55,64,1.46),(2.49,61,.83),(3.51,59,.43)],
 [(0,62,1.98),(2.53,66,.49),(3.02,67,.82)],
 [(0,69,2.61),(3.46,57,.46)],
 [(.01,59,.96),(1.08,62,.88),(2.48,66,1.78)],
 [(.52,64,.62),(1.5,62,.52),(2.05,57,1.78)],
 [(0,59,1.21),(1.46,62,.48),(2.05,67,1.15),(3.27,69,.67)],
 [(0,73,1.36),(1.51,71,.47),(2.02,69,1.35),(3.54,64,.5)],
 [(.04,66,.92),(1.49,69,.48),(2.05,74,1.31),(3.51,73,.49)],
 [(0,69,1.84),(2.03,64,.83),(3,66,.93)],
 [(.02,67,1.04),(1.5,71,.44),(2,74,1.68)],
 [(.06,76,.99),(1.49,74,1.12),(2.98,69,.96)],
 [(0,71,1.47),(1.46,69,.51),(2,67,.92),(3.02,66,.96)],
 [(0,64,1.59),(2.01,62,.92),(3.03,61,.57),(3.75,64,.26)],
 [(0,66,.86),(1.02,69,.77),(1.96,76,.97),(3.01,74,1.37)],
 [(.45,73,1.16),(1.88,69,.92),(3.05,76,.87)],
 [(0,78,1.54),(1.56,76,.45),(2.02,74,.86),(3.02,71,.91)],
 [(0,69,1.22),(1.47,67,.52),(2,66,.94),(3.05,64,.89)],
 [(0,62,1.52),(1.53,66,.96),(2.6,69,1.2)],
 [(.03,62,3.2)]
]
LEVEL=[.84,.68,.53,.54,.59,.65,.69,.71,.74,.79,.76,.83,.72,.58,.58,.5,
       .59,.62,.68,.73,.80,.78,.83,.88,.82,.71,1.,.94,.99,.9,.78,.51]
STR=[.32,.35,.08,.11,.14,.26,.34,.41,.44,.49,.50,.55,.38,.16,.14,.21,
     .21,.28,.36,.4,.47,.48,.56,.56,.64,.53,.75,.71,.78,.74,.57,.17]


def perform():
    for bar,(chord,phrase,loud,bed) in enumerate(zip(H,M,LEVEL,STR)):
        at=4*bar
        # Principal phrase, with a quiet lower octave on the three crests.
        for i,(p,n,dur) in enumerate(phrase):
            v=(.292+.375*loud)*(.78 if dur<.61 else 1.0)
            if i==0:v*=1.06
            piano(at+p,n,dur+.22,v)
            if bar in (11,20,22,23,26,27,28,29) and n>=71 and dur>=.8:
                piano(at+p-.023,n-12,dur*.91,.31*loud)
        if bar==31:break
        # Spread the left hand; leave actual rests around the calligraphy.
        piano(at+.026,chord[0],4.1,.64*loud)
        piano(at+.082,chord[2],3.5,.32*loud)
        if bar not in (2,4,13,15,16):
            piano(at+U(.12,.18),chord[3],3.18,.23*loud)
        if bar not in (13,15,30):
            piano(at+(.78 if bar%3==0 else 1.01),chord[1],2.4,.38*loud)
        if bar in (0,2,5,6,8,10,11,14,17,19,21,23,24,26,28,29):
            piano(at+2.49,chord[2],1.47,.32*loud)
        if bar in (6,9,12,17,20,23,25,27,29):
            piano(at+3.53,chord[1],.75,.24*loud)
        if bar==30:
            piano(at+.19,50,6,.30);piano(at+.25,57,5,.26)
        # Inward plucked figure. Changes register and pace with the edit.
        if bar in range(5,13) or bar in range(17,30):
            variants=[[(.49,1),(1.53,3),(2.06,2),(3.49,4)],
                      [(.52,2),(1.03,3),(2.48,4),(3.03,3)],
                      [(.47,1),(1.47,2),(2.54,3)],
                      [(.51,1),(1.03,3),(1.54,4),(2.51,2),(3.54,3)]]
            pattern=variants[(bar+bar//5)%4]
            if bar in (8,12,21,25,29):pattern=pattern[:-1]
            for p,k in pattern:
                piano(at+p,chord[k],1.38,.365*loud,True)
            if bar in (9,11,19,22,24,26,27,28):
                pulse(at,.165*loud);pulse(at+2.54,.103*loud)
                for p in (.51,1.03,1.52,2.52,3.07,3.54):
                    brush(at+p,loud*(.022 if p%1<.2 else .047),.28)
        elif bar in (1,4,14,16):
            piano(at+2.1,chord[1]+12,1.8,.145,True)
        # Bowed voices are played in sections, never locked to the attacks.
        duration=4.87 if bar==30 else 3.
        strings(at*B,chord[0],duration,.63*bed,-.17,True)
        strings(at*B+.19,chord[2],duration-.12,.33*bed,.36)
        if bed>.25 or bar in (14,15):
            strings(at*B+.055,chord[3],duration-.07,.245*bed,-.36)
        if bar in (6,10,14,19,22,24,27,29):
            strings(at*B+.32,chord[4],2.61,.173*bed,.49)
        if bar in (22,26,27,28,29):
            strings(at*B-.09,chord[1],3.,.29*bed,.175)
    for cut,level in ((15,.012),(27,.016),(48,.012),(66,.017),(78,.026),(90,.014)):
        breath(cut,level)


def convolve(a,ir):
    n=1<<19; size=n-len(ir)+1
    out=np.zeros(len(a)+n,'f')
    kernel=np.fft.rfft(ir,n)
    for i in range(0,len(a),size):
        out[i:i+n]+=np.fft.irfft(np.fft.rfft(a[i:i+size],n)*kernel,n)
    return out[:len(a)]


def room():
    t=seconds(3.65)
    for channel in (0,1):
        ir=(band(len(t),153,3650)*np.exp(-2.5*t)+band(len(t),1430,7610)*.51*np.exp(-4.3*t))
        ir*=smooth((t-.019)/.048)
        ir*=.71/np.linalg.norm(ir)
        for delay,vol in ((.013,.38),(.022,.27),(.035,-.24),(.053,.19),(.068,-.153),(.098,.124)):
            ir[round((delay+U(-.002,.002))*SR)]+=vol
        music[channel]+=convolve(send,ir)


def finish():
    # Broad, linear-phase tonal correction and gentle stereo-linked glue.
    size=8192
    f=np.fft.rfftfreq(size,1/SR)
    eq=np.interp(f,[0,24,42,72,145,260,460,830,1900,3300,6600,12000,20000],
                 [0,0,.5,.94,.97,.84,.88,1,1.13,1.14,1.,.73,.04])
    ir=np.roll(np.fft.irfft(eq),size//2).astype('f')*np.hanning(size).astype('f')
    for j in range(2):
        music[j]=convolve(np.pad(music[j],(0,size//2)),ir)[size//2:]
    grid=np.arange(N//2400)*2400+1200
    energy=np.sqrt(np.mean(music.reshape(2,-1,2400)**2,axis=(0,2)))
    envelope=np.convolve(energy,np.hanning(15)/7,'same')
    ref=np.quantile(envelope,.76)
    gain=np.minimum(1,(ref/(envelope+.0001))**.46)
    music[:]*=np.interp(np.arange(N),grid,gain).astype('f')
    music[:]*=(.152/np.sqrt(np.mean(music**2)))
    music[:]=.967*np.tanh(music/.967)
    music[:]*=min(1.,.85/np.max(np.abs(music)))
    end=seconds(2.42)
    music[:,-len(end):]*=smooth((end[-1]-end)/2.42)
    music[:,:960]*=smooth(np.arange(960)/960)
    assert np.isfinite(music).all() and music.shape==(2,4608000)
    m=music.T
    out=np.rint(m*32767+(R.random(m.shape,dtype='f')-R.random(m.shape,dtype='f'))*.75).astype('<i2')
    out[-128:]=0;out[:32]=0
    with wave.open(str(Path(__file__).with_name('score.wav')),'wb') as file:
        file.setparams((2,2,SR,N,'NONE','not compressed'))
        file.writeframes(out.tobytes())
    db=lambda a:20*np.log10(np.maximum(a,1e-8))
    rms=lambda a:np.sqrt(np.mean(a**2))
    print('dBFS peak %.2f RMS %.2f stereo corr %.3f' % (
        db(np.max(abs(m))),db(rms(m)),np.corrcoef(music)[0,1]))
    for i,j in zip((0,6,15,27,39,48,66,78,90,94,95),(6,15,27,39,48,66,78,90,94,95,96)):
        s=m[i*SR:j*SR]
        print('%02d-%02d s   peak %5.1f  rms %5.1f'%(i,j,db(np.max(abs(s))),db(rms(s))))


if __name__=='__main__':
    t=time.time()
    perform();room();finish()
    print('seconds to synthesize:',round(time.time()-t,2))
