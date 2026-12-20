from pathlib import Path
import json,re,subprocess,sys
# Use the previous atlas and prototype geometries; regenerate instance placement.
work=Path(__file__).resolve().parent
g=work.parent/'grove'
out=work.parents[1]/'Walk'
target=out/'grove.js'
src=target.read_text(encoding='utf-8-sig')
subprocess.run([sys.executable,str(g/'build.py')],check=True)
r=r"B64='[^']+', N=\d+;"
s=re.sub(r,re.search(r,target.read_text(encoding='utf-8')).group(),src)
assert 'lastQuality===quiet' in s
target.write_text(s,encoding='utf-8')
print('Retained tuned tree shaders and resampled instances.')
