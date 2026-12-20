from pathlib import Path
import bpy
p=Path(__file__).resolve().parent
for k,n in [('grass','aerial_grass_rock'),('road','asphalt_02'),('concrete','concrete_floor_02')]:
 im=bpy.data.images.load(str(p.parent/'Blender'/'assets'/(n+'.jpg')))
 im.scale(1024,1024)
 im.filepath_raw=str(p/(k+'.jpg')); im.file_format='JPEG';im.save()
