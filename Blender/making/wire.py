"""Blueprint pass, direct from school mesh triangles. Leaves native files alone."""
from pathlib import Path
import sys, bpy
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'src'))
from director import *
configure()
full=sys.argv[-1]=='film'
c=scene.cycles;r=scene.render
r.resolution_percentage=100;r.use_persistent_data=True;r.use_compositing=False
r.filter_size=1.3
c.max_bounces=0;c.samples=12 if full else 5
c.use_denoising=False;c.use_adaptive_sampling=False
scene.use_nodes=False;scene.view_settings.look='None';scene.view_settings.view_transform='Standard';scene.view_settings.exposure=0
scene.world=bpy.data.worlds.new('墨蓝纸');scene.world.use_nodes=True
next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=col('#122535')
def ink(prefix,base,highlight,fac,lit):
    m=bpy.data.materials.new('DXF_'+prefix);m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    geo=node(nt,'ShaderNodeNewGeometry')
    dire=node(nt,'ShaderNodeVectorMath',operation='DOT_PRODUCT')
    nt.links.new(geo.outputs['Normal'],dire.inputs[0]);dire.inputs[1].default_value=(-.43,-.46,.88)
    t=mathnode(nt,'MULTIPLY_ADD',dire.outputs['Value'],.46,0,0)
    t.node.inputs[2].default_value=.49
    under=mix(nt,t,base,lit,0,0,mode='MIX')
    wire=node(nt,'ShaderNodeWireframe',use_pixel_size=True);wire.inputs['Size'].default_value=.89 if full else .48
    edge=mathnode(nt,'MULTIPLY',wire.outputs['Fac'],fac,0,0)
    rgb=mix(nt,edge,under,highlight,0,0,mode='MIX')
    emit=node(nt,'ShaderNodeEmission');nt.links.new(rgb,emit.inputs[0])
    nt.links.new(emit.outputs[0],node(nt,'ShaderNodeOutputMaterial').inputs[0])
    return m
body=ink('廊','#162333','#c6eaf0',.46,'#375671')
roof=ink('陶','#713629','#ffc582',.94,'#b25e3d')
terrain=ink('草','#122130','#92b5c2',.053,'#1c3646')
street=ink('街','#1a2e3e','#c3d5e0',.065,'#385565')
window=ink('窗','#101d2b','#9cc7cd',.123,'#142333')
water=ink('湖','#154d53','#92ece0',.95,'#2a7984')
sign=ink('题字','#fa8753','#ffbb65',.55,'#ffee98')
for layer_ in scene.collection.children:
    g=layer_.name[:2]
    if g in ('林木','远景','70','60'):
        layer_.hide_render=True;continue
    if g=='90':continue
    for i,o in enumerate(layer_.objects):
        if (g=='10' and i>7) or '落叶' in o.name or '漂叶' in o.name:
            o.hide_render=True;continue
        if not hasattr(o.data,'materials'):continue
        for j,m in enumerate(o.data.materials):
            if not m or m.name.startswith('DXF_'):continue
            n=m.name
            shade=body
            if n in ('water','pool'):shade=water
            elif n in ('track','flag','red','tile','tileDark','russet'):shade=roof
            elif n in ('inscription','gold'):shade=sign
            elif n in ('glass','glass1','glass2','teal','solar','curtain','black','mesh','dark'):shade=window
            elif n in ('dry','grass','turf','turf2','privet','hedge','gravel','soil','roof'):shade=terrain
            elif g in ('11','12','体育') or n in ('road','pavers'): shade=street
            o.data.materials[j]=shade
for nd in (['28','01','10','03'] if full else ['28','01','03']):
    scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name[:2]==nd)
    r.resolution_x=(3200 if full else 960)
    r.resolution_y=int(r.resolution_x*(1.08 if nd=='10' else 9/16))
    r.filepath=str(here/('shots' if full else 'working')/('wire%s.png'%nd));bpy.ops.render.render(write_still=True)
