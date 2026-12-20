import sys,os,bpy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
from director import run
run(*(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['all','none',2560,40,'film_','Pingdu']))
