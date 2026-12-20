"""Carved stone silhouettes from IMG_5447 & the film at 01:20–01:23.
The sites are approximated. These are scenery carvings, not portraits."""
from core import *
from landmarks import oval,annulus,rock
import flora
from random import Random
R=Random(5447)
def sculpt(cx,cy,seated):
    group('纪念园 · 书卷与座椅造像' if seated else '纪念园 · 长衫立像')
    def p(x,y,z):return (cx+x,cy+y,z)
    def stone(x,y,z,a,b,c):sphere(*p(x,y,z),a,b,c,'marble',20)
    def run(seq,n=16):
        rings=[[(x+cx+a*u,y+cy+b*v,z) for u,v in circ(n,pi/n)] for x,y,z,a,b in seq]
        face(rings[0][::-1],'marble')
        for q,r in zip(rings,rings[1:]):
            for i in range(n):face([q[i-1],q[i],r[i],r[i-1]],'marble')
        face(rings[-1],'marble')
    def limb(a,b,r,n=12):
        beam(p(*a),p(*b),r,'marble',n)
        stone(*a,r,r,r)
        stone(*b,r*.94,r*.97,r*.98)
    def head(z):
        stone(0,0,z-.31,.171,.174,.283)
        run([(0,-.052,z-.275,.093,.139),(0,-.005,z-.202,.196,.218),
            (0,0,z-.05,.235,.226),(0,.002,z+.139,.226,.218),
            (0,.012,z+.206,.191,.198),(0,0,z+.266,.134,.126),(0,0,z+.287,.042,.06)])
        stone(.0,-.161,z-.177,.12,.084,.075)
        stone(0,-.217,z-.026,.042,.043,.066)
        stone(0,-.25,z-.057,.046,.036,.026)
        for k in [-1,1]:
            stone(.227*k,.005,z-.033,.035,.044,.063)
            limb((.025*k,-.212,z+.039),(.134*k,-.175,z+.044),.019)
            stone(.085*k,-.207,z+.005,.048,.013,.016)
        stone(0,-.227,z-.128,.078,.021,.017)
        stone(0,-.226,z-.163,.066,.02,.012)
    if seated:
        head(3.24)
        run([(0,.037,1.826,.48,.361),(0,.015,2.25,.516,.341),(0,.015,2.73,.567,.339),
            (0,.028,2.878,.475,.316),(0,.025,2.98,.241,.236)])
        for k in (-1,1):
            limb((.47*k,.028,2.724),(.634*k,-.06,2.21),.168)
            limb((.646*k,-.04,2.19),(.543*k,-.594,2.24),.145)
            stone(.534*k,-.646,2.248,.136,.124,.104)
            limb((.25*k,-.081,1.872),(.183*k,-.749,1.865 if k>0 else 2.114),.222)
        run([(.383,-1.0,.96,.195,.182),(.345,-.963,1.385,.194,.185),(.194,-.754,1.882,.223,.205)],10)
        run([(-.305,-1.229,1.29,.177,.163),(-.27,-1.17,1.537,.189,.158),(-.141,-.772,2.146,.221,.19)],10)
        stone(-.306,-1.34,1.192,.184,.304,.14);stone(.408,-1.129,.898,.186,.331,.16)
    else:
        head(3.492)
        run([(0,0,.967,.529,.364),(0,.027,1.76,.454,.314),(0,.04,2.44,.398,.298)])
        run([(0,0,2.178,.464,.373),(0,0,2.623,.438,.318),(0,.021,3.045,.426,.276),
            (0,.019,3.204,.201,.211)])
        for k in (-1,1):
            limb((.381*k,.044,2.94),(.418*k,.147,2.578),.124)
            limb((.418*k,.147,2.578),(.21*k,.31,2.353),.122)
            stone(.216*k,-.12,.913,.173,.291,.115)
    ob=flush()
    mod=ob.modifiers.new('白石一体雕刻','REMESH')
    mod.mode='VOXEL';mod.voxel_size=.016
    sm=ob.modifiers.new('打磨','SMOOTH');sm.factor=.58;sm.iterations=3
    group('纪念园 · 石质衣襟')
    if seated:
        for k in (-1,1):
            box(*p(.261*k,-.304,2.603),.183,.029,.131,'marble')
            box(*p(.261*k,-.328,2.671),.21,.037,.026,'marble')
            for f in range(4):sphere(*p(k*(.488+f*.035),-.733,2.252-f*.013),.026,.044,.051,'marble',10)
        for j in range(4):sphere(*p(0,-.328,2.776-j*.128),.022,.023,.022,'marble',10)
    else:
        beam(p(-.044,-.221,3.137),p(-.264,-.264,2.375),.017,'marble')
    z=3.24 if seated else 3.492
    for s in (-1,1):
        sphere(*p(s*.086,-.217,z+.002),.046,.013,.012,'sill',10)
        beam(p(s*.047,-.228,z+.055),p(s*.147,-.18,z+.06),.013,'sill')
        sphere(*p(s*.023,-.281,z-.063),.013,.01,.008,'stone',10)
    beam(p(-.062,-.242,z-.142),p(.062,-.242,z-.142),.006,'sill',6)
    for k in (-1,1):
        z=2.952 if seated else 3.163
        face([p(0,-.229,z-.047),p(.132*k,-.331,z-.217),p(.327*k,-.192,z-.062),p(.136*k,-.162,z+.048)],'marble')
    flush()
def east(x,y):
    group('东园 · 春华座像广场')
    for i in range(2):
        block(x,y-.299,.229+i*.255,3.77-.909*i,3.22-.507*i,.262,'stone' if i==0 else 'granite')
    block(x,y-.11,.739,1.731,1.533,1.04,'granite')
    block(x,y+.485,1.73,1.705,.412,1.047,'granite')
    for i in [-1,1]:
        block(x+i*.793,y-.11,.739,.253,1.59,1.413,'granite')
        block(x+i*.793,y-.185,2.151,.348,1.868,.138,'granite')
        for j in range(3):
            block(x+i*.809,y-.911,1.24+.205*j,.18,.039,.16,'stone')
    block(x,y+5.446,.228,8.45,.876,.314,'stone')
    block(x,y+5.446,.542,8.16,.653,1.666,'granite')
    for z in (.652,2.114):block(x,y+5.112,z,8.07,.053,.09,'stone')
    for i in range(66):
        for z in (.653,2.114):block(x-3.939+.121*i,y+5.079,z,.043,.027,.067,'granite')
    for i,ch in enumerate('春华秋实'):
        label(ch,x-2.625+i*1.75,y+5.058,1.373,1.01,'stone',extrude=.038)
    for s in (-1,1):
        for o in range(3):
            a,b=x+s*6.7,y-4.+3.9*o
            block(a,b,.61,.623,2.33,.14,'granite')
            for k in (-1,1):block(a,b+.984*k,.217,.622,.155,.4,'granite')
        for i in range(9):
            flora.tree(x+s*(7.65+.24*sin(i)),y-6.15+i*1.68,1.37,'bush')
            if i%2==0:flora.tree(x+s*11.2,y-6.+i*2.1,R.uniform(6.3,11.2),'gold')
    for i in range(13):
        flora.tree(x-8.5+i*1.37,y+6.315,1.832,'bush')
        if i%3==0:flora.tree(x-8.+i*1.37,y+7.421,R.uniform(7.,13.),'pine')
    sculpt(x,y,True)
def west():
    # Stand beside the pine grove and leave the red pavilion visible through the trees.
    zone('12 · 绿地与小径')
    group('西园 · 刘谦初纪念广场')
    x,y=P(279,1654)
    for o in list(layer('林木 · 秋色').all_objects):
        dx=o.location.x-x;dy=o.location.y-y
        if hypot(dx,dy)<8.97 or (-17<dy<-1 and abs(dx)<3.1):
            o.location.x=x+(1 if dx>0 else -1)*(9.26+abs(dx)*.31)
    oval(x,y,9.24,9.24,.123,.079,'pavers')
    for r,m in [(8.43,'stone'),(7.24,'concrete'),(3.65,'sill')]:
        annulus(x,y,r,r,.189,.189,.21,.037,m,n=108)
    for i in range(3):block(x,y,.199+i*.214,3.64-i*.794,3.47-i*.783,.22,'granite')
    for k in range(8):
        annulus(x,y,6.7,6.7,2.741,2.741,.179,.311,'hedge' if k%2 else 'russet',k*pi/4+.112,(k+1)*pi/4-.112,20)
    for i in range(11):
        t=pi*i/10+.314
        flora.tree(x+9.225*cos(t),y+9.225*sin(t),R.uniform(6.1,10.),'pine')
    xx,yy=x-2.76,y-8.954
    block(xx,yy,.145,3.8,1.58,.43,'hedge')
    block(xx,yy,.414,2.71,.799,1.18,'marble')
    for k in range(17):rock(xx-1.18+k*.146,yy,1.545,.201,.337,.143,'marble',8)
    label('刘谦初纪念广场',xx,yy-.409,.96,.381,'inscription',extrude=.006)
    for j in range(19):
        flora.tree(xx-1.9+j*.209,yy-.882,.497+R.uniform(.031,.239),'bush')
    sculpt(x,y,False)
    flush()
