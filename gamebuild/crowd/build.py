from pathlib import Path
import base64
here=Path(__file__).resolve().parent
src=(here/'people.template.js').read_text(encoding='utf-8-sig')
out=src.replace('@meta@',(here/'motion.json').read_text(encoding='utf-8')).replace('@data@',base64.b64encode((here/'poses.gz').read_bytes()).decode())
(here.parents[1]/'Walk'/'people.js').write_text(out,encoding='utf-8')
