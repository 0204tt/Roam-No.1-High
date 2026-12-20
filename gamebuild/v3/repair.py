"""Remove coincident ground at the SE end of the row of three school blocks."""
import bpy,bmesh
from core import *
o=bpy.data.objects['广场与道路底板']
bm=bmesh.new();bm.from_mesh(o.data)
M=o.matrix_world;inv=M.inverted();top=[];moved=0
for f in bm.faces:
    if o.data.materials[f.material_index].name!='pave' or len(f.verts)!=4:continue
    a=[M@v.co for v in f.verts]
    if not(abs(max(p.x for p in a)-X(871))<.01 and abs(min(p.x for p in a)-X(800))<.01 and abs(max(p.y for p in a)-Y(1360))<.01):continue
    if min(p.z for p in a)>.063:top.extend(f.verts)
assert len(top)==4,('Pavement',len(top))
# The former north 34 metres sat exactly at road height, z=0.065.
# Make an actual material boundary, not a depth offset on the GPU.
sheet=set(top)
for v in top:sheet.update(e.other_vert(v) for e in v.link_edges)
assert len(sheet)==8
for v in sheet:
    p=M@v.co
    if p.y>Y(1449):p.y=Y(1449)-.015
    if p.z>.063:p.z=.076
    v.co=inv@p
bm.to_mesh(o.data);bm.free();o.data.update()
zone('11 · 铺地与道路');group('东教学楼 · 临路人行铺装收边')
# Retain the east planting strip's footpath and a defined apron to the road.
poly([P(857.13,1360),P(871,1360),P(871,1449),P(857.13,1449)],.022,.054,'pave')
flush()
# Avoid coplanar curtain/glazing at distance. Only recess the glass backings;
# preserve the exterior trim and the already carved-through entrances.
for obj in bpy.context.scene.objects:
    if not obj.name.startswith('南区 · 0') or '广场教学楼' not in obj.name: continue
    bm=bmesh.new();bm.from_mesh(obj.data)
    todo={}
    for f in bm.faces:
        if obj.data.materials[f.material_index].name!='curtain':continue
        c=f.calc_center_median()+obj.location
        if c.z<.78 or abs(f.normal.z)>.06 or f.calc_area()<.2:continue
        # Move the two sides together only if this is a partial curtain insert.
        for v in f.verts:
            if v in todo:continue
            q=next((e.other_vert(v) for e in v.link_edges if .010<e.calc_length()<.017),None)
            if q is None:continue
            step=(c-obj.location).copy()
            if abs(f.normal.x)>.95:
                dx=c.x-obj.location.x
                if abs(dx)<23:continue
                todo[v]=Vector((.008 if dx>0 else -.008,0,0))
            elif abs(f.normal.y)>.95:
                dy=c.y-obj.location.y
                if dy>0.24 and dy<10:continue
                todo[v]=Vector((0,.008 if dy>=0 else -.008,0))
    for v,d in todo.items():v.co+=d
    moved+=len(todo);bm.to_mesh(obj.data);bm.free();obj.data.update()
print('East end ground repaired, curtain vertices backed off',moved)


# Free the centreline of the west door of the Deyuan ground-floor link.
# The old rectangular bed extended beyond the door centre. Shift the three
# planters south as one band while leaving the broad paving slab intact.
o=bpy.data.objects['德源楼 · 内院铺装及灌木']
m=o.matrix_world
n=0
for vert in o.data.vertices:
    p=m@vert.co
    if 158.2<p.y<160.54 and p.z>.21:
        vert.co.y-=1.43;n+=1
o.data.update()
print('Deyuan door apron cleared:',n)
