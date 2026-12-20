"""Bake collision geometry from the Blender mesh at its actual world scale."""
import bpy,sys,numpy as np
from pathlib import Path
work=Path(__file__).resolve().parent
scene=bpy.context.scene
# Development-only preview: apply named v3 patches in memory to a v2 scene.
# Example: blender -b Pingdu_Walk.blend -P extract.py -- --preview gate
# Never write a blend file or change the normal, already-assembled v3 pipeline.
if '--preview' in sys.argv:
    sys.path.insert(0,str(work.parent.parent/'Blender'/'src'))
    import core
    core.cache.update({m.name:m for m in bpy.data.materials})
    for mod in sys.argv[sys.argv.index('--preview')+1:]:
        if not mod.isidentifier():
            raise ValueError(f'Invalid patch name: {mod}')
        f=work.parent/'v3'/f'{mod}.py'
        scope={k:getattr(core,k) for k in dir(core) if not k.startswith('_')}
        scope.update(__file__=str(f),__name__='__main__')
        exec(compile(f.read_text(encoding='utf-8-sig'),str(f),'exec'),scope)
        bpy.context.view_layer.update()
trees=[]
def classify(g,n,mat):
    # 0: normal object  1: bridge deck  2: elevated pier/steps  3: hedge  4: water  5: rail  6: ignore
    if mat in ('hedge','privet','russet'):return 3
    if mat in ('pool','water'):return 4
    if g=='50':
        if '石拱桥' in n:
            if mat=='pave':return 1
            if mat in ('拱桥 · 石灰岩','stone'):return 6
        if '亲水石阶' in n:return 2 if mat in ('sill','pave') else 6
        if '水岸栈道' in n:
            if mat in ('#33261e','#624333','#55372d','#5b4236','#70503a','#5a4231','stone'):return 2
            return 5
        if mat.startswith('湖石') or mat.startswith('#'):return 6
    if mat=='mesh':return 5
    if g=='10' and n.startswith(('如意云纹','校门 · 花岗石题字')) and mat=='grass':return 3
    return 0
with (work/'tr.bin').open('wb') as fp:
 for c in scene.collection.children:
    g=c.name[:2]
    if g in ('90','远景','60'):continue
    if g=='林木':
        for o in c.all_objects:
            h=o.scale.z
            r=min(.82,h*.36) if '黄杨' in o.name else max(.10,h*(.0115 if '水杉' in o.name else .016))
            trees.append((o.location.x,o.location.y,r))
        continue
    for o in c.all_objects:
        n=o.name
        tag=o.get('nav','')
        if g=='70' and not n.startswith('城市 · 02'):continue
        if o.type!='MESH' or tag=='ignore' or any(k in n for k in ('风落','花叶','嫩叶','草丛','落叶','漂叶','乌篷','系舟')):continue
        d=o.data;nt=len(d.loop_triangles)
        if not nt:continue
        xyz=np.empty(len(d.vertices)*3,np.float32)
        d.vertices.foreach_get('co',xyz);xyz.shape=(-1,3)
        m=np.array(o.matrix_world,dtype='f4');xyz=xyz@m[:3,:3].T + m[:3,3]
        idx=np.empty(nt*3,np.int32);d.loop_triangles.foreach_get('vertices',idx);idx.shape=(-1,3)
        mats=np.empty(nt,np.int32);d.loop_triangles.foreach_get('material_index',mats)
        classes=np.array([classify(g,n,m.name if m else '') for m in d.materials] or [0],np.float32)
        types=classes[mats]
        tri=xyz[idx]
        z=tri[:,:,2]
        if tag=='steps':
            # Dedicated walkable treads, raised gallery floors and thresholds.
            # Only horizontal faces contribute a floor, never the vertical riser.
            types.fill(7)
        elif tag=='solid':
            types.fill(5)
        elif g=='20' and n.startswith('南区 · 0'):
            # Existing stone landings near the new classroom passages. These
            # were modelled with four nested 134 mm slabs at 126 mm intervals.
            # Classify by slab heights, not by the final XYZ of any doorway.
            stone=[i for i,m in enumerate(d.materials) if m and m.name=='stone']
            t=(z-.212)/.126
            near=np.minimum(np.abs(t-t.round()),np.abs((t+.134/.126)-(t+.134/.126).round()))
            types[(z.min(axis=1)>.077)&(z.max(axis=1)<.591)&(near.max(axis=1)<.001)
                  &np.isin(mats,stone)]=7
        elif g=='30' and n.startswith('北区 06'):
            # Front steps of the dining hall: six 132 mm rises and six stone nosings.
            w=np.ptp(tri[:,:,0],axis=1)
            types[(tri[:,:,1].min(axis=1)>280.84)&(tri[:,:,1].max(axis=1)<285.02)&
                  (z.max(axis=1)<.90)&(w<=30.12)&(w>=30.08)]=7
        keep=(z.min(axis=1)<2.88)&(z.max(axis=1)>-2.25)&(types!=6)
        if g=='70':
            # Parked cars and stone bollards on the south forecourt.
            keep &= (tri[:,:,1].max(axis=1)>-124)&(tri[:,:,1].min(axis=1)<-92)
            keep &= (tri[:,:,0].max(axis=1)>-39)&(tri[:,:,0].min(axis=1)<39)
        np.column_stack((tri[keep].reshape(-1,9),types[keep])).astype('<f4').tofile(fp)
np.array(trees,dtype='<f4').tofile(work/'trees.bin')
print('Triangles', (work/'tr.bin').stat().st_size//40,'Trees',len(trees))
