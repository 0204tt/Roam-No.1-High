"""Cool daylight exterior: deeper fired clay. Keep original high frequency bump and UV mapping."""
import bpy
from core import col
for k,surface,pair in [
 ('brick','#a4493b',('#7e332f','#983e32','#ac8772')),
 ('tile','#c74f40',('#9f362d','#c04b3b','#873024')),
 ('tileDark','#973a30',('#8e2e25','#ae4033','#79241a'))]:
    m=bpy.data.materials[k];m.diffuse_color=col(surface)
    for n in m.node_tree.nodes:
        if n.type=='TEX_BRICK':
            for i,v in zip(('Color1','Color2','Mortar'),pair):n.inputs[i].default_value=col(v)
        if k=='brick' and n.type=='BSDF_PRINCIPLED':
            n.inputs['Roughness'].default_value=.834
