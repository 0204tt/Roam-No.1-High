"""Single shared flag surface, left-hand selvedge secured to the halyard.
Same UV grid for Blender shape keys and WebGL deformation."""
import math, numpy as np
from core import *
old=bpy.data.objects['升旗台 · 旗面']
coll=old.users_collection[0]
bpy.data.objects.remove(old,do_unlink=True)
N,M=64,36
y=-47.45
def pt(u,v,t):
    a=2*pi*(1.23*u-.115*v)-t
    return (.087+u*(2.93+.024*sin(a)), y+u*(.285+.24*sin(a)+.053*sin(2*a+.27)),19.59-2*v+u*(-.144+.076*sin(a-.38)))
uv=[(i/N,j/M) for j in range(M+1) for i in range(N+1)]
mesh=bpy.data.meshes.new('五星红旗 · 3×2')
mesh.from_pydata([pt(u,v,0) for u,v in uv],[],[(k,k+N+1,k+N+2,k+1) for j in range(M) for i in range(N) for k in [j*(N+1)+i]])
tex=mesh.uv_layers.new(name='旗面')
for loop in mesh.loops:
    u,v=uv[loop.vertex_index];tex.data[loop.index].uv=(u,1-v)
for p in mesh.polygons:p.use_smooth=True
mat=bpy.data.materials.new('国旗 · 五星织纹')
mat.diffuse_color=col('#e32520');mat.use_nodes=True
nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.77
bs.inputs['Sheen Weight'].default_value=.14
im=bpy.data.images.new('国旗印花',1536,1024,alpha=False)
gy,gx=np.mgrid[0:1024,0:1536].astype('f4')
gx=(gx+.5)/51.2;gy=20-(gy+.5)/51.2
buf=np.empty((1024,1536,4),'f4');buf[:]=[.903,.087,.092,1]
for cx,cy,r in ((5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)):
    theta=-pi/2 if r==3 else math.atan2(5-cy,5-cx)
    a=(np.arctan2(gy-cy,gx-cx)-theta+pi/5)%(2*pi/5)-pi/5
    mask=np.hypot(gx-cx,gy-cy)*np.cos(2*pi/5-np.abs(a))<r*cos(2*pi/5)
    buf[mask]=[1,.887,.062,1]
buf[(gx<.135)]=[.97,.939,.857,1]
im.pixels.foreach_set(buf.ravel());im.update();im.pack()
texnode=nt.nodes.new('ShaderNodeTexImage');texnode.image=im;texnode.location=(-420,280)
nt.links.new(texnode.outputs[0],bs.inputs[0])
mesh.materials.append(mat);mesh.update()
ob=bpy.data.objects.new('升旗台 · 旗面',mesh);coll.objects.link(ob)
ob.shape_key_add(name='基准')
for i in range(1,16):
    key=ob.shape_key_add(name='风相 %02d'%i)
    for v,(u,w) in zip(key.data,uv):v.co=pt(u,w,2*pi*i/16)
    for j in sorted({0,i-1,i,i+1,16}):
        key.value=float(i==j);key.keyframe_insert(data_path='value',frame=1+4*j)
for f in mesh.shape_keys.animation_data.action.fcurves:
    for p in f.keyframe_points:p.interpolation='LINEAR'
    f.modifiers.new('CYCLES')
zone(coll.name)
group('升旗台 · 旗扣')
for z in (17.59,19.59):
    beam((.044,y,z),(.117,y,z),.021,'steel',10)
    cyl(.087,y,z,.026,.071,'steel',10)
flush()
bpy.context.scene.frame_set(1)
