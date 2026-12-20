import bpy,sys,json,numpy as np,gzip,base64,struct,io,time
from pathlib import Path
home=Path(__file__).resolve().parent
out=home.parent/'Walk'
fs=io.BytesIO()
s=bpy.context.scene
s.frame_set(1)
deps=bpy.context.evaluated_depsgraph_get()
def srgb(v):
    x=max(min(1,v),0)
    return round((1.055*x**(1/2.4)-.055)*255) if x>=.00313 else round(x*12.92*255)
def shade(m):
    n=m.name
    t=0
    if n=='brick':t=1
    if n in ('tile','tileDark'):t=2
    if n=='pave':t=3
    if n=='pavers':t=4
    if n in ('grass','dry','turf','turf2','hedge','privet','russet'):t=5
    if n in ('asphalt','road'):t=6
    if n in ('glass','glass1','glass2','cityW','teal','solar'):t=7
    if n in ('granite','concrete','stone','marble','sill'):t=8
    if n in ('pool','water'):t=9
    if n in ('flag','star'):t=10
    if n in ('gold','brass'):t=11
    if n in ('lamp',):t=12
    if n in ('steel','frame'):t=13
    if n=='boothGlass':t=14
    if n=='hallStone':t=16
    if n=='hallCeiling':t=17
    return [*(srgb(v) for v in m.diffuse_color[:3]),t]
meta=[]
for group in s.collection.children:
    g=group.name[:2]
    if g in ('90','林木','远景'):continue
    for o in group.objects:
        if o.type not in ('MESH','CURVE'):continue
        ob=o.evaluated_get(deps)
        m=ob.to_mesh()
        p=np.empty((len(m.vertices),3),'f4');m.vertices.foreach_get('co',p.ravel())
        q=np.array(ob.matrix_world,'f4');p=(p@q[:3,:3].T+q[:3,3])[:,[0,2,1]];p[:,2]*=-1.
        size=len(m.loop_triangles)
        if not size:ob.to_mesh_clear();continue
        indices=np.empty((size,3),'i4')
        m.loop_triangles.foreach_get('vertices',indices.ravel())
        ids=np.empty((size,1),'i4');m.loop_triangles.foreach_get('material_index',ids.ravel())
        pal=np.array([shade(u) for u in m.materials],np.uint8)
        keys,inv=np.unique(indices*512+ids,return_inverse=True)
        pts=p[keys//512]
        t=pal[keys%512]
        # half-millimeter detail for the carving, 0.25 mm on all surfaces; delta coding
        coords=np.rint(pts*4000).astype('i4')
        coords[1:]=np.diff(coords,axis=0)
        # sort faces by area so tiny details can be skipped at a distance.
        iv=inv.reshape(-1,3).astype('i4')
        tri=pts[iv];aa=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
        order=np.argsort(-aa,kind='stable')
        packed=iv[order].ravel().copy()
        packed[1:]=np.diff(packed)
        meta.append([o.name,g,len(keys),len(packed),*(int(np.sum(aa>f))*3 for f in (.008,.055,.35))])
        fs.write(coords.T.copy().tobytes());fs.write(t.tobytes());fs.write(packed.tobytes())
        ob.to_mesh_clear()
print(len(meta),len(fs.getvalue()),'bytes, individual meshes',flush=True)
with (out/'campus.js').open('w',encoding='utf-8') as f:
    f.write('window.SITE_META='+json.dumps(meta,ensure_ascii=False)+';\nwindow.SITE_PACK="')
    f.write(base64.b64encode(gzip.compress(fs.getvalue(),4)).decode()+'";\n')
print('compressed',(out/'campus.js').stat().st_size)
# Save a display-referred copy of the original sky environment for real time sampling.
s.view_settings.exposure=0.66;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
for im in bpy.data.images:
    if im.name.endswith('.hdr'):
        print(im.name,im.size[:])
        im.scale(3072,1536)
        im.save_render(str(home/'sky.jpg'),scene=s)
