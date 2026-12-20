/* Pingdu daylight grove. Foliage generated from Pingdu_Campus.blend. Standalone local data. */
(function(){
'use strict';
const IMAGE = 'data:image/webp;base64,@atlas@', B64='@binary@', N=@n@;
async function unpack(){
  let a=atob(B64), b=new Uint8Array(a.length);
  for(let i=0;i<a.length;i++)b[i]=a.charCodeAt(i);
  return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
window.makeGrove=async function(scene){
  const T=window.THREE, [tex,data]=await Promise.all([new T.TextureLoader().loadAsync(IMAGE),unpack()]);
  tex.colorSpace=T.SRGBColorSpace; tex.anisotropy=2; tex.minFilter=T.LinearMipmapLinearFilter;
  const bytes=new DataView(data), group=new T.Group(), time={value:0};
  group.name='林木 · 秋色';scene.add(group);
  const sets=Array.from({length:17},()=>({values:[],selected:[]}));
  const tmp=new T.Object3D(), c=new T.Color(), empty=new T.Matrix4().makeScale(0,0,0);
  let offset=0;
  const u8=()=>bytes.getUint8(offset++), u16=()=>{let k=bytes.getUint16(offset,true);offset+=2;return k;};
  const i16=()=>{let k=bytes.getInt16(offset,true);offset+=2;return k;};
  for(let i=0;i<N;i++){
    const n=u8(),x=i16()/20,z=-i16()/20,y=bytes.getInt8(offset++)/100;
    const sx=u16()/100,sz=u16()/100,h=u16()/100,rot=u16()*.0001;
    const col=new T.Color().setRGB(u8()/255,u8()/255,u8()/255);
    tmp.position.set(x,y,z); tmp.rotation.set(0,rot,0);tmp.scale.set(sx,h,sz);tmp.updateMatrix();
    const max=(n>=8&&n<11)?Math.min(12,5+h*2):Math.min(22,10+h*.77);
    sets[n].values.push({x,y,z,h,col,mat:tmp.matrix.clone(),enter:max*max,leave:(max+2)**2,near:false});
  }
  function cardGeom(k){
    // Two orthogonal cuts and a raised almost-horizontal canopy for the flight.
    const g=new T.BufferGeometry(), pts=[],uv=[],idx=[],tones=[];
    const cap=k<8?.674:k<11?.543:k<14?.407:.426;
    const width=k<2?.49:k<8?.53:k<11?.61:k<14?.213:.378;
    function card(P,top,brightness){
      const j=pts.length/3, U=k%5, V=(k/5|0)+(top?4:0);
      const X=width/.625*.5,Y=top?X:.462;
      for(let i=0;i<4;i++){
        pts.push(...P[i]);
        uv.push((U+.5+((i===0||i===3)?-X:X))/5,1-(V+.5+(i<2?Y:-Y))/8);
        tones.push(brightness,brightness,brightness);
      }
      idx.push(j,j+1,j+2,j,j+2,j+3);
    }
    let w=width,b=-.0775,t=1.0775;
    card([[-w,b,0],[w,b,0],[w,t,0],[-w,t,0]],false,1);
    card([[0,b,-w],[0,b,w],[0,t,w],[0,t,-w]],false,.946);
    card([[-w,cap,w],[w,cap,w],[w,cap,-w],[-w,cap,-w]],true,.88);
    g.setAttribute('position',new T.Float32BufferAttribute(pts,3));
    g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    g.setAttribute('color',new T.Float32BufferAttribute(tones,3));g.setAttribute('isShrub',new T.Float32BufferAttribute(Array(12).fill(k>=8&&k<11?1:0),1));
    g.setIndex(idx);return g;
  }
  const farMat=new T.MeshBasicMaterial({map:tex,alphaTest:.305,side:T.DoubleSide,vertexColors:true});
  farMat.onBeforeCompile=(s)=>{
    s.vertexShader='attribute float isShrub; varying vec2 crownY; \n'+s.vertexShader.replace('#include <begin_vertex>',[
      '#include <begin_vertex>',
      'crownY = vec2(position.y+isShrub,position.y*instanceMatrix[1][1]);'
    ].join('\n'));
    s.fragmentShader='varying vec2 crownY; \n'+s.fragmentShader.replace('#include <color_fragment>',[
      'vec3 pigment = diffuseColor.rgb;',
      '#include <color_fragment>',
      'float lower = smoothstep(.167,.265,crownY.x);',
      'float lime = (1.-smoothstep(1.202,1.31,crownY.y))*(1.-lower);',
      'vec3 bark = mix(vec3(.105,.075,.047),vec3(.509,.483,.451),lime);',
      'diffuseColor.rgb = mix(bark*(.72+pigment.r*.5),diffuseColor.rgb*1.93,lower);',
    ].join('\n'));
  };
    function foliageMask(){
    // Make two tiny cutouts for the decimated sprays. Bark samples the reserved white swatch.
    const mask=document.createElement('canvas');
    mask.width=512;mask.height=256;
    let ctx=mask.getContext('2d');
    ctx.fillStyle='#ffffff';ctx.fillRect(0,0,20,20);
    function lance(x0,y0,x1,y1,w,col){
      let dx=x1-x0,dy=y1-y0,d=Math.sqrt(dx*dx+dy*dy)+.0001,ox=-dy*w/d,oy=dx*w/d;
      ctx.fillStyle=col;
      ctx.beginPath();ctx.moveTo(x0,y0);
      ctx.bezierCurveTo(x0+dx*.25+ox,y0+dy*.25+oy,x0+dx*.39+ox,y0+dy*.39+oy,x1,y1);
      ctx.bezierCurveTo(x0+dx*.43-ox,y0+dy*.43-oy,x0+dx*.20-ox*.69,y0+dy*.20-oy*.69,x0,y0);
      ctx.fill();
    }
    for(let k=0;k<2;k++){
      let x=128+256*k;
      ctx.beginPath();ctx.moveTo(x,256);ctx.lineTo(x,8);ctx.strokeStyle='#e1c495';ctx.lineWidth=3;ctx.stroke();
      if(k===0){
        for(let sign of [-1,1]){
          lance(x,211,x+sign*111,136,38,'#c0c5a7');
          lance(x,162,x+sign*98,104,35,'#dddac2');
          lance(x,114,x+sign*75,71,29,'#f4f1e1');
          lance(x,67,x+sign*27,43,15,'#dfddc8');
        }
        lance(x,235,x,4,60,'#fbfbef');
        for(let i=0;i<10;i++){
          const y=216-i*17,w=Math.sin((i+1)*Math.PI/12)*54;
          for(let sign of [-1,1])lance(x,y,x+w*sign,y-39,2,'#d6caab');
        }
      } else {
        for(let i=0;i<18;i++){
          const y=245-12.77*i,w=20+104*Math.sin((i+.2)*Math.PI/18);
          for(let sign of [-1,1]){
            const dx=sign*w*(.94+Math.sin(i*17+sign)*.18);
            const dy=17+20*Math.cos(i*.28+sign*.9);
            lance(x,y,x+dx,y-dy,9+5*Math.sin(i*.7),['#f3eeea','#d5d3c7','#fffcf1'][i%3]);
            lance(x+dx*.38,y-.38*dy,x+dx*.77,y-18-dy*.96,5,'#ecebdb');
          }
        }
        lance(x,90,x,0,13,'#f9f2e3');
      }
    }
    const map=new T.CanvasTexture(mask);map.colorSpace=T.SRGBColorSpace;return map;
  }
  const nearMat=new T.MeshLambertMaterial({map:foliageMask(),alphaTest:.32,side:T.DoubleSide});

  nearMat.onBeforeCompile=(s)=>{
    s.uniforms.groveT=time;
    s.vertexShader='attribute float tissue; varying float vTissue; varying vec3 vTree; uniform float groveT;\n'+s.vertexShader.replace('#include <begin_vertex>',[
      '#include <begin_vertex>',
      'vTissue=tissue;',
      'vTree=(instanceMatrix*vec4(position,1.)).xyz;',
      'float bend=max(0.,position.y-.12);',
      'transformed.x+=bend*bend*.0048*sin(groveT*1.2+vTree.z*.38+vTree.x*.134);',
      'transformed.z+=bend*bend*.0025*cos(groveT*1.6+vTree.z*.46);'
    ].join('\n'));
    s.fragmentShader=[
      'varying float vTissue; varying vec3 vTree;',
      'float hashedBark(vec3 p){p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}',
      s.fragmentShader.replace('#include <color_fragment>',[
        '#include <color_fragment>',
        'if(vTissue<0.){',
        'float f=hashedBark(floor(vTree*vec3(52.,5.,52.)));',
        'float g=hashedBark(floor(vTree*vec3(142.,28.,142.)));',
        'float lime=(1.-smoothstep(1.219,1.265,vTree.y+.039*g))*step(vTissue,-.77);',
        'vec3 paint=mix(vec3(.121,.078,.051),vec3(.805,.768,.719),lime);',
        'diffuseColor.rgb=paint*(.48+.705*f+.35*g);',
        '}else{diffuseColor.rgb*=pow(max(vTissue,.01),2.)*1.21;totalEmissiveRadiance+=.129*diffuseColor.rgb;}'
      ].join('\n'))
    ].join('\n');
  };
  function getGeometry(k){
    const q=bytes.getUint32(offset,true);offset+=4;
    const uv=new Float32Array(q*8),pos=new Float32Array(q*12),tone=new Float32Array(q*4),index=new Uint16Array(q*6);
    for(let i=0;i<q;i++){
      for(let j=0;j<12;j++)pos[i*12+j]=i16()/13300;
      const t=i16()/13300;let a=i*4,b=i*6;
      tone[a]=tone[a+1]=tone[a+2]=tone[a+3]=t;
      if(t<0){for(let j=0;j<4;j++){uv[i*8+j*2]=.02;uv[i*8+j*2+1]=.963;}}else{const l=k>=11?.5:0;uv.set([l+.25,0,l+.5,.43,l+.25,1,l,.43],i*8);}
      index[b]=a;index[b+1]=a+1;index[b+2]=a+2;index[b+3]=a;index[b+4]=a+2;index[b+5]=a+3;
    }
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('tissue',new T.BufferAttribute(tone,1));g.setAttribute('uv',new T.BufferAttribute(uv,2));
    g.setIndex(new T.BufferAttribute(index,1));g.computeVertexNormals();return g;
  }
  sets.forEach((s,k)=>{
    s.far=new T.InstancedMesh(cardGeom(k),farMat,s.values.length);
    s.far.name='秋林 / 远景 '+k;
    s.near=new T.InstancedMesh(getGeometry(k),nearMat,80);
    s.near.name='秋林 / 实景 '+k;
    s.near.count=0;s.near.visible=false;
    for(const obj of [s.near,s.far]){
      obj.frustumCulled=false;
      obj.instanceMatrix.setUsage(T.DynamicDrawUsage);
      obj.castShadow=true;obj.receiveShadow=obj===s.near;group.add(obj);
    }
    s.values.forEach((v,i)=>{
      s.far.setMatrixAt(i,v.mat);s.far.setColorAt(i,k<2?c.setRGB(.56,.55,.47):v.col);
    });
  });
  const previous=new T.Vector3(10000,0,0);
  function updateLOD(p){
    if(previous.distanceToSquared(p)<.55)return;
    previous.copy(p);
    for(let s of sets){
      let swap=false, count=0;
      for(let i=0;i<s.values.length;i++){
        const v=s.values[i],a=p.x-v.x,b=p.z-v.z,h=Math.max(0,p.y-v.h*.6);
        const test=count<80 && a*a+b*b+h*h<(v.near?v.leave:v.enter);
        if(test!==v.near){swap=true;v.near=test;s.far.setMatrixAt(i,test?empty:v.mat);}
        if(test)s.selected[count++]=v;
      }
      if(swap){
        s.far.instanceMatrix.needsUpdate=true;
        s.near.count=count;s.near.visible=count!==0;
        for(let i=0;i<count;i++){
          const v=s.selected[i];s.near.setMatrixAt(i,v.mat);s.near.setColorAt(i,v.col);
        }
        s.near.instanceMatrix.needsUpdate=true;
        if(s.near.instanceColor)s.near.instanceColor.needsUpdate=true;
      }
    }
  }
  const fall=makeLeaves();
  function makeLeaves(){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute([0,0,0,-.021,.006,.019,-.038,.011,-.017,0,0,-.071,.028,.013,-.03,.032,.008,.018,0,0,.046],3));
    g.setIndex([0,1,2,0,2,3,0,3,4,0,4,5,0,5,6,0,6,1]);g.computeVertexNormals();
    const L=76, leaf=new T.InstancedMesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}),L);
    leaf.name='风中的落叶';leaf.frustumCulled=false;leaf.instanceMatrix.setUsage(T.DynamicDrawUsage);group.add(leaf);
    let arr=[];
    for(let i=0;i<L;i++){
      leaf.setColorAt(i,c.setHex([0xd09234,0xc57321,0x965124,0xcc8345,0xf9b042][i%5]));
      arr.push({x:0,z:0,y:0,phase:i*.683,cycle:-1,speed:.59+.43*Math.random()});
    }
    let timer=0;
    return function(p,t,dt){
      leaf.visible=p.y<13;if(!leaf.visible)return;
      timer+=Math.max(0,Math.min(.07,dt||.016));
      let n=0;
      for(let i=0;i<L;i++){
        let d=arr[i],s=timer*.14*d.speed+d.phase,cycle=Math.floor(s),f=s-cycle;
        if(d.cycle!==cycle || (p.x-d.x)**2+(p.z-d.z)**2>37*37){
          d.cycle=cycle;d.x=p.x+(Math.random()-.5)*39;d.z=p.z+(Math.random()-.5)*39;
          d.y=3.3+Math.random()*5.2;
        }
        let a=timer*1.23+d.phase;
        tmp.position.set(d.x+2*f+Math.sin(a)*.73,.155+d.y*(1-f),d.z+.64*Math.sin(1.34*a));
        if(Math.abs(p.x-tmp.position.x)<.45 && Math.abs(p.z-tmp.position.z)<.45)continue;
        tmp.rotation.set(a*1.92,a,Math.sin(a*1.66));
        tmp.scale.setScalar(Math.min(1,f*21,(1-f)*20)*(.85+.23*Math.cos(d.phase)));
        tmp.updateMatrix();leaf.setMatrixAt(n++,tmp.matrix);
      }
      leaf.count=n;leaf.instanceMatrix.needsUpdate=true;
    }
  }
  return function update(camera,t,dt){
    const p=camera.position;
    time.value=t||0;
    updateLOD(p);
    fall(p,t,dt);
  }
}
})();
