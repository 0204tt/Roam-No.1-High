"""Measured adjustments to the two memorials and the west sports grounds."""
import bpy,bmesh,math
from mathutils import Matrix,Vector
from core import *
import sports
def turn(pt,angle,items):
    # Preserve the signed directions of the lettering and move every fixed accessory
    # about one common centre, rather than rotating the torso about its own origin.
    pivot=Vector((*pt,0))
    tr=Matrix.Translation(pivot)@Matrix.Rotation(angle,4,'Z')@Matrix.Translation(-pivot)
    for key in items:
        item=bpy.data.objects[key]
        item.matrix_world=tr@item.matrix_world
    return tr
luo=turn((47.45,211.08),-pi/2,['东园 · 罗竹风像与春华秋实影壁','纪念园 · 书卷与座椅造像','纪念园 · 石质衣襟','罗竹风',*'春华秋实'])
liu=turn((136.4,187.8),pi/2,['东园 · 刘谦初纪念广场','纪念园 · 长衫立像','纪念园 · 石质衣襟.002','刘谦初纪念广场'])
# The initial five linked cuboids are the apron and long edge beds. The 19 boxwood
# crowns are a separate row inside the same merged mesh. Leave the paths in world space.
ob=bpy.data.objects['东园 · 林间石径与两座纪念广场']
bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
M=ob.matrix_world;im=M.inverted()
for vert in list(bm.verts)[:8]:vert.co=im@luo@M@vert.co
assert all(abs((M@v.co).x-47.45)>7.1 for v in list(bm.verts)[8:40])
bmesh.ops.delete(bm,geom=list(bm.verts)[8:40],context='VERTS')
high=[v for v in bm.verts if (M@v.co).z>1.51 and (M@v.co).x<60]
shrubs=set(high)
for _ in range(2):shrubs|={e.other_vert(v) for v in list(shrubs) for e in v.link_edges}
print('Memorial hedge vertices',len(shrubs))
assert len(shrubs)==19*8
for v in shrubs:v.co=im@luo@M@v.co
bm.to_mesh(ob.data);bm.free();ob.data.update()
zone('12 · 绿地与小径');group('东园 · 罗竹风像南北绿篱和入口')
for k in (-1,1):
    for i in (-1,1):
        m=47.45+4.395*i;y=211.08+k*7.765
        block(m,y,.215,5.55,.47,.096,'stone')
        block(m,y,.31,5.5,.406,.452,'hedge')
        for j in range(8):sphere(m-2.42+.69*j,y,.715,.373,.224,.125+.033*sin(j*6.8),'privet',9)
flush()
def sitecam(n,p,target,f):
    ob=bpy.data.objects.get(n)
    if ob is None:
        ob=bpy.data.objects.new(n,bpy.data.cameras.new(n))
        bpy.data.objects['26 东园 · 罗竹风像'].users_collection[0].objects.link(ob)
    ob.location=p;ob.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    ob.data.lens=f;ob.data.shift_y=0
sitecam('26 东园 · 罗竹风像',(38.9,212.9,1.31),(47.45,211.08,1.79),32)
sitecam('29 东园 · 刘谦初纪念广场',(150.79,187.34,1.52),(136.4,186.5,1.72),32)
# Rebuild only the two combined fence batches. Keep the floodlights, backboards,
# volleyball nets, basketball hoops and the goals intact.
for n in ('田径场 · 边网与灯塔','球场 · 墨绿围网'):
    bpy.data.objects.remove(bpy.data.objects[n],do_unlink=True)
zone('体育场 · 田径与足球')
group('田径场 · 五组照明灯塔')
for u,v,az in ((159,683,-.62),(161,1105,.67),(461,684,-2.45),(461,1110,2.45),(461,885,pi)):
    sports._flood(X(u),Y(v),az,19.6)
group('田径场 · 白色矮墙与分段压顶')
def lowwall(points):
    for q,r in zip(points,points[1:]):
        x,y=P(*q);a,b=P(*r);size=hypot(a-x,b-y);t=atan2(b-y,a-x)
        # Track elevation 0.126 m, reveal 0.35 m. Light plinth, lime-painted
        # wall and a flush cap with fine expansion joints.
        block((x+a)/2,(y+b)/2,.074,size-.008,.265,.103,'#d4d1c7',t)
        block((x+a)/2,(y+b)/2,.174,size,.235,.259,'white',t)
        n=max(1,round(size/1.86))
        for i in range(n):
            k=(i+.5)/n
            block(x+(a-x)*k,y+(b-y)*k,.43,size/n-.008,.28,.046,'#f1eee7',t)
        for u,v in [(x,y),(a,b)]:block(u,v,.107,.283,.276,.372,'white',t)
# Keep gaps from the north bleachers, the west grandstand, basketball and canteen approaches.
for pts in [[(174,667),(174,650),(206,650)],[(220,650),(296,650)],[(334,650),(423,650)],[(435,650),(465,650),(465,766)],[(465,784),(465,916)],[(465,951),(465,1074)],[(465,1098),(465,1125),(456,1135),(325,1135)],[(290,1135),(164,1135),(164,1106)],[(164,684),(164,668)]]:
    lowwall(pts)
flush()
zone('体育场 · 篮排与羽球')
group('排球场 · 独立墨绿围网与三处入口')
# Three adjacent courts and the fourth south-west court, no enclosing mesh
# around the basketball/individual badminton courts.
for pts in ([(365,1194),(365,1250)],[(365,1258),(365,1326)],[(365,1191),(410,1191)],[(420,1191),(470,1191),(470,1257),(412,1257)],[(405,1257),(405,1332),(365,1332)],[(365,1257),(390,1257)],[(397,1257),(405,1257)]):
    sports._fence(pts,3.18)
flush()
print('SPORT: white wall elevation 0.476; basketball perimeter clear; volleyball enclosure only.')


# Carry both new pedestrian openings all the way across the adjacent planting strip.
ob=bpy.data.objects['操场外缘绿带']
bm=bmesh.new();bm.from_mesh(ob.data)
M=ob.matrix_world
rm=set()
for f in bm.faces:
    if ob.data.materials[f.material_index].name!='hedge':continue
    c=M@f.calc_center_median()
    if (abs(c.x-X(469))<.03 and abs(c.y-Y(791))<.03) or (abs(c.x-X(297.5))<.03 and abs(c.y-Y(1186))<.03):
        rm.update(f.verts)
assert len(rm)==16, ('hedge cut count',len(rm))
bmesh.ops.delete(bm,geom=list(rm),context='VERTS');bm.to_mesh(ob.data);bm.free();ob.data.update()
group('运动区 · 入口两侧修剪绿篱与人行道')
from landmarks import line
for a,b in [(666,767),(783,916)]:line(P(469,a),P(469,b),1.10,.106,.584,'hedge')
for a,b in [(146,410),(420,449)]:line(P(a,1186),P(b,1186),.91,.106,.558,'hedge')
for ob in layer('林木 · 秋色').all_objects:
    x,y,z=ob.location
    if abs(y-Y(775))<3.12 and X(464)<x<X(475):
        ob.location.y=Y(775)+(3.79 if y>Y(775) else -3.79)
    if abs(x-X(415))<2.18 and Y(1193)<y<Y(1179):
        ob.location.x=X(415)+(2.71 if x>X(415) else -2.71)
block(*P(469,775),.111,2.88,5.88,.042,'pave')
block(*P(415,1187.4),.092,3.69,2.56,.037,'pave')
flush()
