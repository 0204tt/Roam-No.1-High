"""Replace only the gatehouses of the v4 inscription mesh; preserve both lanes."""
import bmesh

def guardhouses():
    if bpy.data.objects.get('南门 · 西警卫室 · 弧面幕墙'):
        return
    source=bpy.data.objects['校门 · 花岗石题字']
    bm=bmesh.new()
    try:
        bm.from_mesh(source.data)
        # The folding gates have already moved to a different object in v3.
        # The plaque, garden and angled display boards are all inside |X| < 11.
        remove=[v for v in bm.verts if abs((source.matrix_world @ v.co).x)>24.1]
        if not remove or any(not (-100.1 < (source.matrix_world @ v.co).y < -91.8) for v in remove):
            raise ValueError('Unexpected v4 gatehouse footprint')
        bmesh.ops.delete(bm,geom=remove,context='VERTS')
        bm.to_mesh(source.data)
        source.data.update()
    finally:
        bm.free()

    # A separate material keeps the normal classroom windows neutral.
    palette['boothGlass']='#164737'
    glass=material('boothGlass')
    bs=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in [('Metallic',.34),('Roughness',.105),('Coat Weight',.32),('Coat Roughness',.095)]:
        bs.inputs[k].default_value=v
    zone('10 · 南门与中心广场')
    y=-95.95
    n=20
    da=tau/n
    radius=3.69
    chord=2*radius*sin(da/2)
    rr=radius*cos(da/2)
    bottom=.535
    pitch=.554
    top=bottom+6*pitch
    for s,side in [(-1,'西'),(1,'东')]:
        x=s*28.2
        title='南门 · '+side+'警卫室 · '
        group(title+'弧面幕墙')
        # The stone curb and slim metal roof cap keep the survey's original radii.
        for z,r,h,k in [(.046,3.839,.089,'stone'),(.135,3.78,.35,'granite'),
                        (.485,3.805,.04,'marble'),(.525,3.725,.016,'#40534a'),
                        (top,3.75,.042,'#384a40'),(top+.042,3.93,.076,'#c6b6a1'),
                        (top+.118,3.96,.034,'sill'),(top+.152,3.8,.025,'roof')]:
            cyl(x,y,z+h/2,r,h,k,80)
        # Flat glass lites, not a continuous glossy cone: adjacent panes pick
        # up slightly different reflected scenery. Aluminium joints sit proud.
        for j in range(-n//2,n//2):
            a=j*da
            ca,sa=cos(a),sin(a)
            def xyz(u,t,z):
                return x+u*ca+t*sa,y+u*sa-t*ca,z
            def part(u,t,z,w,d,h,k):
                box(*xyz(u,t,z),w,d,h,k,a)
            def pane(u,t,z,w,h,k):
                face([xyz(u+i*w/2,t,z+l*h/2) for i,l in [(-1,-1),(1,-1),(1,1),(-1,1)]],k)
            pane(0,rr,(top+bottom)/2,chord,top-bottom,'boothGlass')
            part(-chord/2,rr+.004,(top+bottom)/2,.026,.023,top-bottom,'#768f82')
            part(-chord/2+.014,rr+.004,(top+bottom)/2,.008,.013,top-bottom,'#263b32')
            # Vertical granite slab joints on the mirrored low sill.
            b=a-da/2
            box(x+3.781*sin(b),y-3.781*cos(b),.31,.008,.009,.343,'#867d75',b)
            for l in range(1,6):
                if j==s and l<4:continue
                part(0,rr+.004,bottom+l*pitch,chord-.015,.014,.017,'#84988d')
            if j!=s:continue
            # Silver entry door with a dark vision panel, kick plate, hinges
            # and a raised D pull. It occupies a full bay without protruding
            # into the passage used to enter campus.
            ht=pitch*4
            for u in (-1,1):
                part(u*(chord/2-.033),rr+.036,bottom+ht/2,.071,.085,ht,'frame')
            for h in (.038,ht-.038,1.027):
                part(0,rr+.041,bottom+h,chord-.12,.073,.076,'frame')
            part(0,rr+.027,bottom+.52,chord-.137,.042,.939,'#c1c6c2')
            part(0,rr+.052,bottom+.235,chord-.153,.014,.317,'steel')
            pane(0,rr+.036,bottom+1.6,chord-.13,1.106,'boothGlass')
            for z in (.786,1.576,2.506):
                cyl(*xyz(.529*s,rr+.078,z),.014,.095,'steel',8)
            for z in (1.35,1.77):
                part(-s*.395,rr+.12,z,.035,.104,.034,'steel')
            cyl(*xyz(-s*.395,rr+.17,1.56),.021,.464,'frame',10)

        # The low lateral wings had slate-blue exterior panels in v4.
        # Match the curved booth above the same pale granite course.
        cx=s*39.6
        block(cx,y+.36,.058,19.08,6.37,.445,'granite')
        block(cx,y+.36,.503,19.14,6.42,.035,'marble')
        block(cx,y+.36,.538,19.,6.30,3.283,'boothGlass')
        block(cx,y+.36,3.821,19.71,6.91,.106,'#b5a688')
        block(cx,y+.36,3.927,19.8,7.,.038,'sill')
        block(cx,y+.36,3.965,19.62,6.82,.032,'roof')
        for sign in (-1,1):
            yp=y+.36+3.157*sign
            for i in range(-7,9):
                box(cx+s*i*1.18,yp,2.175,.029,.023,3.283,'#788e85')
            for i in range(1,6):
                box(cx,yp,bottom+i*pitch,19,.022,.019,'#83978b')
        flush()

        # Walkable entry treads, not a solid wall in the collision bake.
        group(title+'石阶')
        a=s*da
        ca,sa=cos(a),sin(a)
        for i in range(4):
            depth=.925+i*.334
            h=.535-i*.118
            center=rr-.07+depth/2
            box(x+center*sa,y-center*ca,h-.061,1.76,depth,.122,'stone',a)
            edge=rr-.07+depth
            box(x+edge*sa,y-edge*ca,h-.017,1.77,.044,.032,'marble',a)
        flush()['nav']='steps'
    print('South gate: fitted two emerald guardhouses, radius',radius,flush=True)

guardhouses()
