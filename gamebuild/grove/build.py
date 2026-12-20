import json,gzip,struct,base64,pathlib
p=pathlib.Path(__file__).resolve().parent
samples=json.loads((p/'trees.json').read_text())
species=sorted(set(s[0] for s in samples))
assert len(species)==17
samples.sort(key=lambda s:s[0])
buf=bytearray()
for t in samples:
    # individual scale, colour and direction retained
    buf.extend(struct.pack('<BhhbHHHHBBB',species.index(t[0]),round(t[1]*20),round(t[2]*20),round(t[3]*100),round(t[4]*100),round(t[5]*100),round(t[6]*100),round(t[7]*10000),*(min(255,round(c*255)) for c in t[8:])))
print(len(samples),len(buf))
def enc(x):return base64.b64encode(x).decode('ascii')
src=(p/'grove.template.js').read_text(encoding='utf-8-sig')
src=src.replace('@atlas@',enc((p/'canopy.webp').read_bytes())).replace('@binary@',enc(gzip.compress(bytes(buf)+(p/'geometry.bin').read_bytes(),6,mtime=0))).replace('@n@',str(len(samples)))
target=p.parents[1]/'Walk'/'grove.js'
target.write_text(src,encoding='utf-8')
print('Final JS: ',target.stat().st_size, 'bytes')
