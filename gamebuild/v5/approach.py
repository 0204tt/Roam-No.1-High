"""Open sightline and east pedestrian entrance without touching the court borders."""
from core import *
import bmesh
o=bpy.data.objects['北区 · 林带、边庭与交通岛']
bm=bmesh.new();bm.from_mesh(o.data)
m=o.matrix_world;rm=set()
x=X(771);y=Y((1211+1228.3)/2)
for f in bm.faces:
    if o.data.materials[f.material_index].name!='hedge':continue
    q=m@f.calc_center_median()
    if abs(q.x-x)<.02 and abs(q.y-Y(1186))<.025:rm.update(f.verts)
assert len(rm)==8,('Deyuan hedge',len(rm))
bmesh.ops.delete(bm,geom=list(rm),context='VERTS')
bm.to_mesh(o.data);bm.free();o.data.update()
zone('32 · 首层连廊与教室门')
group('德源楼东门 · 步道与分段种植带')
for l,r in ((Y(1266),y-2.205),(y+2.205,Y(1106))):
    block(x,(l+r)/2,.106,.93,r-l,.614,'hedge')
for side in (-1,1):
    box(26.163,y+side*2.158,.191,4.465,.128,.125,'stone')
flush()
group('德源楼东门 · 无障碍铺地')
block(26.076,y,.11,4.58,4.211,.108,'pave')
flush()['nav']='steps'
for t in bpy.context.scene.objects:
    if t.type!='MESH' or not t.data.name.startswith('Plant.'):continue
    a,b,h=t.location
    if abs(a-27.863)<.04 and abs(b-158.371)<.04:t.location.y-=1.916
    elif abs(a-28.846)<.04 and abs(b-159.201)<.04:
        t.location.x=x;t.location.y=y-2.995
    elif abs(a+30.076)<.04 and abs(b-204.692)<.04:
        t.location.x=-27.99;t.location.y=205.31
    elif abs(a+29.121)<.04 and abs(b-204.716)<.04:
        t.location.x=-28.809;t.location.y=205.092
