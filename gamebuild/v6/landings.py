"""Clear small obstructions at crossings, following greening.py in combine.py."""
import ast
import bmesh

# Local objects are batches; move only complete fixtures. Fail rather than
# accidentally stretching a neighbouring face if the base model changes.
def move_fixture(name,u,v,dest,west,east,reach,expected):
    ob=bpy.data.objects[name]
    me=ob.data
    M=ob.matrix_world
    selected=set()
    for vert in me.vertices:
        p=M@vert.co
        if -west < p.x-X(u) < east and abs(p.y-Y(v)) < reach:
            selected.add(vert.index)
    assert len(selected)==expected,(name,len(selected))
    for e in me.edges:
        assert (e.vertices[0] in selected)==(e.vertices[1] in selected),name
    offset=M.to_3x3().inverted()@Vector((X(dest[0])-X(u),Y(dest[1])-Y(v),0))
    for index in selected:
        me.vertices[index].co+=offset
    me.update()
    print('Relocated',name,len(selected),'vertices',dest)

# The nine parked cycles stay together on the unobstructed strip below the
# window bays of the low north building, between the door and the east corner.
move_fixture('门外石墩 · 校内自行车',757,718,(730,722),.68,6.38,1.22,9*332)
move_fixture('北区 · 林带、边庭与交通岛',806,717,(808,706),2.95,.32,.48,200)
move_fixture('操场外缘绿带',501,1263,(502,1255),2.95,.32,.48,200)

# greening.py cut two rectangular planter hedges at x=44.615. Their small
# individual leaf clumps and stone strips are separate from the hedge mesh.
ob=bpy.data.objects['东园 · 罗竹风像南北绿篱和入口']
M=ob.matrix_world
inv=M.inverted()
bm=bmesh.new()
bm.from_mesh(ob.data)
removed=set()
for f in bm.faces:
    mat=ob.data.materials[f.material_index].name
    center=M@f.calc_center_median()
    if abs(abs(center.y-211.08)-7.765)>.25 or center.x>46:continue
    if mat=='stone':
        for vert in f.verts:
            p=M@vert.co
            if p.x<41:
                p.x=44.59
                vert.co=inv@p
    elif mat=='privet' and center.x<44.43:
        removed.update(f.verts)
# Include the rest of each cut leaf clump, never only half a sphere.
todo=list(removed)
while todo:
    point=todo.pop()
    for edge in point.link_edges:
        neighbour=edge.other_vert(point)
        if neighbour not in removed:
            removed.add(neighbour)
            todo.append(neighbour)
assert len(removed)==12*29,len(removed)
bmesh.ops.delete(bm,geom=list(removed),context='VERTS')
bm.to_mesh(ob.data)
bm.free()
ob.data.update()

# Trim a curb only where it crosses ANOTHER road rectangle. Only curb
# blocks (1.512 x .202 x .155) in the roads mesh are eligible; leave every
# parallel kerb, pavement slab, drain and zebra marking untouched.
roads=[]
for call in ast.walk(ast.parse((home/'Blender'/'src/campus.py').read_text(encoding='utf-8-sig'))):
    if not isinstance(call,ast.Call) or getattr(call.func,'id','')!='road':continue
    a,b,width=map(ast.literal_eval,call.args[:3])
    start=Vector(P(*a));run=Vector(P(*b))-start
    axis=run.normalized()
    roads.append((start,axis,Vector((-axis.y,axis.x)),run.length,width*.5))
ob=bpy.data.objects['广场与道路底板']
M=ob.matrix_world
inv=M.inverted()
bm=bmesh.new()
bm.from_mesh(ob.data)
remove=set()
trimmed=0
for f in bm.faces:
    if len(f.verts)!=4 or f.normal.z<.999 or ob.data.materials[f.material_index].name!='stone':continue
    pts=[M@p.co for p in f.verts]
    short,long=sorted([pts[1]-pts[0],pts[2]-pts[1]],key=lambda x:x.length)
    if abs(short.length-.202)>.001 or abs(long.length-1.512)>.001:continue
    vertices=set(f.verts)|{e.other_vert(v) for v in f.verts for e in v.link_edges}
    if len(vertices)!=8:continue
    height=pts[0].z-min((M@p.co).z for p in vertices)
    if abs(height-.155)>.001:continue
    c=(M@f.calc_center_median()).xy
    along=long.xy.normalized()
    half=long.length*.5
    low,high=-half,half
    for start,axis,normal,length,radius in roads:
        if abs(along.dot(normal))<.8:continue
        a=(c-start).dot(axis)
        if a<-.03 or a>length+.03:continue
        dist=(c-start).dot(normal)
        k=along.dot(normal)
        gap=radius+.12
        left,right=sorted(((-gap-dist)/k,(gap-dist)/k))
        if left>=high or right<=low:continue
        if left<=low:
            low=right
        else:
            high=left
    if high-low<.13:
        remove.update(vertices)
    elif low>-half or high<half:
        trimmed+=1
        for p in vertices:
            pt=M@p.co
            t=(pt.xy-c).dot(along)
            pt.xy=pt.xy+along*((low if t<0 else high)-t)
            p.co=inv@pt
print('Clipped junction curbs',len(remove)//8,'removed,',trimmed,'shortened')
bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
bm.to_mesh(ob.data)
bm.free()
ob.data.update()
