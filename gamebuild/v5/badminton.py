import sports
zone('体育场 · 篮排与羽球')
group('羽毛球场 · 北场边网与南场双门')
# 接已有排球网片，不沿斜边切过底线。在两条过道留门。
for p in ([(470,1257),(440,1305)],[(436,1311),(418,1334),(405,1334),(405,1332)],
          [(405,1334),(398,1334),(398,1361),(368,1406),(365,1406),(365,1386)],
          [(365,1378),(365,1343)],[(365,1336),(365,1332)]):
    sports._fence(p,3.18)
flush()

# Give the diagonal opening a clear path through the planting strip too.
import bmesh
from landmarks import line
ob=bpy.data.objects['操场外缘绿带']; M=ob.matrix_world
bm=bmesh.new(); bm.from_mesh(ob.data); rm=set()
for f in bm.faces:
    c=M@f.calc_center_median()
    if ob.data.materials[f.material_index].name=='hedge' and abs(c.x-X(413))<.03 and abs(c.y-Y(1355.5))<.03:rm.update(f.verts)
assert len(rm)==8, len(rm)
bmesh.ops.delete(bm,geom=list(rm),context='VERTS');bm.to_mesh(ob.data);bm.free();ob.data.update()
group('羽毛球场 · 东门绿篱开口')
def along(v):return P(465-(v-1275)*104/161,v)
for a,b in ((1275,1303),(1313,1436)):line(along(a),along(b),.91,.106,.558,'hedge')
flush()
group('羽毛球场 · 两组入口铺地')
box(X(440.8),Y(1308),.102,5.74,2.08,.068,'pavers')
flush()['nav']='steps'
