"""Embed the three classroom reference photographs unchanged for offline use."""
from pathlib import Path
import base64
import json
import sys

root = Path(__file__).resolve().parents[2]
photos = (Path(sys.argv[1]) if len(sys.argv) > 1 else
          root / 'Blender' / 'refs' / 'textbooks')
files = [
    '5084b9d9c0487124f0c7d31e76da84b0.png',  # 数学 必修第一册
    'a4ead56881d7099c9cb9266625a32675.png',  # 数学 选择性必修第二册
    'd441768baa53112528341f83e368c20e.png',  # 物理 必修第三册
]

def uri(path):
    raw = path.read_bytes()
    if raw.startswith(b'\xff\xd8\xff'):
        kind = 'jpeg'
    elif raw.startswith(b'\x89PNG\r\n\x1a\n'):
        kind = 'png'
    elif raw.startswith(b'RIFF') and raw[8:12] == b'WEBP':
        kind = 'webp'
    else:
        raise ValueError('Unknown textbook format: ' + path.name)
    return 'data:image/' + kind + ';base64,' + base64.b64encode(raw).decode('ascii')

if __name__ == '__main__':
    data = [uri(photos / file) for file in files]
    (root / 'Walk' / 'textbooks.js').write_text(
        '// Source bytes; perspective and edge trimming are handled by UVs in desks.js.\n'
        'window.TEXTBOOKS=' + json.dumps(data, indent=1) + ';\n', encoding='utf-8')
