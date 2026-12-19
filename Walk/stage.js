'use strict';
window.openCampus=async function(canvas,report,low){
 const T=THREE,V=T.Vector3, scene=new T.Scene(),camera=new T.PerspectiveCamera(62,1,.1,3400);
 const renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:false});
 let quiet=low,scale=1;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
 const sun=new T.DirectionalLight(0xffefd7,2.38),skyLight=new T.HemisphereLight(0xfffaff,0x9799aa,1.81);
 scene.add(sun,skyLight,sun.target);sun.castShadow=true;
 const sh=sun.shadow;sh.mapSize.setScalar(Math.min(renderer.capabilities.maxTextureSize,low?2048:4096));
 sh.camera.far=1850;sh.radius=2;
 const loader=new T.TextureLoader();
 const mats={uDusk:{value:0},uWalker:{value:new T.Vector4(1e4,1e4,0,1)},uBodyMap:{value:null},offHook:{value:new T.Vector3(10000,10000,1)}},time={value:0},sceneMeshes=[],moving=[],beacons=new T.Group();
 const angle=new V(-.68,1,.5).normalize();
 let sky,site,grove;
 scene.fog=new T.FogExp2(0xcbd8df,.0027);
 function loadTextures(){
   return Promise.all(['concrete','grass','road','sky'].map(async name=>{
     const m=await loader.loadAsync(IMGS[name]);m.wrapS=m.wrapT=T.RepeatWrapping;
     if(name==='sky'){
       m.colorSpace=T.SRGBColorSpace;m.repeat.x=-1;sky=m;
       const sphere=new T.Mesh(new T.SphereGeometry(2220,52,28),new T.MeshBasicMaterial({map:m,side:T.BackSide,fog:false,depthWrite:false}));
       sphere.rotation.y=1.7;sphere.renderOrder=-1000;sphere.name='晴空';scene.add(sphere);site=sphere;
     }else m.anisotropy=4;
     mats['u'+name]={value:m}
   }));
 }
 // Surface detail is evaluated in real metres, including roof rows, staggered bricks and concrete joints.
 // Tileable clipped-privet detail at real leaf scale, shared by all low garden borders.
 const sprig=document.createElement('canvas');sprig.width=sprig.height=512;
 {
    const g=sprig.getContext('2d');let k=7652;const random=()=>((k=Math.imul(k,1664525)+1013904223>>>0)/4294967296);
    g.fillStyle='#252519';g.fillRect(0,0,512,512);
    for(let i=0;i<2860;i++){
      const x=random()*512,y=random()*512,s=.44+random()*.94,angle=random()*6.283;
      let v=54+Math.round(142*random()*(.48+.52*i/2860));
      for(const a of [0,x<26?512:-512])for(const b of [0,y<26?512:-512]){
        if(x+a< -28||y+b< -28||x+a>540||y+b>540)continue;
        g.setTransform(s*Math.cos(angle),s*Math.sin(angle),-s*Math.sin(angle),s*Math.cos(angle),x+a,y+b);
        g.beginPath();g.moveTo(-12,0);g.quadraticCurveTo(-4,-12,13,0);g.quadraticCurveTo(-5,10,-12,0);
        g.fillStyle='rgb('+v+','+(v+12)+','+(v-9)+')';g.fill();g.strokeStyle='#15230e94';g.lineWidth=.9;g.stroke();
        g.beginPath();g.moveTo(-13,0);g.lineTo(8,0);g.strokeStyle='#edeaa561';g.stroke()
      }
    }
    const m=new T.CanvasTexture(sprig);m.wrapS=m.wrapT=T.RepeatWrapping;m.anisotropy=4;mats.uprivet={value:m};
 }
 const material=new T.MeshLambertMaterial({vertexColors:true,flatShading:true,side:T.DoubleSide});
 material.onBeforeCompile=shader=>{
    Object.assign(shader.uniforms,mats,{uTime:time});
    shader.vertexShader='uniform float uTime; varying vec3 survey;\n'+shader.vertexShader.replace('#include <begin_vertex>',[
     '#include <begin_vertex>',

     'survey=transformed;'].join('\n'));
    shader.fragmentShader=[
    'varying vec3 survey;uniform vec3 offHook;uniform vec4 uWalker;uniform sampler2D uBodyMap;uniform float uTime,uDusk;uniform sampler2D uconcrete,ugrass,uroad,uprivet,uLampPool;',
    'vec2 bands(vec2 q,vec2 w){return floor(q)*w+min(fract(q),w);}',
    'float hashCell(vec2 k){vec3 p=fract(k.xyx*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}',
    horizon,
    shader.fragmentShader.replace('#include <color_fragment>',[
     'int id=int(vColor.a*255.+.5);',
     'diffuseColor.rgb=pow(vColor.rgb,vec3(2.2));',
     'vec3 p=survey;', 'float dist=length(vViewPosition);',
     // Only remove the lifted handset and its hanging lead, never the cradle.
     'if(abs(p.x-offHook.x)<.3&&abs(p.z+offHook.y)<.21&&p.y<1.66){',
     'float localU=(-p.z-offHook.y)*offHook.z;float front=(p.x-offHook.x)*offHook.z;',
     'if((localU<-.091&&p.y>1.30&&front>.195)||(p.y<1.253&&front>.098&&localU<.059))discard;}',
     'vec3 wn=normalize(cross(dFdx(p),dFdy(p)));',
     'vec3 a=abs(wn);',
     'vec2 uv=a.y>.62?p.xz:vec2(a.x>a.z?p.z:p.x,p.y);',
     'vec3 bounce=vec3(0.);',
     'if(id==1 || id==2 || id==3 || id==4){',
     'vec2 d= id==1?vec2(.235,.069):id==2?vec2(.24,.151):id==3?vec2(.94,.63):vec2(.29,.149);',
     'vec2 c=uv/d;vec2 aa=max(fwidth(c),vec2(.001));if(id==1 || id==4)c.x+=.5*mod(floor(c.y),2.);',
     'vec2 w=(id==1?.0059:.007)/d;',
     'vec2 center=c+.5*w;',
     'vec2 mortar=clamp((bands(center+.5*aa,w)-bands(center-.5*aa,w))/aa,0.,1.);',
     'float vis=1.-smoothstep(.22,.79,max(aa.x,aa.y));',
     'float noise=hashCell(floor(c));',
     'vec3 tile=diffuseColor.rgb*(.83+.28*noise);',
     'vec3 joint=(id==1)?vec3(.389,.197,.164):tile*.42;',
     'float ratio=1.-(1.-mortar.x)*(1.-mortar.y);',
     'vec3 farTint=mix(diffuseColor.rgb*.97,joint,(w.x+w.y-w.x*w.y)*.84);',
     'diffuseColor.rgb=mix(id==1?farTint:diffuseColor.rgb*.93,mix(tile,joint,ratio*.84),vis);',
     'float grit=texture2D(uconcrete,uv*.156).r;',
     'diffuseColor.rgb*=.72+grit*.48;',
     'if(id==1){',
     'float patina=texture2D(uconcrete,vec2(uv.x*.053,uv.y*.115)).g;',
     'float splash=1.-smoothstep(.3,1.5,p.y+.29*patina);',
     'diffuseColor.rgb*=vec3(.779,.861,.975)*(.90+.19*patina-.142*splash);',
     'diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.94,1.08,1.148),.57*noise*vis);',

     '}',
     '}else if(id==5){',
     'vec3 tex=texture2D(ugrass,uv*.117).rgb;diffuseColor.rgb*=.41+tex*vec3(1.22,1.42,1.91);',
     'if(abs(vColor.b*255.-35.)<.5||abs(vColor.b*255.-40.)<.5||abs(vColor.b*255.-44.)<.5){',
     'vec3 l=texture2D(uprivet,uv*.98).rgb;',
     'diffuseColor.rgb*=pow(max(l*2.13,vec3(.13)),vec3(2.15))*mix(.43,.90,smoothstep(.13,.76,p.y));}',
     '}else if(id==6){diffuseColor.rgb*=texture2D(uroad,uv*.151).rgb*2.98+.12;',
     '}else if(id==14){',
     'vec3 r=reflect(normalize(p-cameraPosition),wn);',
     'float edge=1.-abs(dot(normalize(cameraPosition-p),wn));',
     'float pane=hashCell(floor(uv*vec2(.96,1.21)));',
     'vec3 greenSky=mix(vec3(.024,.08,.044),skyBounce(r),smoothstep(-.12,.18,r.y));',
     'float treeLine=texture2D(ugrass,vec2(atan(r.x,r.z)*.93, .13+r.y*.76)).g;',
     'float canopy=(1.-smoothstep(.13,.57,r.y+treeLine*.43))*smoothstep(-.45,-.1,r.y);',
     'greenSky=mix(greenSky,vec3(.055,.092,.041)+vec3(.19,.21,.073)*treeLine,canopy);',
     'diffuseColor.rgb*=.47+.19*pane;',
     'bounce=vec3(.004,.017,.011)+greenSky*vec3(.079,.128,.101)*(.86+.32*pane+edge*edge);',
     '}else if(id==16){',
     'float grain=hashCell(floor(uv*357.));float mottled=texture2D(uconcrete,uv*.43).r;',
     'diffuseColor.rgb*=.65+.55*mottled+.46*(grain-.5)*(1.-smoothstep(2.3,6.4,dist));',
     '}else if(id==17){diffuseColor.rgb*=.97+.06*hashCell(floor(uv/.614));',
     '}else if(id==7){',
     'vec3 w=reflect(normalize(p-cameraPosition),wn);',
     'bounce=mix(vec3(.034,.045,.042),skyBounce(w)*.256,smoothstep(-.065,.085,w.y));',
     'float pane=hashCell(floor(uv*vec2(.33,.268)));',
     'float grazing=1.-clamp(abs(dot(normalize(p-cameraPosition),wn)),0.,1.);',
     'diffuseColor.rgb*=.16+pane*.081;bounce*=(.29+.105*pane+.32*grazing*grazing);',
     'if(uDusk>.001 && a.y<.21 && pane>.63){',
     'vec2 blinds=fract((uv+vec2(w.x+w.z,w.y)*.12)*vec2(2.9,8.9));',
     'bounce+=uDusk*vec3(.47,.258,.079)*(.7+.3*pane)*(.72+.19*blinds.x+.09*blinds.y);}',
     '}else if(id==8){diffuseColor.rgb*=.526+texture2D(uconcrete,uv*.421).r*.84;',
     '}else if(id==9){',
     'vec3 n=normalize(vec3(sin(2.*uTime+4.*p.z)*.032,1.,sin(2.*uTime+5.9*p.x)*.028));',
     'vec3 w=reflect(normalize(p-cameraPosition),n);bounce=skyBounce(w)*.23;',
     '}else if(id==11){bounce=vec3(.19,.097,.016);',
     '}else if(id==12){bounce=vec3(.075,.083,.087)+vec3(1.,.62,.31)*uDusk;',
     '}else if(id==13){bounce=vec3(.035);}',
     'diffuseColor.rgb*=mix(.78,1.,smoothstep(0.,1.25,p.y)+.22*(1.-smoothstep(0.,1.25,p.y)));'
    ].join('\n')).replace('#include <opaque_fragment>',[
     '#if NUM_DIR_LIGHTS>0',
     'if(id==1){',
     'float lit=clamp(dot(normal,directionalLights[0].direction),0.,1.)*smoothstep(.065,.31,outgoingLight.r);',
     'float shine=pow(max(0.,dot(normal,normalize(normalize(vViewPosition)+directionalLights[0].direction))),8.);',
     'outgoingLight+=(1.-ambience.y)*vec3(.018,.005,.003)+lit*vec3(.019,.017,.016)*(.78+.22*shine);}',
     '#endif',
     'if(id==6)outgoingLight*=vec3(1.21,1.2,1.33);',
     'if(id==5)outgoingLight*=.68;',
     'if(p.y<4.16&&p.y>.47){',
     'float west=length(max(abs(p.xz-vec2(-54.90,-64.231))-vec2(9.09,1.23),vec2(0.)));',
     'float east=length(max(abs(p.xz-vec2(-.51,-76.538))-vec2(8.77,1.23),vec2(0.)));',
     'float hall=length(max(abs(p.xz-vec2(15.577,-159.75))-vec2(7.09,2.48),vec2(0.)));',
     'float indoor=1.-smoothstep(.0,.6,min(west,min(east,hall)));',
     'float strip=.92+.085*cos(p.x*1.92)*smoothstep(.5,3.8,p.y);',
     'outgoingLight+=diffuseColor.rgb*vec3(.53,.497,.455)*indoor*strip;',
     'if(id==17)bounce+=vec3(.138,.118,.10)*indoor;',
     'if(indoor>.0 && p.y>.59&&p.y<.605&&a.y>.93){',
     'vec2 st=p.xz/.606;vec2 f=abs(fract(st)-.5);',
     'vec2 aa=clamp(fwidth(st),vec2(.001),vec2(.25));',
     'vec2 joint=smoothstep(.495-aa*.5,.495+aa*.5,f)*min(vec2(1.),.016/aa);',
     'float grout=max(joint.x,joint.y);',
     'outgoingLight*=1.-indoor*(.39*grout+.057*hashCell(floor(st)));',
     'float sideLight=exp(-.13*min(pow(abs(p.x-8.07),2.),pow(abs(p.x-23.08),2.)));',
     'bounce+=indoor*(.038+sideLight*.092)*vec3(1.,.94,.86);}',
     'if(id==12)bounce+=vec3(.93,.895,.83)*indoor;',
     '}',
     'if(uDusk>.001&&p.y<4.2&&id!=9){',
     'float pool=texture2D(uLampPool,(p.xz+vec2(260.,410.))/540.).r;',
     'outgoingLight+=diffuseColor.rgb*vec3(.598,.35,.143)*pool*uDusk*(.45+.55*a.y)*(1.-smoothstep(.9,4.2,p.y));}',
     'outgoingLight+=bounce;',
     // Sample the live cast shadow on the actual surface, even for kerbs and striping.
     'vec2 castUV=(p.xz-uWalker.xy)*vec2(1.,-1.)/uWalker.w;',
     'if(max(abs(castUV.x),abs(castUV.y))<.49 && a.y>.67 && abs(p.y-uWalker.z)<.26){',
     'float penumbra=texture2D(uBodyMap,castUV+.5).a;',
     'outgoingLight*=1.-(1.-ambience.y*.7)*vec3(.49,.46,.397)*penumbra*(1.-smoothstep(.12,.26,abs(p.y-uWalker.z)));}',

     '#include <opaque_fragment>'
    ].join('\n'))
    ].join('\n');
 };
 // One waving surface. The stars share UVs with the cloth so they cannot float or flicker.
 function flagSurface(g){
   const c=document.createElement('canvas');c.width=1536;c.height=1024;
   const ctx=c.getContext('2d');ctx.scale(51.2,51.2);ctx.fillStyle='#ef161c';ctx.fillRect(0,0,30,20);
   ctx.fillStyle='#f6eddf';ctx.fillRect(0,0,.135,20);ctx.fillStyle='#ffde13';
   for(const [x,y,r] of [[5,5,3],[10,2,1],[12,4,1],[12,7,1],[10,9,1]]){
     const a=r===3?-Math.PI/2:Math.atan2(5-y,5-x);ctx.beginPath();
     for(let k=0;k<10;k++){let t=a+k*Math.PI/5,l=r*(k%2?.381966:1);ctx.lineTo(x+l*Math.cos(t),y+l*Math.sin(t))}
     ctx.closePath();ctx.fill()
   }
   const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
   const uv=new Float32Array(65*37*2);
   for(let k=0;k<65*37;k++){uv[2*k]=(k%65)/64;uv[2*k+1]=1-Math.floor(k/65)/36}
   g.setAttribute('uv',new T.BufferAttribute(uv,2));
   const cloth=new T.MeshLambertMaterial({side:T.DoubleSide,map,emissive:0x320400,flatShading:true});
   cloth.onBeforeCompile=shader=>{
     shader.uniforms.wind=time;
     shader.vertexShader='uniform float wind;\n'+shader.vertexShader.replace('#include <begin_vertex>',[
       'float u=uv.x; float v=1.-uv.y;',
       'float a=6.2831853*(1.23*u-.115*v)-wind*2.31;',
       'vec3 transformed=vec3(.087+u*(2.93+.024*sin(a)),19.59-2.*v+u*(-.144+.076*sin(a-.38)),47.45-u*(.285+.24*sin(a)+.053*sin(2.*a+.27)));'
     ].join('\n'))
   };
   return cloth;
 }
 async function geometry(){
    let blob=Uint8Array.from(atob(window.SITE_PACK),s=>s.charCodeAt(0));window.SITE_PACK=null;
    const buf=await new Response(new Blob([blob]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
    let off=0,i=0;
    for(const [name,grp,count,size,d1,d2,d3] of SITE_META){
       let raw=new Int32Array(buf,off,3*count);off+=12*count;
       const col=new Uint8Array(buf,off,4*count);off+=4*count;
       let idx=new Int32Array(buf,off,size);off+=4*size;
       const points=new Float32Array(3*count);
       for(let k=0;k<3;k++){let q=0;for(let j=0;j<count;j++)points[j*3+k]=(q+=raw[k*count+j])*.00025;}
       for(let j=1;j<size;j++)idx[j]+=idx[j-1];
       let g=new T.BufferGeometry();
       g.setAttribute('position',new T.BufferAttribute(points,3));g.setAttribute('color',new T.BufferAttribute(col,4,true));
       g.setIndex(new T.BufferAttribute(count<65536?new Uint16Array(idx):new Uint32Array(buf,idx.byteOffset,size),1));
       g.computeBoundingBox();g.computeBoundingSphere();g.computeVertexNormals();
       let ob=new T.Mesh(g,material);ob.name=name;ob.castShadow=grp!=='11'&&grp!=='70'&&!name.includes('落叶')&&!name.includes('漂叶');ob.receiveShadow=true;
       if(name==='升旗台 · 旗面'){ob.material=flagSurface(g);ob.castShadow=false;ob.receiveShadow=false}
       if(name.includes('透光玻璃')){
          ob.material=new T.MeshPhongMaterial({side:T.DoubleSide,transparent:true,depthWrite:false,opacity:.164,color:0xacc5cc,specular:0xf4ebe1,shininess:74});
          ob.castShadow=false;
       }
       ob.userData={bounds:g.boundingBox,sizes:[size,d1,d2,d3],grp,detail:count<110||grp==='11'};
       ob.frustumCulled=true;ob.matrixAutoUpdate=false;scene.add(ob);sceneMeshes.push(ob);
       if(name.includes('乌篷舟')||name.includes('练习球'))moving.push(ob);
       if(++i%36===0){report(25+Math.round(51*i/SITE_META.length),'整理教学楼与林荫道');await new Promise(r=>setTimeout(r,0));}
    }
 }
 report(12,'读取三维校园');
 await Promise.all([loadTextures(),geometry(),WalkNav.ready,makeGrove(scene).then(fn=>grove=fn)]);
 // Printed cards mounted on the inclined frames. Use one atlas for all
 // nine stands; a shared slant keeps the lettering on the printed face.
 function corridorPrint(){
   const c=document.createElement('canvas');c.width=1536;c.height=640;
   const ctx=c.getContext('2d'),titles=['书香校园','校园运动会','社团风采'];
   function line(txt,x,y,size,col,family='Microsoft YaHei'){
     ctx.fillStyle=col;ctx.font='bold '+size+'px '+family;ctx.textAlign='center';ctx.fillText(txt,x,y)
   }
   for(let j=0;j<3;j++){
     ctx.save();ctx.translate(j*512,0);
     const hue=['#973932','#a22531','#244865'][j];
     const paper=ctx.createLinearGradient(0,0,0,640);
     paper.addColorStop(0,'#fffdfa');paper.addColorStop(1,['#efd9b0','#ffefe2','#d3e5ea'][j]);ctx.fillStyle=paper;ctx.fillRect(0,0,512,640);
     ctx.fillStyle=hue;ctx.fillRect(0,0,512,113);ctx.fillRect(0,597,512,43);
     ctx.strokeStyle='#eee4c6';ctx.strokeRect(9,9,494,622);
     line('山 东 省 平 度 第 一 中 学',256,32,16,'#f9dfb4');
     line(titles[j].split('').join('  '),256,89,43,'#fffaf0','SimSun');
     let sub=j===0?['诗文','科学','历史']:j===1?['田径','篮球','排球','羽毛球']:['文学','合唱','美术','摄影'];
     line(['阅 读 推 荐   /   名 著 之 旅','校 园 赛 事   /   精 彩 瞬 间','多 彩 课 间   /   兴 趣 小 组'][j],256,149,19,hue);
     for(let i=0;i<sub.length;i++){
       const col=470/sub.length,x=21+i*col;
       ctx.fillStyle=hue;ctx.fillRect(x+3,170,col-6,40);line(sub[i],x+col*.5,198,21,'white');
       const rows=j===0?2:3;
       for(let k=0;k<rows;k++){
          const y=224+355/rows*k;
          ctx.fillStyle='#fffdf5';ctx.fillRect(x+4,y,col-8,355/rows-10);
          const a=x+col/2;
          if(!j){
             ctx.fillStyle=['#984232','#435e56','#29415d','#c89259','#436679','#802f39'][i*2+k];
             ctx.fillRect(a-36,y+7,72,105);ctx.strokeStyle='#eddaa2';ctx.strokeRect(a-32,y+11,64,97);
             const nm=['诗经','东坡词','梦溪笔谈','天工开物','史记','资治通鉴'][i*2+k];
             Array.from(nm).forEach((ch,l)=>line(ch,a,y+35+l*18,17,'#ffeec5','SimSun'));
          }else{
             ctx.fillStyle=['#5a756e','#c9996e','#ae6756','#639599','#916057','#6d786f'][(k*4+i)%6];ctx.fillRect(x+11,y+8,col-22,63);
             ctx.fillStyle='#f0e0b255';ctx.beginPath();ctx.arc(a+10*(k-1),y+38,24,0,Math.PI*2);ctx.fill();
             line(['春','夏','秋','冬'][(i+2*k)%4],a,y+49,26,'#fffbe9','KaiTi');
          }
          for(let l=0;l<3;l++){ctx.fillStyle=l?'#bab0a2':hue;ctx.fillRect(x+13,y+(j?79:123)+l*8,col-27-l*7,3)}
       }
     }
     line('砺 志 求 真    ·    感 恩 报 国',256,625,17,'#fff3d5');
     ctx.restore()
   }
   const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
   const points=[],uv=[],indices=[];
   for(const [cx,cy] of [[14.12,162.025],[-138/2.6-3.24,167/2.6+1.335],[5/2.6-3.24,199/2.6+1.335]]){
     for(let j=0;j<3;j++){
       let p=points.length/3;
       for(const [u,v] of [[0,0],[1,0],[1,1],[0,1]]){
          points.push(cx+(j-1)*1.12+(u-.5)*.961,1.561+(v-.5)*1.155,-cy+.041-(v-.5)*1.155*.335);
          uv.push((j+.003+u*.994)/3,.003+.994*v)
       }
       indices.push(p,p+1,p+2,p,p+2,p+3)
     }
   }
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(points,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(indices);
   const prints=new T.Mesh(g,new T.MeshBasicMaterial({map,color:0xd8cfca}));prints.layers.enable(3);scene.add(prints)
 }
 corridorPrint();
 // Build a compact illumination map once from real luminaire vertices. No per-lamp draw calls.
 const treeCards=new Set(), lamps=new Map();
 scene.getObjectByName('林木 · 秋色')?.traverse(o=>{
   if(o.isInstancedMesh&&o.material?.isMeshBasicMaterial)treeCards.add(o.material)
 });
 for(const o of sceneMeshes){
   const {color,position}=o.geometry.attributes;
   for(let i=3;i<color.array.length;i+=4){
     if(color.array[i]!==12)continue;
     const k=3*(i>>2),x=position.array[k],z=position.array[k+2],y=position.array[k+1];
     if(y<2.7||y>10||Math.abs(x)>235||z>124||z< -402)continue;
     const key=(Math.round(x/2)+172)*352+Math.round(z/2)+211;
     const p=lamps.get(key)||[0,0,0,0];p[0]+=x;p[1]+=z;p[2]+=y;p[3]++;lamps.set(key,p)
   }
 }
 const poolMap=document.createElement('canvas');poolMap.width=poolMap.height=1024;
 const pen=poolMap.getContext('2d');
 pen.fillStyle='black';pen.fillRect(0,0,1024,1024);
 for(const [x,z,h,n] of lamps.values()){
   const u=(x/n+260)*1024/540,v=(z/n+410)*1024/540,r=(2+h/n*.98)*1024/540;
   const light=pen.createRadialGradient(u,v,0,u,v,r);
   light.addColorStop(0,'rgba(255,255,255,.95)');light.addColorStop(.4,'rgba(255,255,255,.6)');light.addColorStop(1,'rgba(255,255,255,0)');
   pen.fillStyle=light;pen.fillRect(u-r,v-r,2*r,2*r)
 }
 const groundLight=new T.CanvasTexture(poolMap);groundLight.flipY=false;
 mats.uLampPool={value:groundLight};
 const movePeople=peopleMotion(sceneMeshes);await movePeople.ready;
 report(83,'铺设校园小路');
 // Reflection cameras have an oblique water clip plane; one active surface at most.
 const orbit={value:new V()},ambience={value:new T.Vector4()},lampMix=mats.uDusk;
 const mirrors=[];
 if(renderer.extensions.has('EXT_color_buffer_float')){
   function water(geom,x,y,z){
     const rt=new T.Reflector(geom,{color:0x819b91,textureWidth:640,textureHeight:384,multisample:0,clipBias:.001});
     rt.rotation.x=-Math.PI/2;rt.position.set(x,y,z);
     rt.material.uniforms.clockT=time;rt.material.uniforms.solar=orbit;rt.material.uniforms.dusk=ambience;
     rt.material.fragmentShader='uniform float clockT;uniform vec3 solar;uniform vec4 dusk;\n'+rt.material.fragmentShader.replace('vec4 base = texture2DProj( tDiffuse, vUv );',[
       'vec2 co=vUv.xy/vUv.w;','float s=sin(co.y*392.+clockT*1.35+sin(co.x*42.))+sin(co.y*217.+co.x*16.+clockT*.7);',
       'co.y+=s*.0028; co.x+=sin(co.y*108.+clockT)*.00133;',
       'vec4 base=texture2D(tDiffuse,co);base.rgb=base.rgb*vec3(.62,.647,.683)+vec3(.013,.046,.043)*(1.-dusk.y*.8)+s*.004;',
       'vec3 eye=normalize(waterPos-cameraPosition);',
       'float cap=sin(waterPos.z*19.+4.*sin(waterPos.x*17.+clockT*2.)-clockT*.3)+.47*cos(waterPos.z*48.+waterPos.x*25.-clockT);',
       'vec3 wake=reflect(eye,normalize(vec3(.044*cap,1.,.018*s)));',
       'float lobe=max(0.,dot(wake,solar));',
       'base.rgb+=dusk.x*dusk.z*vec3(1.,.53,.137)*((.098+.11*cap)*pow(lobe,95.)+(.36+base.r)*pow(lobe,1420.));'].join('\n'));
     rt.material.vertexShader='varying vec3 waterPos;\n'+rt.material.vertexShader.replace(/void\s+main\s*\(\s*\)\s*\{/,'void main() { waterPos=(modelMatrix*vec4(position,1.)).xyz;');
     rt.material.fragmentShader='varying vec3 waterPos;\n'+rt.material.fragmentShader;
     rt.updateMatrixWorld();rt.userData.bounds=new T.Box3().setFromObject(rt);rt.visible=false;mirrors.push(rt);scene.add(rt);
   }
   // The polished terrazzo has a soft, shallow reflection. Only render the
   // current passage, with a low-res mirror; tiled base stays in the main pass.
   // Layer 3 keeps the reflected pass local. Never redraw the entire campus,
   // vegetation atlas and skyline solely for the floor finish.
   for(const mesh of sceneMeshes)if(mesh.userData.grp==='32')mesh.layers.enable(3);
   for(const o of [sun,skyLight,site])o.layers.enable(3);
   function polish(x,y,w,h){
     const r=new T.Reflector(new T.PlaneGeometry(w,h),{textureWidth:448,textureHeight:256,clipBias:.001,multisample:0});
     r.camera.layers.set(3);
     r.position.set(x,.6025,-y);r.rotation.x=-Math.PI/2;r.updateMatrixWorld();
     r.userData.bounds=new T.Box3().setFromObject(r);r.visible=false;r.renderOrder=1;
     const m=r.material;
     m.transparent=true;m.depthWrite=false;
     m.fragmentShader=m.fragmentShader.replace('vec4 base = texture2DProj( tDiffuse, vUv );',[
       'vec2 st=vUv.xy/vUv.w;',
       'vec2 dx=vec2(.0037,0.);vec2 dy=vec2(0.,.009);',
       'vec3 foggy=.28*texture2D(tDiffuse,st).rgb;',
       'foggy+=.12*(texture2D(tDiffuse,st+dy).rgb+texture2D(tDiffuse,st-dy).rgb);',
       'foggy+=.12*(texture2D(tDiffuse,st+2.*dy+dx).rgb+texture2D(tDiffuse,st-2.*dy-dx).rgb);',
       'foggy+=.12*(texture2D(tDiffuse,st+dx).rgb+texture2D(tDiffuse,st-dx).rgb);'
     ].join('\n')).replace('vec4( blendOverlay( base.rgb, color ), 1.0 )','vec4(foggy*vec3(1.02,.985,.95),.162)');
     scene.add(r);mirrors.push(r)
   }
   let e=new T.CircleGeometry(1,96);e.scale(22.18,12.73,1);water(e,0,.472,0);water(new T.PlaneGeometry(55.65,332.1),192.1,-2.37,-74.24);
   polish(15.577,159.75,14.89,5.47);
   polish(-54.927,64.231,19.35,3.414);
   polish(-.504,76.538,18.28,3.414);
 }
 const mirrorFrustum=new T.Frustum(),pv=new T.Matrix4();
 const fountain=new T.Group();scene.add(fountain);
 let jets=780,jetGeo=new T.BufferGeometry(),jetPts=new Float32Array(jets*3);
 jetGeo.setAttribute('position',new T.BufferAttribute(jetPts,3));
 let mist=new T.Points(jetGeo,new T.PointsMaterial({size:.093,color:0xd7fbff,transparent:true,opacity:.845,depthWrite:false}));
 mist.frustumCulled=false;fountain.add(mist);fountain.visible=false;
 const blooms=new Map();
 function flower(key,x,y,z){
    if(blooms.has(key))return;
    const bunch=new T.Group();bunch.position.set(x,z,-y);scene.add(bunch);
    const stem=new T.MeshLambertMaterial({color:0x46652d}),petal=new T.MeshLambertMaterial({color:0xfffbe9}),yellow=new T.MeshLambertMaterial({color:0xe9a623});
    for(let j=0;j<10;j++){
      let p=new T.Group();p.position.set(.077*(j%5-2),.168,.09*(j%2));p.rotation.set(.63+Math.random()*.28,j,-.27*(j%5-2));bunch.add(p);
      let stalk=new T.Mesh(new T.CylinderGeometry(.006,.006,.36,5),stem);p.add(stalk);
      for(let i=0;i<11;i++){
        const q=new T.Mesh(new T.SphereGeometry(.025,6,5),petal),a=Math.PI*2*i/11;
        q.scale.set(1.64,.5,.58);q.rotation.y=-a;q.position.set(.041*Math.cos(a),.18,.041*Math.sin(a));p.add(q);
      }
      let centre=new T.Mesh(new T.SphereGeometry(.029,8,6),yellow);centre.position.y=.19;p.add(centre)
    }
    blooms.set(key,bunch);
 }
 scene.add(beacons);
 const shadowOrigin=new V(9999,0,0);
 // The sun position drives the sky, shadow projection, glass and water together.
 // Each key: campus minute, solar azimuth (from south), height, direct colour & power,
 // hemisphere colour & power, horizon fog, warm scattering, dusk lamps, night mixture.
 const keys=[
   [0,0,-50,0x9dbfff,.43,0x7290bf,.88,0x223455,0,1,1],
   [285,105,-17,0x9dbfff,.31,0x7896ce,.88,0x35476e,0,1,.98],
   [330,95,-7,0xffaa91,.06,0xabc4ff,1.12,0x90879e,.5,.9,.54],
   [360,90,0,0xff934c,1.21,0xffd6cf,.99,0xf7b6a2,.94,.53,.07],
   [389,86,7,0xffb16b,2.97,0xffeee4,1.24,0xffdcbd,.87,.06,0],
   [450,76,19,0xffd7a7,3.58,0xe3edff,1.67,0xe2d8cd,.26,0,0],
   [570,50,39,0xfff2e7,4.36,0xdbeaff,1.64,0xc8d8ea,0,0,0],
   [720,0,58,0xfff9f1,4.46,0xd3e6ff,1.53,0xc4d5e8,0,0,0],
   [900,-49,36.13,0xfff2e8,4.65,0xcde1ff,1.51,0xc7d6e3,0,0,0],
   [974,-66,23,0xffd9a8,4.5,0xf8ecde,1.28,0xe7cdb5,.26,0,0],
   [1020,-77,14.9,0xffb471,4.2,0xe5e4ff,1.19,0xf6be93,.68,0,0],
   [1056,-83,8.4,0xff9e52,4.04,0xe6ddfc,1.05,0xffb182,.98,.18,0],
   [1077,-87,3.4,0xff8236,2.98,0xffd6e4,.99,0xf69979,1,.46,.03],
   [1088,-89,0,0xff7445,1.42,0xffccd6,.85,0xe28f80,1,.66,.13],
   [1108,-94,-5,0xffa1a2,.12,0xdbc9ff,1.04,0xb5808b,.81,.89,.35],
   [1136,-100,-11,0x91bcf3,.23,0xaac4ff,1.08,0x686a91,.26,1,.76],
   [1170,-106,-18,0x98bdfa,.35,0x87a6dd,.95,0x334b72,0,1,.95],
   [1240,-128,-32,0x9dbfff,.43,0x7290bf,.88,0x223455,0,1,1],
   [1440,-180,-50,0x9dbfff,.43,0x7290bf,.88,0x223455,0,1,1]
 ];
 Object.assign(mats,{orbit,ambience});
 let frameIndex=0,minute=-1,lastView=null;
 // Keep the panorama fixed as time passes. Isolate the actual clouds by their
 // neutral colour and use a separate height gradient for the illuminated underside.
 const horizon=`
 uniform vec3 orbit;
 uniform vec4 ambience;
 uniform sampler2D usky;
 vec3 panorama(vec3 ray){
   vec2 uv=vec2(atan(ray.z,ray.x)*.15915494+.209,.5+asin(clamp(ray.y,-1.,1.))*.31830989);
   return texture2D(usky,uv,-8.).rgb;
 }
 vec3 skyBounce(vec3 ray){
   vec3 p=panorama(ray);
   float h=clamp(ray.y,0.,1.);
   float d=max(dot(ray,orbit),0.);
   float gold=ambience.x,night=ambience.y;
   float rim=pow(d,7.);
   vec3 sunSpot=vec3(1.,.62,.24)*gold*(.29*rim+1.14*pow(d,177.));
   vec3 sky=mix(p*1.17,vec3(.46,.164,.16)*exp(-h*4.)+vec3(.087,.093,.207)+p*.084,gold);
   sky+=sunSpot;
   return mix(sky,vec3(.013,.024,.06)+p*.037,night);
 }`;
 const skyMaterial=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{orbit,ambience,usky:mats.usky},
 vertexShader:`
   varying vec3 dir;
   void main(){
     dir=mat3(modelMatrix)*position;
     gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
   }`,
 fragmentShader:horizon+`
   varying vec3 dir;
   float star(vec2 p){
     vec2 a=floor(p);
     float k=fract(sin(dot(a,vec2(52.77,47.31)))*28614.127);
     return smoothstep(.993,1.,k)*(1.-smoothstep(.02,.172,length(fract(p)-.5)));
   }
   void main(){
     vec3 w=normalize(dir);
     vec3 src=panorama(w);
     float h=max(0.,w.y);
     float a=max(dot(w,orbit),0.);
     float rim=pow(a,6.);
     float warm=ambience.x,night=ambience.y;
     float clouds=smoothstep(.42,.92,src.r/(src.b+.004));
     float fleck=clamp(dot(src,vec3(.32,.47,.21)),0.,1.);
     vec3 top=mix(vec3(.084,.113,.263),vec3(.105,.167,.316),rim);
     vec3 sky=mix(vec3(.884,.289,.177),vec3(.322,.192,.326),smoothstep(.02,.29,h));
     sky=mix(sky,top,smoothstep(.14,.57,h));
     sky+=vec3(.48,.196,.041)*rim*exp(-2.*h);
     vec3 edge=mix(vec3(1.12,.445,.223),vec3(.4,.174,.263),smoothstep(.10,.56,h));
     vec3 shade=mix(vec3(.268,.13,.19),vec3(.12,.109,.214),smoothstep(.05,.55,h));
     vec3 cloud=mix(shade,edge,smoothstep(.25,.96,fleck));
     cloud+=vec3(.54,.218,.055)*rim*pow(fleck,2.);
     sky=mix(sky,cloud,clouds*.92);
     sky+=vec3(.63,.253,.034)*pow(a,31.);
     vec3 c=mix(src*1.17,sky,warm);
     vec3 dark=mix(vec3(.043,.075,.146),vec3(.002,.006,.026),smoothstep(0.,.52,h))+src*.021;
     dark+=vec3(.76,.84,1.)*star(w.xz/(h+.99)*362.)*smoothstep(.15,.58,h)*(1.-clouds);
     c=mix(c,dark,night);
     // A soft aureole, a small resolved solar disk and a feathered horizon.
     float sep=length(w-orbit);
     float disk=1.-smoothstep(.014,.0164,sep);
     float arc=(1.-smoothstep(.38,.97,clouds)*.53);
     c+=vec3(1.,.67,.26)*(.08+.26*warm)*exp(-sep*21.)*ambience.z;
     c=mix(c,vec3(1.46,1.22,.83),disk*arc*ambience.z);
     c=mix(c,vec3(.26,.18,.22)*(1.-night*.81),smoothstep(.031,.24,-w.y));
     gl_FragColor=vec4(c,1.);
     #include <colorspace_fragment>
   }`});
 site.material.dispose();site.material=skyMaterial;site.rotation.y=0;
 function setMinute(now,view=null){
   now=T.MathUtils.clamp(Math.round(now),0,1440);
   if(minute===now&&view===lastView)return;
   minute=now;lastView=view;
   let k=0;while(k<keys.length-2&&now>keys[k+1][0])k++;
   const l=keys[k],r=keys[k+1],u=(now-l[0])/(r[0]-l[0]);
   const mix=i=>l[i]+u*(r[i]-l[i]);
   const paint=(dst,i)=>dst.set(l[i]).lerp(new T.Color(r[i]),u);
   const az=mix(1)*Math.PI/180,el=mix(2)*Math.PI/180;
   orbit.value.set(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el));
   const glow=mix(8),night=mix(10),sunUp=T.MathUtils.smoothstep(mix(2),-3.,1.1);
   ambience.value.set(glow,night,sunUp,0);
   // Keep the projected human silhouette finite below the horizon.
   const moon=1-T.MathUtils.smoothstep(mix(2),-14,-3);
   angle.copy(orbit.value);angle.y=Math.max(.087,angle.y);
   angle.lerp(new V(.51,.73,-.39),moon).normalize();
   paint(sun.color,3);sun.intensity=mix(4);paint(skyLight.color,5);skyLight.intensity=mix(6);
   skyLight.groundColor.set(0x9799aa).lerp(new T.Color(0xa58188),glow*.52).lerp(new T.Color(0x565879),night);
   if(view&&Math.abs(now-900)<30){
     const west=view==='spire',weight=1-Math.abs(now-900)/30;
     angle.lerp(west?new V(-.610573,.587785,.530763):new V(-.52372,.45399,.720839),weight).normalize();
     sun.intensity+=weight*(west?1.23:1.5);skyLight.intensity-=weight*(west?.08:.13);
   }
   const foliage=new T.Color(0xffffff).lerp(new T.Color(0xbc876c),glow).lerp(new T.Color(0x39445f),night);
   for(const m of treeCards)m.color.copy(foliage);
   lampMix.value=mix(9);paint(scene.fog.color,7);shadowOrigin.x=99999
 }
 function hour(i,view){setMinute([900,1056,430][i%3],view)}
 function resize(){
   let w=innerWidth,h=innerHeight;
   renderer.setPixelRatio(Math.min(devicePixelRatio*scale,quiet?1:1.5,Math.sqrt(((quiet?920000:2000000)*scale*scale)/w/h)));
   renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()
 }
 // Fine mode: contact shadows from the local depth buffer. Screen footprint stays
 // bounded as the camera approaches the ground, with no temporal grain or ghosting.
 const size=new T.Vector2(),depth=new T.DepthTexture(1,1,T.UnsignedIntType);
 const beauty=new T.WebGLRenderTarget(1,1,{depthTexture:depth,samples:Math.min(4,renderer.capabilities.maxSamples),colorSpace:T.SRGBColorSpace});
 const passCam=new T.OrthographicCamera(-1,1,1,-1,0,1),pass=new T.Scene();
 const uniforms={
   picture:{value:beauty.texture},zMap:{value:depth},sz:{value:size},invP:{value:camera.projectionMatrixInverse},
   sunV:{value:new V()},warmth:{value:0},outside:{value:1}
 };
 const film=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms,
 vertexShader:`
 varying vec2 u;
 void main(){u=uv; gl_Position=vec4(position.xy,0.,1.);}`,
 fragmentShader:`
 uniform sampler2D picture,zMap;
 uniform mat4 invP;
 uniform vec2 sz;
 uniform float warmth,outside;
 uniform vec3 sunV;
 varying vec2 u;
 vec3 camPoint(vec2 uv){
   float d=texture2D(zMap,uv).x;
   vec4 h=invP*vec4(uv*2.-1.,d*2.-1.,1.);
   return h.xyz/h.w;
 }
 vec3 slope(vec2 du,vec3 p){
   vec3 a=camPoint(u+du)-p,b=p-camPoint(u-du);
   return abs(a.z)<abs(b.z)?a:b;
 }
 float occlusion(vec3 p){
   vec2 px=1./sz;
   vec3 n=normalize(cross(slope(vec2(px.x,0.),p),slope(vec2(0.,px.y),p)));
   float metres=max(.00025,-p.z*2.*invP[1][1]*px.y);
   float radius=clamp(.54-.036*p.z,.55,2.7);
   float span=clamp(radius/metres,3.,48.);
   float a=6.283185*fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
   vec2 dir=vec2(cos(a),sin(a));
   float o=0.;
   for(int k=0;k<16;k++){
     float t=(float(k)+.5)*.0625;
     vec2 uv=u+round(dir*(1.5+span*t*t))*px;
     vec3 delta=camPoint(uv)-p;
     float d2=max(dot(delta,delta),.0000001);
     float cosine=(dot(n,delta)-(.002+.24*metres))*inversesqrt(d2);
     o+=max(cosine-.055,0.)*max(1.-d2/(radius*radius),0.);
     dir=mat2(-.737369,.67549,-.67549,-.737369)*dir;
   }
   return min(.52,.128*o)*(1.-smoothstep(42.,134.,-p.z));
 }
 void main(){
   vec3 c=texture2D(picture,u).rgb;
   vec3 p=camPoint(u);
   if(p.z> -134.)c*=1.-occlusion(p)*vec3(.98,.96,.91);
   // Gentle shoulder, soft daylight contrast and a warm scattering lobe in the sunset sky.
   c=max((c-.185)*1.053+.185,0.);
   c=mix(c,vec3(dot(c,vec3(.2126,.7152,.0722))),.041);
   if(outside>.5){
      float a=clamp(dot(normalize(p),sunV),0.,1.);
      float haze=smoothstep(7.,160.,-p.z);
      float diskHaze=(.024+.104*warmth)*(pow(a,17.)*.53+pow(a,220.));
      c+=vec3(1.,.536,.195)*diskHaze*(.075+.925*haze);
   }
   vec2 v=u-.5;
   c*=1.-.23*dot(v,v);
   gl_FragColor=vec4(c,1.);
   #include <colorspace_fragment>
 }`});
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),film);quad.frustumCulled=false;pass.add(quad);
 function compose(world,quick=false){
   if(quiet||quick){renderer.render(world,camera);return}
   renderer.getDrawingBufferSize(size);
   beauty.setSize(size.x,size.y);
   uniforms.outside.value=world===scene?1:0;
   uniforms.warmth.value=ambience.value.x;
   camera.updateMatrixWorld();
   uniforms.sunV.value.copy(orbit.value).transformDirection(camera.matrixWorldInverse);
   renderer.setRenderTarget(beauty);
   renderer.render(world,camera);
   renderer.setRenderTarget(null);renderer.render(pass,passCam);
 }

 function draw(t,dt,take=''){
    const quick=take==='live';
    frameIndex++;time.value=t;
    const pos=camera.position,h=pos.y,flight=h>34;
    site.position.copy(pos);scene.fog.density=(.00157+.00098*ambience.value.x+.00064*ambience.value.y)/(1+Math.max(0,h-8)*.009);
    const radius=flight?375:quiet?75:101;
    const center=flight?new V(0,0,-145):take?new V(12.8,0,115.5):new V(pos.x,0,pos.z);
    if(sh.camera.right!==radius||shadowOrigin.distanceTo(center)>37){
       shadowOrigin.copy(center);sun.target.position.copy(center);
       sun.position.copy(center).addScaledVector(angle,845);
       sh.camera.left=sh.camera.bottom=-radius;sh.camera.top=sh.camera.right=radius;
       sh.camera.updateProjectionMatrix();sh.bias=-.000032;sh.normalBias=flight?.32:.062;
       renderer.shadowMap.needsUpdate=true;
    }
    // The approach never enters the campus. Retain its distant tree cards throughout.
    grove(camera,t,dt,quiet||!!take);movePeople(t);
    for(let ob of sceneMeshes){
       let {bounds,sizes,grp,detail}=ob.userData;
       let d=bounds.distanceToPoint(pos)*(quiet?1.6:1);
       let lev=d<50?0:d<125?1:d<246?2:3;
       if(flight&&!quick)lev=Math.min(lev,2);
       if(quick&&d>160)lev=3;
       if(detail)lev=0;
       if(!flight&&d>128&&(grp==='50'||grp==='60'))lev=3;
       if(grp==='32'&&d<88)lev=0;
       if(grp==='70'&&!flight&&quiet&&d>570&&ob.name.indexOf('远山')<0){ob.visible=false;continue}
       if(grp==='体育'&&d<178)lev=Math.min(1,lev);
       if(grp==='70' && !ob.name.includes('居民楼')&&!ob.name.includes('街坊'))lev=0;
       if(grp==='60'&&(d>160||flight)){ob.visible=false;continue}
       if(grp==='60')lev=0;
       if(quiet&&d>185&&grp!=='70'&&grp!=='11'&&grp!=='体育')lev=3;
       if(ob.name==='升旗台 · 旗面'||ob.name==='五星花坛 · 旗台')lev=0;
       ob.visible=true;ob.geometry.setDrawRange(0,sizes[lev]);
    }
    for(const m of moving){m.position.y=m.name.includes('舟')?.033*Math.sin(t*1.9):.18+.38*Math.abs(Math.sin(t*2));m.updateMatrix();}
    if(!quiet&&!take&&h<19){
       camera.updateMatrixWorld();
       mirrorFrustum.setFromProjectionMatrix(pv.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
    }
    for(let j=0;j<mirrors.length;j++)mirrors[j].visible=!quiet&&!take&&h<19&&(j===0?Math.hypot(pos.x,pos.z)<56:j===1?pos.x>143&&pos.z<115&&pos.z>-116:mirrors[j].userData.bounds.distanceToPoint(pos)<4.3)&&mirrorFrustum.intersectsBox(mirrors[j].userData.bounds);
    if(fountain.visible){
      for(let j=0;j<jets;j++){
        let s=(j*.921712+t*.64)%1,a=j%20*Math.PI*.1,inner=j%2===0,r=1-s*.45;
        jetPts[3*j]=Math.cos(a)*(inner?9:17.18)*r;jetPts[3*j+2]=Math.sin(a)*(inner?6.5:10.5)*r;
        jetPts[3*j+1]=.5+s*(1-s)*(13.4+Math.sin(t*2+j%20)*4);
      }jetGeo.attributes.position.needsUpdate=true;
    }
    compose(scene,quick)
 }
 hour(0);resize();report(94,'校准视线');
 return {scene,camera,renderer,sunAngle:angle,daylight:ambience.value,resize,draw,compose,hour,setMinute,flower,fountain,beacons,
 castAt(bitmap,x,z,alt,size){
   if(!bitmap){mats.uWalker.value.set(1e4,1e4,0,1);return}
   mats.uBodyMap.value=bitmap;mats.uWalker.value.set(x,z,alt,size)
 },
 hook(q){if(q)mats.offHook.value.set(q.x,q.y,q.sign);else mats.offHook.value.set(10000,10000,1)},quality(v){quiet=v;scale=1;resize();shadowOrigin.x=99999},density(v){if(scale!==v){scale=v;resize()}}}
};

