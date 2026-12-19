"""Inline local runtime and data so a single file works offline without a server."""
from pathlib import Path
import re, hashlib
base=Path(__file__).resolve().parents[1]
src=base/'Walk'
def read(p):return p.read_text(encoding='utf-8-sig')
html=read(src/'index.html')
include=[]
def script(m):
    p=src/m.group(1)
    assert p.parent.resolve()==src and p.is_file()
    include.append(p.name)
    js=re.sub(r'</script',lambda m:r'<\/script',read(p),flags=re.I)
    return '<script>\n'+js+'\n</script>'
html=re.sub(r'<script src="([\w.-]+\.js)"></script>',script,html)
comment='<!--\n漫游一中 · 场景来自用户提供资料及立体校园重建，室内布局为艺术近似。\nSky & textures: Poly Haven (CC0) — Kloofendal 48d Partly Cloudy Pure Sky, Asphalt 02, Aerial Grass Rock, Concrete Wall 004, Concrete Floor 02, Brown Mud Leaves 01.\n'+read(src/'THREE-LICENSE.txt')+'\n-->\n'
html=html.replace('</head>',comment+'</head>')
assert '秋在一中' not in html and '<script src' not in html and 'desks.js' in include and 'peers.js' in include
assert len(set(include))==len(include)
output=base/'漫游一中.html'
output.write_text(html,encoding='utf-8',newline='\n')
print(len(include),'sources,',output.stat().st_size,'bytes')
print(hashlib.sha256(output.read_bytes()).hexdigest())

