from pathlib import Path
p=Path(__file__).resolve().parent
t=(p/'grove.template.js').read_text(encoding='utf-8-sig')
def rep(a,b):
    global t
    assert a in t,a
    t=t.replace(a,b)
rep("const nearMat=new T.MeshLambertMaterial({side:T.DoubleSide});",(p/'leaf.patch').read_text(encoding='utf-8-sig'))
rep("g.setAttribute('color',new T.Float32BufferAttribute(tones,3));","g.setAttribute('color',new T.Float32BufferAttribute(tones,3));g.setAttribute('isShrub',new T.Float32BufferAttribute(Array(12).fill(k>=8&&k<11?1:0),1));")
rep("s.vertexShader='varying vec2 crownY;","s.vertexShader='attribute float isShrub; varying vec2 crownY;")
rep("vec2(position.y,position.y*instanceMatrix","vec2(position.y+isShrub,position.y*instanceMatrix")
rep("function getGeometry(){","function getGeometry(k){")
rep("const pos=new Float32Array(q*12),tone=","const uv=new Float32Array(q*8),pos=new Float32Array(q*12),tone=")
rep("index[b]=a;","if(t<0){for(let j=0;j<4;j++){uv[i*8+j*2]=.02;uv[i*8+j*2+1]=.963;}}else{const l=k>=11?.5:0;uv.set([l+.25,0,l+.5,.43,l+.25,1,l,.43],i*8);}\n      index[b]=a;")
rep("g.setAttribute('tissue',new T.BufferAttribute(tone,1));","g.setAttribute('tissue',new T.BufferAttribute(tone,1));g.setAttribute('uv',new T.BufferAttribute(uv,2));")
rep("new T.InstancedMesh(getGeometry(),nearMat","new T.InstancedMesh(getGeometry(k),nearMat")
rep("pow(max(vTissue,.01),2.)*1.09","pow(max(vTissue,.01),2.)*1.21")
rep("vec3(.655,.626,.557)","vec3(.509,.483,.451)")
rep("T.LinearMipMapLinearFilter || T.LinearMipmapLinearFilter","T.LinearMipmapLinearFilter")
(p/'grove.template.js').write_text(t,encoding='utf8')
