"""Fit the same south-gate lattice in its retracted, walk-through position.
Run after loading core and priming core.cache. No .blend file is saved here.
"""
import bpy, bmesh

def open_south_gate():
    if bpy.data.objects.get('南门 · 收拢的伸缩门'):
        return
    obj=bpy.data.objects['校门 · 花岗石题字']
    y=-95.95
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    try:
        # Stone, display boards, gatehouses and the closed lattice share one
        # mesh. Select only complete lattice primitives, in world coordinates.
        inside=set()
        for v in bm.verts:
            px,py,pz=obj.matrix_world @ v.co
            if 7.43<abs(px)<24.72 and abs(py-y)<.13 and .03<pz<1.71:
                inside.add(v)
        take=[v for v in inside if v.link_faces and all(
            obj.data.materials[f.material_index].name in {'black','dark'}
            and all(k in inside for k in f.verts) for f in v.link_faces)]
        # 112 bays (2 diagonal bars, 1 upright, 1 conical cap), 56 wheels,
        # and four horizontal rails. Fail fast instead of touching a gatehouse.
        if len(take)!=112*(3*16+7)+56*26+4*8:
            raise ValueError(f'Unexpected south gate layout: {len(take)} lattice vertices')
        bmesh.ops.delete(bm,geom=take,context='VERTS')
        bm.to_mesh(obj.data)
        obj.data.update()
    finally:
        bm.free()
    zone('10 · 南门与中心广场')
    group('南门 · 收拢的伸缩门')
    for s in (-1,1):
        # Same 56 bays. Folding pitch is 81 mm rather than 302 mm; wheel
        # diameters, vertical posts and the slim head unit retain their scale.
        lead=19.89
        for j in range(56):
            x=s*(lead+j*.081)
            box(x,y,.894,.046,.091,1.49,'dark')
            cyl(x,y,1.644,.033,.082,'black',8)
            for side in (-1,1):
                v=y+side*.069
                beam((x-.041,v,.25),(x+.041,v,1.452),.014,'steel',6)
                beam((x+.041,v+side*.028,.25),(x-.041,v+side*.028,1.452),.014,'dark',6)
            if not j%2:
                beam((x,y-.114,.132),(x,y+.114,.132),.075,'black',10)
        for z in (.302,1.407):
            box(s*22.159,y,z,4.63,.206,.037,'dark')
        x=s*(lead-.21)
        box(x,y,.93,.372,.512,1.543,'steel')
        box(x,y,1.692,.398,.542,.079,'dark')
        for side in (-1,1):
            box(x,y+side*.259,1.043,.294,.012,.918,'black')
            box(x,y+side*.259,.403,.298,.014,.064,'red')
            for z in (.763,1.106,1.411):
                box(x,y+side*.269,z,.202,.011,.023,'steel')
            beam((x+s*.1*side,y-.191,.15),(x+s*.1*side,y+.191,.15),.091,'black',12)
        # Flush rolling tracks stay in the road; they do not block either lane.
        for v in (y-.088,y+.088):
            box(s*15.94,v,.063,16.50,.037,.012,'steel')
    print(f'South gate: replaced {len(take)} lattice vertices. Both lanes open.',flush=True)

open_south_gate()
flush();bake_labels()
