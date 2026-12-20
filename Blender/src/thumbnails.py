"""Generate small, byte-efficient gallery previews from the matching Blender output."""
import sys,bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
theatre=root/'preview';theatre.mkdir(exist_ok=True)
s=bpy.context.scene
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91
s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='Standard'
s.view_settings.look='None';s.view_settings.exposure=0
s.render.dither_intensity=0
for path in sorted((root/'renders').glob('Final_??.png')):
    i=path.stem[-2:]
    img=bpy.data.images.load(str(path))
    x,y=img.size[:]
    for name,w in [('large',1584),('small',528)]:
        img.scale(w,round(w*y/x))
        s.render.image_settings.quality=94 if name=='large' else 88
        img.save_render(str(theatre/(name+'_'+i+'.jpg')),scene=s)
    bpy.data.images.remove(img)
    print(path.name,x,y,flush=True)
