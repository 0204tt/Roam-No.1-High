"""Clear the planted mesh itself, so rendered and walkable paths match.
Run on the unmodified v5 source with combine.py; all coordinates in metres."""
import ast, bmesh
from landmarks import line
roads=[]; walks=[]; crossings=[]
def corridor(lst,a,b,width,extra=0):
    x,y=a;dx=b[0]-x;dy=b[1]-y;L=hypot(dx,dy)
    if L>.001:lst.append(((x+b[0])/2,(y+b[1])/2,dx/L,dy/L,L/2+extra,width*.5))
tree=ast.parse((home/'Blender'/'src/campus.py').read_text(encoding='utf-8-sig'))
for n in ast.walk(tree):
    if isinstance(n,ast.Call) and isinstance(n.func,ast.Name):
        if n.func.id=='road':
            a,b,w=map(ast.literal_eval,n.args[:3])
            corridor(roads,P(*a),P(*b),w,.2)
        if n.func.id=='walk' and isinstance(n.args[0],ast.List):
            pts,w=map(ast.literal_eval,n.args[:2])
            for a,b in zip(pts,pts[1:]):corridor(walks,P(*a),P(*b),w,.28)
    if isinstance(n,ast.For) and any(isinstance(q,ast.Call) and getattr(q.func,'id','')=='zebra' for q in ast.walk(n)):
        for t in n.iter.elts:
            u,v=map(ast.literal_eval,t.elts[:2]);x,y=P(u,v)
            i,j=(0,1) if isinstance(t.elts[2],ast.BinOp) else (1,0)
            crossings.append((x,y,i,j,10 if i else 9,2.24))
assert len(crossings)==18 and len(roads)>=17
# Approach paths to the phones, turn-ins to the halls and the court walk.
for u,v,u1,v1,w in [(790,964,833,964,3.8),(790,797,830,797,3.8),(790,1085,833,1085,3.6),
                    (791,1219.65,757,1219.65,3.25),(616,1085,616,1110,3.25),(300,1120,300,1210,4.45),
                    (641,953,602,953,3.2),(681,921,681,942,3.45),
                    (950,964,959,964,2.7),(944,797,997,797,3.2),(958,898,966,898,3.2)]:
    corridor(walks,P(u,v),P(u1,v1),w,.03)
def trim(cx,cy,ux,uy,L,w):
    keep=[(-L*.5,L*.5)]
    for lst in (roads,crossings,walks):
        for x,y,ax,ay,a,b in lst:
            if abs(x-cx)>a+b+L/2+2 or abs(y-cy)>a+b+L/2+2:continue
            dot=ax*ux+ay*uy;cross=ax*uy-ay*ux
            # Preserve parallel avenue borders on the curb; cut transverse hedges back to the footway.
            margin=(.61 if abs(cross)>.45 else -.07) if lst is roads else .12
            a+=w*.5*abs(cross);b+=w*.5*abs(dot)+margin
            l,r=-L*.5,L*.5
            for q,k,s in (((cx-x)*ax+(cy-y)*ay,dot,a),((cy-y)*ax-(cx-x)*ay,cross,b)):
                if abs(k)<1.e-5:
                    if abs(q)>s:l=r
                else:
                    p=-q/k;half=s/abs(k)
                    l=max(l,p-half);r=min(r,p+half)
            if l>=r:continue
            keep=[(s,e) for u,v in keep for s,e in [(u,min(l,v)),(max(r,u),v)] if e-s>.53]
    return keep
chunks=[];count=0
for ob in list(scene.objects):
    if ob.type!='MESH' or not any(m and m.name in ('hedge','privet','russet') for m in ob.data.materials):continue
    if ob.data.name.startswith('Plant.'):continue
    bm=bmesh.new();bm.from_mesh(ob.data);M=ob.matrix_world;rm=set()
    for f in bm.faces:
        if len(f.verts)!=4 or f.verts[0] in rm:continue
        mat=ob.data.materials[f.material_index].name
        if mat not in ('hedge','privet','russet'):continue
        q=[M@v.co for v in f.verts]
        if max(v.z for v in q)-min(v.z for v in q)>.002:continue
        vs=set(f.verts)|{e.other_vert(v) for v in f.verts for e in v.link_edges}
        if len(vs)!=8 or any(e.other_vert(v) not in vs for v in vs for e in v.link_edges):continue
        z=min((M@v.co).z for v in vs);h=q[0].z-z
        if not .22<h<2:continue
        a,b=sorted((q[1]-q[0],q[2]-q[1]),key=lambda v:v.length,reverse=True)
        L=a.length;w=b.length;cx,cy,_=M@f.calc_center_median();ux,uy,_=a.normalized()
        keep=trim(cx,cy,ux,uy,L,w)
        if keep==[(-L*.5,L*.5)]:continue
        rm.update(vs);count+=1
        for l,r in keep:
            # No tiny disconnected hedge islands between a dorm approach and a crossing.
            if abs(cx-X(811))<.5 and L>30 and 220<cy<335 and r-l<3.1:continue
            chunks.append(((cx+l*ux,cy+l*uy),(cx+r*ux,cy+r*uy),w,z,h,mat))
    if rm:
        print('Cut hedge',ob.name,len(rm)//8)
        bmesh.ops.delete(bm,geom=list(rm),context='VERTS');bm.to_mesh(ob.data);ob.data.update()
    bm.free()
assert count>0
zone('12 · 绿地与小径');group('路口 · 人行道两侧退让绿篱')
for args in chunks:line(*args)
flush()
removed=0
for ob in list(layer('林木 · 秋色').all_objects):
    if ob.type!='MESH' or not ob.data.name.startswith('Plant.'):continue
    cx,cy,_=ob.location
    bush='黄杨' in ob.name or ob.scale.z<2.65
    radius=min(1.1,.46*ob.scale.z+.19) if bush else .37
    def inPath(lst,pad):
        return any(abs((cx-x)*i+(cy-y)*j)<a+pad and abs((cy-y)*i-(cx-x)*j)<b+pad for x,y,i,j,a,b in lst)
    if inPath(crossings,radius+.23) or inPath(walks,radius) or inPath(roads,radius-.28):
        bpy.data.objects.remove(ob,do_unlink=True);removed+=1
print('V6 clear',len(roads),'roads',len(crossings),'crossings',len(walks),'path spans',count,'old',len(chunks),'new hedges',removed,'plants')
