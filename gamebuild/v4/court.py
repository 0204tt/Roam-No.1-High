"""Open the full north edge of the basketball area to the E/W road."""
import bpy,bmesh
from core import *
from landmarks import line
ob=bpy.data.objects['运动区 · 入口两侧修剪绿篱与人行道']
M=ob.matrix_world;bm=bmesh.new();bm.from_mesh(ob.data)
# Replace the long hedge with a shorter stretch alongside volleyball only.
rm=set()
for f in bm.faces:
    c=M@f.calc_center_median()
    if ob.data.materials[f.material_index].name=='hedge' and abs(c.x-X(278))<.05 and abs(c.y-Y(1186))<.05:
        rm.update(f.verts)
assert len(rm)==8, len(rm)
bmesh.ops.delete(bm,geom=list(rm),context='VERTS')
bm.to_mesh(ob.data);bm.free();ob.data.update()
zone('体育场 · 篮排与羽球')
group('篮球场 · 开放式北侧步道')
line(P(366,1186),P(410,1186),.91,.106,.558,'hedge')
# Road surface .092 / existing rounded curb .226 / rubber court .131.
# A flush continuous sidewalk with narrow dark expansion strips.
a,b=X(139),X(364.9);c,d=Y(1191.96),Y(1180.04)
block((a+b)/2,(c+d)/2,.065,b-a,d-c,.075,'pave')
for i in range(1,12):
    x=a+(b-a)*i/12
    block(x,(c+d)/2,.14,.019,d-c,.003,'concrete')
# Lower raised curb along south edge; leave unrelated streets undisturbed.
for mesh in bpy.context.scene.objects:
    if not mesh.name.startswith('广场与道路底板'):continue
    M=mesh.matrix_world;inv=M.inverted()
    for v in mesh.data.vertices:
        p=M@v.co
        if a-.85<p.x<b+.85 and abs(p.y-(Y(1172)-3.025))<.139 and .22<p.z<.23:
            p.z=.128;v.co=inv@p
    mesh.data.update()
# Retain shade but make the principal opening and each court centre directly accessible.
trees=sorted([o for o in layer('林木 · 秋色').all_objects if a-.01<o.location.x<b and abs(o.location.y-Y(1186))<.66],key=lambda o:o.location.x)
anchors=[143,157,182,193,219,231,249,267,277,289,320,328,348,358]
print('North walk trees',len(trees))
for i,o in enumerate(trees):
    j=round(i*(len(anchors)-1)/max(1,len(trees)-1))
    u=anchors[j] if i<len(anchors) else 385+10*(i-len(anchors))
    o.location.x=X(u);o.location.y=Y(1185.3)
    x,y=o.location.xy
    # Slim square flush frames over slotted grates. No continuous curb.
    box(x,y,.144,1.41,1.41,.006,'dark')
    for k in [-1,1]:
        box(x+k*.714,y,.149,.076,1.51,.018,'sill')
        box(x,y+k*.714,.149,1.37,.076,.018,'sill')
    for j in range(-8,9):
        for k in [-1,1]:
            t=.372 if abs(j)<4 else .66
            box(x+j*.078,y+k*(.66-t/2),.148,.043,t,.006,'steel')
# Repeated pale paving joints on the road side; clear visual continuation of main south gate
for j in range(8):
    x=X(307.5)+(j-3.5)*.722
    block(x,Y(1172),.093,.394,5.25,.003,'mark')
flush()
