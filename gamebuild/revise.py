"""Version 2 — the eight annotated images: changes are applied to a new copy only."""
import bpy,sys,bmesh,random
from pathlib import Path
home=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(home/'Blender'/'src'))
from core import *
cache.update({m.name:m for m in bpy.data.materials})
def get(s):return bpy.data.objects[s]
def shift(key,src,dst):
    o=get(key);o.location.x+=dst[0]-src[0];o.location.y+=dst[1]-src[1]
def remove(key):bpy.data.objects.remove(get(key),do_unlink=True)
def path(a,b,width,z=.207,m='pave'):
    x,y=a;u,v=b;d=hypot(u-x,v-y)
    box((x+u)/2,(y+v)/2,z-.034,d+.07,width,.068,m,atan2(v-y,u-x))
def segment(points,width=.95):
    for i in range(len(points)-1):
        path(points[i],points[i+1],width+.21,.204,'sill')
        path(points[i],points[i+1],width,.211,'pavers')
    for x,y in points[1:-1]:cyl(x,y,.186,width*.51,.052,'pavers',28)
# registered on 1584 x 1710 screenshot: origin at the fountain, pixel span 1710 = 580 m
luo=(47.45,211.08);liu=(136.4,187.8)
a=P(1010,1154);b=P(279,1654)
def clearRing():
    obj=get('东园 · 纪念景观')
    bm=bmesh.new();bm.from_mesh(obj.data)
    selected=[]
    for v in bm.verts:
        x,y,z=obj.matrix_world@v.co
        if abs(hypot((x-a[0])/13,(y-a[1])/14.4)-1)<.009 or (abs(hypot((x-a[0])/12,(y-a[1])/13.45)-1)<.006) or (abs(hypot((x-a[0])/11.74,(y-a[1])/13.13)-1)<.006):selected.append(v)
    bmesh.ops.delete(bm,geom=selected,context='VERTS');bm.to_mesh(obj.data);bm.free();obj.data.update()
clearRing()
for n in ['东园 · 春华座像广场','纪念园 · 书卷与座椅造像','纪念园 · 石质衣襟',*'春华秋实']:
    shift(n,a,luo)
get('东园 · 春华座像广场').name='东园 · 罗竹风像与春华秋实影壁'
for n in ['西园 · 刘谦初纪念广场','纪念园 · 长衫立像','纪念园 · 石质衣襟.002','刘谦初纪念广场']:
    shift(n,b,liu)
get('西园 · 刘谦初纪念广场').name='东园 · 刘谦初纪念广场'
# Remove crown/trunk clashes; move specimen trees into the gap left at the old monument.
rng=random.Random(184)
freed=0
for o in layer('林木 · 秋色').all_objects:
    x,y,h=o.location
    if (abs(x-luo[0])<8.35 and 200.1<y<218.35) or hypot(x-liu[0],y-liu[1])<10.74 or (127<x<141 and 151<y<182) or (-53<x<19 and 155<y<180.7) or (-71<x<-29 and 232<y<315):
        if freed%3:ox,oy=rng.uniform(98,123),rng.uniform(168,202)
        else:ox,oy=rng.uniform(-169,-156),rng.uniform(-13,-1)
        o.location.x=ox;o.location.y=oy;freed+=1
zone('12 · 绿地与小径')
group('东园 · 林间石径与两座纪念广场')
x,y=luo
box(x,y-.32,.168,16.1,15.56,.126,'pave')
for side in (-1,1):
    block(x+side*7.86,y,.218,.42,13.95,.47,'hedge')
    block(x+side*7.86,y,.218,.52,13.98,.077,'stone')
path((34,211),(41,211),4.03,.218)
segment([(48,203.5),(48,191),(55,176),(60,162),(67,150)],2.7)
segment([(55,211),(68,212),(91,201)],2.68)
for i in range(19):
    box(x-7.6+i*.85,y+6.66,.89,.86,.92,1.3,'privet')
label('罗竹风',x,y-1.67,.61,.257,'brass',extrude=.012)
x,y=liu
cyl(x,y,.159,9.40,.078,'pave',84)
segment([(136.4,180),(135.75,174),(133,165),(132.5,156),(136,147)],2.17)
segment([(128,187),(118,186),(105,187),(94,191)],2.25)
segment([(146,188),(152,187),(156,180)],2.)
# Yellow-circle southern greenery edge: path, curb, clipped hedge and carved stone.
group('东园 · 永進無止景石与绿带步道')
x,y=127.6,153.25
for yy in (149.7,150.13):box(107,yy,.187,44,.24,.104,'sill')
block(107,150.85,.158,45.1,1.01,.598,'hedge')
block(141.35,151.05,.16,13.2,1.09,.59,'hedge')
for k in range(6):
    xx=x-3.91+k*.93
    sphere(xx,y+.57,.546,.608,.61,.579,'privet',10)
shape=[(-.54,-.58),(.42,-.58),(.76,-.31),(.59,.88),(.04,1.02),(-.695,.65),(-.72,-.38)]
rows=[[(x+i*s+dx,y+j*s-.58*(1-s),z+o) for (i,j),o in zip(shape,off)] for z,s,dx,off in [
(.162,1.19,.0,[0]*7),(2.68,.89,-.025,[.1,.21,.12,.47,.46,.07,-.14]),(2.997,.59,.02,[.13,.205,.25,.41,.41,.11,-.12])]]
for p,q in zip(rows,rows[1:]):tube(p,q,'granite')
for k,ch in enumerate('永進無止'):label(ch,x-.012,y-.62,2.548-k*.53,.49,'inscription',extrude=.018)
for i in range(6):
    box(108+i*6.6,144,.172,3.0,.15,.024,'amber')
for k in range(10):
    box(144.5+k*.94,144,.183,.49,5.27,.023,'mark')
# One continuous L wing instead of two detached ancillary rooms.
zone('30 · 高塔与北区')
group('餐厅 · 西侧南北翼与横楼直角接合')
block(-49.7,274.82,.086,25.29,24.32,6.52,'brick')
block(-50.21,275.8,6.58,26.1,26.4,.34,'sill')
block(-52.46,296.1,6.28,32.2,36.2,.52,'brick')
box(-51.57,289.17,7.44,29.66,11.06,1.12,'brick')
hip(-52,273.55,8.07,29.8,79.96,3.85,'tile',0)
box(-51.98,273.55,7.965,29.77,80.06,.34,'sill')
block(-51.86,273.55,5.77,29.04,79.36,2.04,'brick')
for s in (-1,1):
    for j in range(9):
        y=265.95+2.166*j;xx=-49.7+s*12.71
        box(xx,y,3.15,.19,1.88,3.88,'glass1')
        for dy in [-.93,0,.93]:box(xx+.11*s,y+dy,3.19,.087,.07,3.96,'frame')
        for z in [1.21,4.,5.09]:box(xx+.11*s,y,z,.08,1.94,.086,'white')
for k in range(3):
    box(-36.72,280+k*.785,7.88,16.3,1,.34,'tile')
# North and south Deyuan. Retain built facades; replace the old infill by the auditorium and east arcade.
remove('北区 04  ·  内院连屋')
get('北区 01  ·  八层高楼').name='德源楼 · 北楼'
get('北区 03  ·  公寓前翼').name='德源楼 · 南楼'
group('德源楼 · 内院铺装及灌木')
box(-12.86,167.24,.117,66.53,26.83,.133,'pave')
for yy in (159.38,178.53):
    for xx in (-18,-8.4,3.5):
        box(xx,yy,.268,8.23,1.72,.19,'sill')
        block(xx,yy,.34,7.98,1.54,.636,'hedge')
        for dx in (-3.15,1.94,3.04):sphere(xx+dx,yy,1.093,.776,.73,.749,'privet',12)
group('竹风报告厅 · 红砖西厅与金字墙')
edge=-24.32;yc=165.41
block(edge-12.7,yc,.09,25.4,17.64,9.67,'brick')
block(edge-12.68,yc,.06,25.56,17.77,.44,'stone')
block(edge-12.78,yc,9.758,25.1,17.25,.114,'roof')
for j in range(41):cyl(edge-.31,yc-8.66+j*.432,9.996,.024,.55,'steel',6)
beam((edge-.31,yc-8.66,10.24),(edge-.31,yc+8.66,10.24),.04,'steel')
for row,s in enumerate(('明礼仪知廉耻','负责任守纪律')):
    for i,ch in enumerate(s):
        label(ch,edge+.046,yc+(i-2.5)*1.826+(-.33 if i<=2 else .33),7.17-row*2.13,1.137,'gold',pi/2,extrude=.05)
for j in range(9):
    xx=edge-2.87-j*2.44
    box(xx,174.26,4.141,2.262,.16,4.94,'glass1')
    for dx in (-1.109,0,1.109):box(xx+dx,174.38,4.165,.083,.122,5.05,'frame')
    for zz in (1.672,4.75,6.546):box(xx,174.45,zz,2.292,.142,.085,'frame')
label('竹风报告厅',-37,174.66,8.12,.955,'gold',pi,extrude=.032)
# Elevated walkway at the NE corner of the auditorium. Human-scale, walkable gap below.
group('竹风报告厅 · 北接平台与护栏')
for j in range(19):
    yy=174.23+j*.357;z=4.78+min(max(0,j-5),6)*.085
    box(-26.52,yy,z,3.29,.359,.39,'concrete')
    for xx in (-28.084,-24.95):
        cyl(xx,yy,z+.687,.025,1.04,'steel',8)
        box(xx,yy,z+1.193,.057,.388,.075,'steel')
group('德源楼 · 东侧一层连廊')
for x in (11.2,16.48):
    for y in (156.14,159.14,162.18):
        block(x,y,.115,.48,.48,3.85,'brick')
        block(x,y,.13,.59,.61,.36,'sill')
        block(x,y,3.56,.679,.69,.38,'cream')
    block(x,159.15,3.685,.41,9.23,.283,'brick')
block(13.82,159.1,3.914,6.5,9.32,.288,'cream')
block(13.82,159.1,4.20,6.3,9.23,.083,'roof')
block(13.82,159.1,.123,6.48,9.64,.09,'stone')
for yy in [156,159,162]:cyl(13.8,yy,3.902,.246,.068,'lamp',18)
flush();bake_labels()
for name in ('25 ','26 '):
    for cam in scene.objects:
        if cam.type=='CAMERA' and cam.name.startswith(name):
            print(cam.name,tuple(cam.location))
            if '春华' in cam.name:shift(cam.name,a,luo);cam.name='26 东园 · 罗竹风像'
bpy.context.view_layer.update()
print('UPDATED',freed,flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(home/'Blender'/'Pingdu_Walk.blend'),compress=True)
