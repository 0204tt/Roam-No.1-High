import bpy,sys,os
from pathlib import Path
wd=Path(__file__).resolve().parent
root=wd.parents[1]
sys.path.insert(0,str(root/'Blender'/'src'))
import core
core.cache.update({m.name:m for m in bpy.data.materials})
for fn in ('dorm_signs.py','dining_signs.py'):
    file=wd/fn
    if not file.exists():
        if os.environ.get('PRELIM')=='1':continue
        raise RuntimeError('Missing '+fn)
    env={**vars(core),'__file__':str(file),'__name__':'__main__','home':root,'bpy':bpy}
    print('V7 START',fn,flush=True)
    exec(compile(file.read_text(encoding='utf-8-sig'),str(file),'exec'),env)
    core.flush();core.bake_labels();bpy.context.view_layer.update()
    print('V7 FINISH',fn,flush=True)
if os.environ.get('PRELIM')!='1':
    bpy.context.scene['漫游一中更新']='七版 · 宿舍楼电话墙和两餐厅外立面去掉绿色牌匾'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'Blender'/'Pingdu_Walk_v7.blend'),compress=True)
