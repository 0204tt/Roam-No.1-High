"""Kinetic type, captions, measuring bars and two registration displays; rendered in ASS at full 1920 x 1080."""
from pathlib import Path
from math import *
import sys
here=Path(__file__).resolve().parent
header="""[Script Info]
Title: 秋在一中 · Blender 建模手记
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 1920
PlayResY: 1080
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Print,Microsoft YaHei,48,&H00F5F6FC,&H00FFFFFF,&H00171D20,&H90303030,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
events=[]; subtitles=[]
ink='112332'; ochre='E9693B'; warm='FFB26F'; cream='FFF8EC'; paper='F5F1E8'; silver='BCCDD2'; slate='45515C'; white='FFFFFF';teal='7DDFD3'
serif='Source Han Serif SC Heavy'
sans='Microsoft YaHei'
latin='Segoe UI Semibold'
mono='Consolas'
def timecode(t):
    t=round(t*100);h,t=divmod(t,360000);m,t=divmod(t,6000);s,t=divmod(t,100);return f'{h}:{m:02d}:{s:02d}.{t:02d}'
def color(hexcode):return '&H'+hexcode[4:]+hexcode[2:4]+hexcode[:2]+'&'
def emit(a,b,layer,tags,text):
    events.append('Dialogue: %s,%s,%s,Print,,0,0,0,,{%s}%s'%(layer,timecode(a),timecode(b),tags,text))
def alpha(op):return '&H%02X&'%max(0,min(255,round(255*(1-op))))
def pos(x,y):return rf'\pos({round(x)},{round(y)})'
def move(x,y,xx,yy,ms=0,offset=0):
    return r'\move(%s,%s,%s,%s%s)'%(round(x),round(y),round(xx),round(yy),',%i,%i'%(offset,ms+offset) if ms else '')
def fade(f):
    if not f:return ''
    if type(f) in (int,float):f=(f,f)
    return r'\fad(%s,%s)'%f
def word(a,b,x,y,s,size=42,c=cream,font=sans,weight=0,an=5,gap=0,fad=170,op=1.,layer=7,aux='',slide=0,shadow=0):
    positioning=move(x,y+slide,x,y,460) if slide else pos(x,y)
    tags=rf'\an{an}'+positioning+rf'\fn{font}\fs{size}\b{weight}\fsp{gap}\1c{color(c)}\1a{alpha(op)}'+fade(fad)
    if shadow:tags+=rf'\3c{color("000814")}\3a&H87&\bord{shadow}\blur{shadow*2}\shad0'
    emit(a,b,layer,tags+aux,s)
def draw(a,b,path,c,at,layer=3,op=1.,fad=0,aux=''):
    tags=r'\an7'+at+rf'\p1\bord0\shad0\1c{color(c)}\1a{alpha(op)}'+fade(fad)+aux
    emit(a,b,layer,tags,path)
def block(a,b,x,y,w,h,c,op=1.,fad=0,layer=3,aux='',to=None):
    at=move(x,y,to[0],to[1]) if to else pos(x,y)
    w=round(w);h=round(h)
    draw(a,b,f'm 0 0 l {w} 0 {w} {h} 0 {h} 0 0',c,at,layer,op,fad,aux)
def rise(w=380):return rf'\fscx1\t(0,{w},0.8,\fscx100)'
def circle(x,y,r,back=False):
    a=(x,y-r);b=(x+r,y);c=(x,y+r);d=(x-r,y);k=r*.5523
    coords=[a,(x+k,y-r),(x+r,y-k),b,(x+r,y+k),(x+k,y+r),c,(x-k,y+r),(x-r,y+k),d,(x-r,y-k),(x-k,y-r),a]
    if back:coords=coords[::-1]
    return 'm %i %i b '%a+' '.join('%i %i'%(round(xx),round(yy)) for xx,yy in coords[1:])
def ring(a,b,x,y,r,c=warm,op=.98,wd=3,fad=130,layer=6):
    draw(a,b,circle(r,r,r)+' '+circle(r,r,r-wd,True),c,pos(x-r,y-r),layer,op,fad)
def target(a,b,x,y,r=23,active=True):
    ring(a,b,x,y,r+2,'0B1821',.82,6,fad=130)
    ring(a,b,x,y,r,warm,1.,3,fad=130)
    for xx,yy,ww,hh in [(-r-8,-1,12,2),(r-4,-1,12,2),(-1,r-4,2,12),(-1,-r-8,2,12)]:
        block(a,b,x+xx,y+yy,ww,hh,cream,.95,120,6)
    if active:
        draw(a,b,circle(3,3,3),cream,pos(x-3,y-3),8,1,110)
def frame(a,b,x,y,w,h,c=silver):
    for xx in (x,x+w):
        for yy in (y,y+h):
            block(a,b,xx if xx==x else xx-30,yy,30,2,c,.78,140)
            block(a,b,xx,yy if yy==y else yy-30,2,32,c,.78,140)
def shade(a,b,first,last,op,c='081A28',hi=False,fadeval=0):
    size=5
    for y in range(first,last,size):
        d=(y+.5*size-first)/(last-first)
        if hi:d=1-d
        p=min(1.,d*1.14)
        p=p*p*(3.-2.*p)*op
        if p>.003:block(a,b,0,y,1920,size,c,p,fadeval,0)
def wipe(a,b,left,right,top=0,h=1080):
    block(a,b,left-2,top,4,h,'FFD79F',.97,0,3,to=(right-2,top))
    for i in range(9):
        if top==180:
            y=top-5*i-5
            block(a,b,left-2,y,4,5,'FFD79F',.9-.1*i,0,3,to=(right-2,y))
        if (top+h) in (560,890):
            y=top+h+5*i
            block(a,b,left-2,y,4,5,'FFD79F',.9-.1*i,0,3,to=(right-2,y))
def section(a,b,num,label,small='',light=False,x=86,y=85,fad=180):
    pri=ink if light else cream
    sub=slate if light else silver
    block(a,b,x,y-18,6,37,ochre if light else warm,1,fad,5)
    word(a,b,x+24,y+1,'%02d'%num,38,pri,mono,700,4,0,fad)
    word(a,b,x+86,y,label,42,pri,sans,700,4,1.25,fad)
    if small:
        xx=x+86+len(label)*38+26
        block(a,b,xx,y-14,2,29,sub,.8,fad,5)
        word(a,b,xx+21,y+1,small,34,sub,sans,400,4,1,fad)
def tag(a,b,s,x=1832,y=86,light=False):
    word(a,b,x,y,s,36,cream if not light else ink,sans,500,6,1.4,140,shadow=1 if not light else 0)
def cap(a,b,s,light=False,y=982,size=52,fad=126):
    word(a,b,960,y,s,size,ink if light else cream,sans,500,5,1.9,fad=fad,shadow=0 if light else 1.15)
    subtitles.append((a,b,s))
def label(a,b,x,y,s):
    word(a,b,x,y,s,34,silver,sans,500,5,1,fad=160)
def textfilm():
    # Camera 28 — hold steady on the title while the pencil drawing gives way to the full render.
    shade(0,6,425,1080,.8)
    wipe(1.5,4,1920,0,0,560)
    block(.24,5.88,126,636,75,6,warm,1,(250,250),7,rise(460))
    word(.29,5.88,224,636,'BLENDER   +   PYTHON',36,warm,latin,600,4,4, (410,264),slide=14,shadow=1)
    word(.47,5.9,110,763,'秋在一中',176,cream,serif,900,4,9,(470,266),slide=26,shadow=2.1)
    word(.84,5.9,125,904,'山东省平度第一中学   ·   三维建模手记',50,cream,sans,500,4,3,(400,280),slide=16,shadow=1.45)
    # At equal scale, the 150 m ruler measures 236 px on the two downsampled plates.
    section(6.03,14.96,1,'定比例',x=88,y=76)
    label(6.18,14.95,524,79,'卫星底图')
    label(6.58,10.55,1396,79,'Blender  线框俯视')
    label(10.72,14.95,1396,79,'Blender  正射渲染')
    frame(6.08,14.93,157,133,734,790);frame(6.65,14.93,1029,133,734,790)
    wipe(10.5,12.75,1036,1756,140,776)
    for x,y in ((253,418),(1125,418)):
        block(6.95,10.45,x-18,y-60,272,84,ink,.81,180)
        block(7,10.4,x,y,236,3,warm,1,155,5,rise(550))
        for i,p in enumerate((0,79,157,236)):
            h=18 if i in (0,3) else 11
            block(7+.16*i,10.4,x+p,y-h//2,3,h,warm,1.,150,5)
        word(7.3,10.4,x+118,y-30,'150 m',35,cream,mono,700,5,1,160)
    for x in (164,1036):
        y=140+round(1035*776/1282)
        xx=x+round(610*720/1188)
        target(10.42,14.91,xx,y,25)
        block(10.59,14.9,xx-2,246,4,y-246-34,warm,.82,220,4)
        block(10.65,14.9,xx-2,y+34,4,910-y-34,warm,.82,220,4)
        block(10.75,14.9,xx+36,y-23,162,46,ink,.92,180,4)
        word(10.76,14.9,xx+117,y,'(0, 0)',34,cream,mono,600,5,1,190)
    cap(6.26,10.34,'按 150 米比例尺换算，原图上每米约合 2.6 个像素',y=997)
    cap(10.44,14.92,'以广场水池为原点，沿南北方向画出校园中轴',y=997)
    # Three original animated reconstructions made from the actual Blender scene.
    shade(15,48,827,1082,.92,'F6F2EA')
    shade(15,48,0,187,.66,'F6F2EA',True)
    section(15.05,26.92,2,'校园布局','分层重演',True)
    cap(15.11,18.57,'从南门往里，先摆好五星花坛和椭圆水池',True)
    cap(18.65,22.0,'西侧铺开跑道和球场，东侧留出湖岸',True)
    cap(22.14,26.9,'按屋顶轮廓定位楼群，再对照航拍估算高度',True)
    section(27.05,38.91,3,'教学楼','分层重演',True)
    cap(27.06,29.52,'按 U 形平面，搭出四层白模',True)
    cap(29.62,32.84,'南立面每层六个开间，每间排三扇窗',True)
    cap(32.95,35.92,'三栋楼依次错开，用连廊接起来',True)
    cap(36.03,38.94,'分别设置砖墙、瓦顶和玻璃的材质',True)
    section(39.05,47.94,4,'校名石','分层重演',True)
    cap(39.07,41.61,'从照片中提取校名的笔画轮廓',True)
    cap(41.7,44.81,'填上朱红，再把曲线挤出厚度',True)
    cap(44.91,47.96,'让题字贴合花岗岩表面',True)
    # The following are actual archived lighting passes, not time-lapsed modelling.
    shade(48,66,768,1083,.79)
    shade(48,66,0,242,.77,hi=True)
    section(48.04,56.93,5,'光与树影','试渲记录')
    tag(48.04,49.47,'01   /   楼群');tag(49.5,50.98,'02   /   中轴广场')
    tag(51.01,52.48,'03   /   植被与街区')
    cap(48.15,52.39,'三张早期试渲，记录了楼群、广场和树林的变化')
    tag(52.54,54.0,'水杉路   /   早期布光')
    tag(54.04,56.94,'水杉路   /   太阳高度角  53°')
    cap(52.56,56.93,'树荫太暗，调高太阳角度，让光落到路面上')
    section(57.05,65.92,6,'东湖倒影','试渲记录')
    tag(57.1,59.48,'早期   /   粗糙度  0.157')
    tag(62.44,65.88,'定稿   /   粗糙度  0.073')
    wipe(59.5,62.5,0,1920,180,710)
    cap(57.13,60.39,'原先的湖水偏蓝，岸边的树影也糊成一片')
    cap(60.5,63.15,'降低水面粗糙度，减弱波纹起伏')
    cap(63.24,65.95,'水杉和桥洞的倒影就清楚了')
    # Projection test — points on the supplied image stay in place while the solved camera changes.
    section(66.05,74.93,7,'机位校准',x=88,y=70)
    frame(66.02,74.95,233,125,1454,824)
    label(66.08,68.71,960,72,'南门航拍参考')
    label(68.82,71.19,960,72,'相机调整重演')
    label(71.32,74.96,960,72,'同机位渲染')
    word(66.13,68.79,1830,72,'参考画幅   1206 × 679 px',34,silver,sans,400,6,1)
    word(68.8,70.56,1830,72,'调整前中位数   23.7 px',34,warm,sans,500,6,1)
    word(70.8,74.93,1830,72,'调整后中位数   4.1 px',34,warm,sans,500,6,1)
    for j,(x,y) in enumerate(((594,555),(455,545),(733,540),(591,478),(585,365),(480,95),(1014,167))):
        target(66.37+j*.26,73.97,240+x*1440/1206,132+(y-1)*810/678,22)
    wipe(71,73,1680,240,132,810)
    cap(66.13,69.10,'从南门到塔尖，在航拍画面上选取七个对位点',y=1003)
    cap(69.20,71.6,'微调相机的位置、朝向和焦距',y=1003)
    cap(71.72,74.96,'画面偏差的中位数从 23.7 像素降到 4.1 像素',y=1003,size=50)
    section(75.02,77.94,8,'镜头编排',x=88,y=88)
    word(75.17,77.94,1832,89,'384 FRAMES    /    24 FPS',35,silver,mono,500,6,1)
    for k,(name,num) in enumerate(zip(('越过南门','掠过水池','贴近湖面','飞越红瓦','回望全校'),('01','02','03','04','05'))):
        xx=88+k*352
        word(75.04+.085*k,77.94,xx+6,877,num,36,warm,mono,600,4,0,188,slide=8)
        word(75.06+.085*k,77.94,xx+74,877,name,37,cream,sans,500,4,1,188,slide=8)
    cap(75.16,77.94,'用五个镜头，带你飞过秋天的校园',y=989,size=47)
    # Let the campus speak in the clean final 16 s. Music decays on a quiet closing card.
    block(94.03,95.95,900,558,120,4,warm,.97,(175,315),4)
    word(94.05,95.95,960,454,'秋在一中',102,cream,serif,900,5,10,(189,336),slide=9)
    word(94.13,95.94,960,633,'山东省平度第一中学    /    BLENDER  ·  CYCLES',38,silver,sans,500,5,3,(210,328))
def write():
    textfilm()
    (here/'graphics.ass').write_text(header+'\n'.join(events)+'\n',encoding='utf-8-sig')
    def sm(t):
        t=round(t*1000);h,t=divmod(t,3600000);m,t=divmod(t,60000);s,t=divmod(t,1000);return f'{h:02d}:{m:02d}:{s:02d},{t:03d}'
    (here/'Pingdu_MakingOf.zh.srt').write_text(''.join(f'{i}\n{sm(a)} --> {sm(b)}\n{s}\n\n' for i,(a,b,s) in enumerate(subtitles,1)),encoding='utf-8-sig')
if __name__=='__main__':write()
