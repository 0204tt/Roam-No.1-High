from pathlib import Path
import argparse,base64,gzip
work=Path(__file__).parent
cli=argparse.ArgumentParser()
cli.add_argument('--output',type=Path,default=work.parent.parent/'Walk'/'nav.js')
args=cli.parse_args()
raw=(work/'grid.bin').read_bytes()
if len(raw)!=448*520*8**2:
    raise ValueError('Expected a fresh 3584 × 4160 grid. Re-run bake.exe first.')
payload=base64.b64encode(gzip.compress(raw,compresslevel=7,mtime=0)).decode()
src=(work/'runtime.js').read_text(encoding='utf-8-sig')
out=args.output
out.write_text(src.replace('@DATA@',payload),encoding='utf8')
print('Packed JS bytes:',out.stat().st_size,'to',out)
