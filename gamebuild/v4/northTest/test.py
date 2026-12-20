import sys,bpy
from pathlib import Path
wd=Path(__file__).resolve().parent
root=wd.parents[2]
sys.path.insert(0,str(root/'Blender'/'src'))
import core
core.cache.update({m.name:m for m in bpy.data.materials})
file=wd.parent/'north.py'
env={**vars(core),'__file__':str(file),'__name__':'__main__','home':root,'bpy':bpy}
exec(compile(file.read_text(encoding='utf-8-sig'),str(file),'exec'),env)
core.flush();core.bake_labels();bpy.context.view_layer.update()
