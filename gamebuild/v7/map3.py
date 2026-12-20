from pathlib import Path
import base64,json
work=Path(__file__).resolve().parent
p=work.parents[1]/'Walk'/'maps.js'
s=p.read_text(encoding='utf-8-sig')
images=json.loads(s.split('=',1)[1].strip().strip(';'))
images['plan']='data:image/jpeg;base64,'+base64.b64encode((work/'plan.jpg').read_bytes()).decode()
p.write_text('window.IMGS='+json.dumps(images,separators=(',',':'))+';',encoding='utf8')
