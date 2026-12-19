/* Interior vignettes. Furniture and dimensions are illustrative, not measured floor plans. */
window.makeInterior=function(type,title,daylight=new THREE.Vector4()){
 if(type==='cafe')return makeDining(title,daylight);
 const T=THREE,s=new T.Scene(),V=T.Vector3, cache={},obs=[],panels=[],objects=[];
 const hall=type==='hall',gallery=type==='gallery',reading=type==='read',music=type==='piano',cls=type==='class';
 const W=hall?18:gallery?13:10,L=hall?23:gallery?18:13,H=hall?7:3.95;
 const x=W/2,d=L/2;
 const doors=cls?[-5.25,4.56]:[];
 function exitAt(a,b){
   // Only the last step beside the leaf should override the lesson controls.
   const k=doors.findIndex(y=>a>x-1.16 && Math.abs(y-b)<.72);
   return k===0?'后门':k===1?'前门':''
 }
 s.background=new T.Color(0xd2e4e6);s.add(new T.HemisphereLight(hall?0xffe6d5:0xeef7ff,hall?0xa28376:0xcbb8a2,hall?1.67:2.18));
 const ambient=new T.DirectionalLight(0xffefd2,hall?.92:1.12);ambient.position.set(-7,8,-2);s.add(ambient);
 if(!hall){
   ambient.color.lerp(new T.Color(0xffa869),daylight.x).lerp(new T.Color(0xc7dcff),daylight.y);
   ambient.intensity*=1-.47*daylight.y
 }
 // One shared light field: soft pools under the ceiling fixtures and a projected window lattice.
 const roomBounds={value:new V(x,H,d)};
 const lumber=new Set([0xa86740,0xc28b59,0xae713d,0x925737,0xc49061,0x8c6842,0xcf9962,0x693b28]);
 const spines=new Set([0x933f3b,0x397061,0xffe9c1,0x35617c,0xeab059]);
 function roomFinish(m,kind=0){
   m.onBeforeCompile=g=>{
     g.uniforms.roomBounds=roomBounds;
     g.uniforms.finishKind={value:kind};
     g.uniforms.skylight={value:daylight};
     g.uniforms.sunlitRoom={value:hall?0:cls?2:1};
     g.vertexShader='varying vec3 localP,roomP;\n'+g.vertexShader.replace('#include <begin_vertex>',[
      '#include <begin_vertex>','localP=position;','vec4 seat=vec4(position,1.);',
      '#ifdef USE_INSTANCING','seat=instanceMatrix*seat;','#endif','roomP=(modelMatrix*seat).xyz;'
     ].join('\n'));
     g.fragmentShader=[
      'varying vec3 localP,roomP; uniform vec3 roomBounds; uniform float finishKind,sunlitRoom;uniform vec4 skylight;',
      'float dust(vec2 a){vec3 f=fract(a.xyx*.1031);f+=dot(f,f.yzx+33.33);return fract((f.x+f.y)*f.z);}',
      'float fleck(vec2 p){vec2 f=fract(p);vec2 q=floor(p);f=f*f*(3.-2.*f);return mix(mix(dust(q),dust(q+vec2(1.,0.)),f.x),mix(dust(q+vec2(0.,1.)),dust(q+vec2(1.)),f.x),f.y);}',
      g.fragmentShader.replace('#include <opaque_fragment>',[
       'vec3 P=roomP; vec3 R=roomBounds;',
       'vec3 n=abs(normalize(cross(dFdx(P),dFdy(P))));',
       'vec2 face=n.y>.65 ? P.xz : vec2(n.x>.68?P.z:P.x,P.y);',
       'float dx=R.x+P.x, dz=R.z-P.z, high=R.y-P.y;',
       'vec3 shade=mix(vec3(.68,.69,.72),vec3(1.),smoothstep(.02,.77,P.y));',
       'if(n.y>.7 && P.y<.02) shade=vec3(1.);',
       'float edge=n.y>.62?min(R.x-abs(P.x),R.z-abs(P.z)):min(n.x>.6?R.z-abs(P.z):R.x-abs(P.x),min(P.y,high));',
       'shade*=mix(.69,1.,smoothstep(.09,.66,edge));',
       'if(finishKind==1.){',
       'vec2 v=face*vec2(3.2,45.);float tilt=fleck(v*vec2(.65,.128));',
       'float fibre=fleck(v*vec2(1.4,4.)+tilt*6.);float grain=sin(v.y*4.3+tilt*19.+fibre*1.43);',
       'shade*=.835+.208*fibre+.075*grain+.164*tilt;',
       'vec3 k=abs(localP);float bevel=max(min(k.x,k.z),max(min(k.x,k.y),min(k.y,k.z)));',
       'shade*=1.+.14*smoothstep(.482,.5,bevel);',
       '}else if(finishKind==5.){',
       'vec2 v=face*vec2(55.,2.7);float twist=fleck(v*.18);',
       'float fiber=fleck(v+vec2(twist*4.,.0));',
       'shade*=.74+.21*fiber+.19*twist+.145*fleck(v*5.);',
       'outgoingLight+=vec3(.05,.031,.016)*pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);',
       '}else if(finishKind==2.){',
       'float band=abs(localP.y);shade*=mix(.65,1.,smoothstep(.005,.065,.5-band));',
       'if(n.x>.6 && (abs(band-.34)<.011 || abs(localP.y+.224)<.033))outgoingLight=mix(outgoingLight,vec3(.75,.568,.31),.66);',
       '}else if(finishKind==3.){',
       'float stitch=n.y>.67?min(.5-abs(localP.x),.5-abs(localP.z)):min(.5-abs(localP.x),.5-abs(localP.y));',
       'shade*=.78+.28*smoothstep(.015,.146,stitch)+.1*dust(floor(face*286.));',
       '}else if(finishKind==4.){',
       'shade*=.957+.074*fleck(face*78.)+.054*fleck(face*5.);',
       'if(n.y>.62 && high<.21){',
       'vec2 lamp=mod(vec2(dx-1.3,dz-1.9)+vec2(1.2,1.5),vec2(2.4,3.))-vec2(1.2,1.5);',
       'outgoingLight+=vec3(.226,.21,.182)*mix(.25,1.,sunlitRoom)*exp(-dot(lamp*vec2(2.2,1.12),lamp*vec2(2.2,1.12)));',
       'vec2 grid=abs(fract(face/.61)-.5);if(sunlitRoom<1.5)shade*=1.-.135*smoothstep(.49,.5,max(grid.x,grid.y));',
       '}else if(sunlitRoom<.5){shade*=.82+.17*smoothstep(.01,.06,abs(fract(face.x/.74)-.5));}',
       '}',
       'if(sunlitRoom>.5){',
       'float u=dz-mix(.44,.208,skylight.x)*dx-.26; float v=P.y+mix(.542,.236,skylight.x)*dx;',
       'float wu=mod(u,3.18);float pane=min(wu-.216,2.963-wu);',
       'float frame=min(min(pane,min(v-1.08,3.09-v)),min(abs(v-2.63)-.032,abs(fract((wu-.216)/.686+.5)-.5)*.686-.035));',
       'float beam=smoothstep(-.084,.084,frame)*step(0.,u)*step(u,3.18*floor(2.*R.z/3.15));',
       'shade*=vec3(.92,.947,.98)+vec3(.34,.41,.51)*exp(-dx*.53);',
       'shade+=mix(vec3(.46,.332,.225),vec3(.94,.412,.116),skylight.x)*(1.-skylight.y)*beam*(.36+.64*n.y)*(sunlitRoom>1.5?.34:1.);if(sunlitRoom>1.5)shade*=vec3(1.09,1.029,.946);',
       '}else{shade*=.84+.22*exp(-.25*(P.z+R.z-1.)*(P.z+R.z-1.));}',
       'outgoingLight*=shade;',
       '#include <opaque_fragment>'
      ].join('\n'))
     ].join('\n');
   };
   return m;
 }
 const solid=(m)=> typeof m==='object'?m:cache[m]||(cache[m]=roomFinish(
   new T.MeshLambertMaterial({color:m}),lumber.has(m)?1:spines.has(m)?2:[0xab3630,0x982226,0x924037].includes(m)?3:[0xf1ede4,0x8e4832,0x85422c,0x522e27,0xaab8ae,0xd5ccae].includes(m)?4:0));
 const unit=new T.BoxGeometry(),round=new T.CylinderGeometry(1,1,1,12);
 function box(a,b,z,w,l,h,m,stop=false,r=0,geo=unit){
   const t=new T.Mesh(geo,solid(m));t.position.set(a,z,-b);t.scale.set(w,h,l);t.rotation.y=r;s.add(t);
   if(stop)obs.push([a,b,w*.5+.225,l*.5+.225]);
   return t
 }
 function canvasMat(w,h,draw){
   const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);
   const m=new T.CanvasTexture(c);m.colorSpace=T.SRGBColorSpace;m.anisotropy=4;
   return new T.MeshBasicMaterial({map:m})
 }
 function sign(txt,bg,color,spacing=1){
   return canvasMat(1024,256,(g,w,h)=>{g.fillStyle=bg;g.fillRect(0,0,w,h);g.fillStyle=color;g.textAlign='center';g.textBaseline='middle';g.font='bold '+Math.min(147,Math.floor(840/txt.length*spacing))+'px SimSun';g.fillText(txt,w/2,h/2+3)})
 }
 function photo(n){let tex=new T.TextureLoader().load(IMGS['a'+n]);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;return new T.MeshBasicMaterial({map:tex})}
 const paint=canvasMat(1024,1024,(g,w,h)=>{
   if(cls){
     let seed=731;const r=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
     g.fillStyle='#958979';g.fillRect(0,0,w,h);
     for(let tone of ['#bfb2a2','#7b7162','#c8c1b4','#50493d','#eee5d8','#a49c8c']){
       g.fillStyle=tone;
       for(let n=0;n<13573;n++){let s=.8+r()*5;
         g.fillRect(r()*w,r()*h,s,s*(.6+.4*r()))
       }
     }
     g.strokeStyle='#786f5d';g.lineWidth=2;g.strokeRect(0,0,w,h);
     return
   }
   for(let i=0;i<8;i++)for(let j=0;j<8;j++){let a=~~(7*Math.random());g.fillStyle='rgb('+(195+a)+','+(183+a)+','+(166+a)+')';g.fillRect(i*128,j*128,128,128);g.strokeStyle='#b4a794';g.lineWidth=1.45;g.strokeRect(i*128,j*128,128,128)}
   for(let i=0;i<30000;i++){g.fillStyle=i%2?'#fffff529':'#755f4930';g.fillRect(Math.random()*w,Math.random()*h,Math.random()*3,1)}
 });
 paint.map.wrapS=paint.map.wrapT=T.RepeatWrapping;paint.map.repeat.set(W/(cls?1.28:5.4),L/(cls?1.28:5.4));
 let wood=0xa86740,pale=0xf1ede4,metal=0x697578,moss=0x326154;
 const floorTex=roomFinish(new T.MeshLambertMaterial({map:paint.map}));
 box(0,0,-.06,W,L,.12,hall?0x924037:floorTex);box(0,0,H,W,L,.15,hall?0x522e27:pale);
 for(let sign of [-1,1]){
   const side=(start,end)=>{
     const b=(start+end)/2;
     box(sign*x,b,H/2,.18,end-start,H,hall?0x8e4832:pale);
     for(let a of cls?[.06]:[.45,.06])box(sign*(x-.112),b,a,.085,end-start,a===.45?.9:.12,a===.45?0xaab8ae:0x6d6861)
   };
   let start=-d;
   if(sign>0)for(let y of doors){
     side(start,y-.59);start=y+.59;
     box(x,y,(H+2.86)/2,.18,1.18,H-2.86,pale)
   }
   side(start,d);
   box(0,sign*d,H/2,W,.18,H,hall?0x85422c:pale);
   for(let a of cls?[.06]:[.45,.06])box(0,sign*(d-.112),a,W,.087,a===.45?.9:.12,a===.45?0xaab8ae:0x6d6861)
 }
 const lit=new T.MeshBasicMaterial({color:0xfff9d5});
 if(!cls)for(let a=-x+1.3;a<x-.85;a+=2.4)for(let b=-d+1.9;b<d-1.3;b+=3){
    box(a,b,H-.14,.39,1.46,.16,0x959486);box(a,b,H-.228,.31,1.39,.034,lit)
 }
 const windowMat=hall?null:photo(type==='gallery'?'09':'11');
 if(windowMat){
   windowMat.onBeforeCompile=g=>{
     g.uniforms.boundsW=roomBounds;g.uniforms.skylight={value:daylight};
     g.vertexShader='varying vec3 vRoom;\n'+g.vertexShader.replace('#include <begin_vertex>',[
      '#include <begin_vertex>','vec4 pt=vec4(position,1.);','#ifdef USE_INSTANCING',
      'pt=instanceMatrix*pt;','#endif','vRoom=(modelMatrix*pt).xyz;'
     ].join('\n'));
     g.fragmentShader='varying vec3 vRoom;uniform vec3 boundsW;uniform vec4 skylight;\n'+g.fragmentShader.replace('#include <map_fragment>',[
     'vec3 view=normalize(vRoom-cameraPosition);',
     'vec2 pane=vec2(.5-.403*vRoom.z/boundsW.z-.064*view.z,.52+.156*(vRoom.y-2.1)+.107*view.y);',
     'vec3 outside=texture2D(map,clamp(pane,.002,.998)).rgb;',
     'diffuseColor.rgb=(outside*1.52+vec3(.072,.111,.142))*mix(vec3(1.),vec3(1.12,.63,.34),skylight.x)*mix(vec3(1.),vec3(.045,.068,.14),skylight.y)+vec3(.14,.136,.114)*pow(abs(view.z),4.);'
     ].join('\n'));
   };
 }
 if(!hall&&!cls){
   for(let j=0;j<Math.floor(L/3.15);j++){
     let v=-d+1.85+j*3.18;
     box(-x+.134,v,2.08,.087,2.754,2.067,windowMat);
     box(-x+.221,v,1.02,.39,2.91,.104,0x8c7f6a);
     for(let i=0;i<5;i++)box(-x+.207,v-1.371+.686*i,2.069,.1,.067,2.153,pale);
     for(let z of [1.04,2.63,3.12])box(-x+.209,v,z,.1,2.789,.07,pale);
     for(let k=0;k<6;k++)box(-x+.289+.085*Math.cos(k*2),v-1.36-.06*k,2.014,.104,.088,2.53,k%2?0x6e968b:0xa4bfb6)
   }
 }
 if(!cls)for(let a of [-1,1]){
   const dx=x*.57*a;
   box(dx,-d+.17,1.14,1.54,.112,2.27,wood);
   for(let i of [-1,1]){box(dx+i*.38,-d+.239,1.55,.625,.027,.708,0x71969a);box(dx+i*.13,-d+.275,1.079,.05,.07,.25,0xe1cd9e)}
   box(dx,-d+.24,2.53,1.156,.06,.308,sign('出 口','#3a6752','#fffcef'))
 }
 const cross=canvasMat(128,128,(g,w,h)=>{let f=g.createRadialGradient(64,64,0,64,64,64);f.addColorStop(0,'#27180a9a');f.addColorStop(1,'#20140800');g.fillStyle=f;g.fillRect(0,0,w,h)});
 cross.transparent=true;cross.depthWrite=false;
 function contact(a,b,w,l){let m=new T.Mesh(new T.PlaneGeometry(w,l),cross);m.position.set(a,.012,-b);m.rotation.x=-Math.PI/2;s.add(m)}
 function table(a,b,w,l,chairs=1){
    box(a,b,.785,w,l,.078,0xc28b59,true);box(a,b,.662,w-.083,l-.104,.165,wood);contact(a,b-.114,w*1.9,l*2.83+.46);
    for(let k of [-1,1])for(let u of [-1,1])box(a+k*(w*.5-.074),b+u*(l*.5-.079),.335,.044,.68*.067,.65,metal);
    for(let k=0;k<chairs;k++){
      const ax=a+(k-(chairs-1)*.5)*w/chairs;
      contact(ax,b-.59,.821,.88);box(ax,b-.51,.496,.436,.389,.079,0x925737,true);box(ax,b-.72,.749,.447,.044,.382,0xae713d);
      for(let u of [-1,1]){
        box(ax+u*.168,b-.565,.236,.036,.241,.479,metal);
        box(ax+u*.168,b-.738,.638,.032,.041,.373,0x475357);
        for(let v of [.623,.798])box(ax+u*.168,b-.759,v,.012,.012,.009,0xa89f8d,false,0,round).rotation.x=Math.PI/2;
        contact(ax+u*.168,b-.57,.222,.449);
      }
      {
        const i=~~(Math.random()*4);box(ax,b,.847,.226,.281,.042,[0x366f77,0x7e3d32,0xd6b98b,0x43709a][i],false,.075*k);
        box(ax,b,.872,.219,.276,.012,pale);
        const shift=.055*Math.sin(ax*12+b*7);
        for(let q=-4;q<5;q++)box(ax,b+q*.024,.8784,.174,.0016,.0008,0x71888e);
        box(ax+shift,b+.05,.885,.146,.009,.008,0x1e373b,false,.25+shift);
        box(ax+shift+.065,b+.067,.885,.023,.011,.009,metal,false,.25+shift)
      }
    }
 }
 let screen=null,defaultSlide=null,act='',idx=0,light=new T.PointLight(0xffe6bf,hall?12:3.5,10);
 light.position.set(0,hall?4.15:2.48,-d+2.42);s.add(light);
 const deck=hall?d-4.6:d-1.4;
 if(cls){
   // Measured visually from the two front-of-room photographs. The walkable shell remains 10 x 13 m.
   act='切换课件';
   const ebony=0x27282a,bronze=0x8a7354,brass=0xd3b67e, ivory=0xf5f0dc,silver=0xb7b2a5;
   let seed=5531;
   function rnd(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}
   function disk(xx,yy,zz,r,h,m){return box(xx,yy,zz,r,r,h,m,false,0,round)}
   function art(xx,yy,zz,w,h,mat){
     const pane=new T.Mesh(new T.PlaneGeometry(w,h),mat);pane.position.set(xx,zz,-yy);s.add(pane);return pane
   }
   function panel(xx,yy,zz,w,h,fill){
     box(xx,yy,zz,w+.037,.044,h+.037,0x43392e);
     art(xx,yy-.023,zz,w,h,fill);
   }
   function line(g,txt,xx,yy,size,color,style='bold',font='Microsoft YaHei'){
     g.fillStyle=color;g.font=style+' '+size+'px "'+font+'",sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(txt,xx,yy)
   }
   // The front board faces the pupil. Both real jambs are cut out of the right wall,
   // and the unit above the wood leaf stays fixed. Reflections move with the viewer.
   const walnut=roomFinish(new T.MeshLambertMaterial({color:0x94593b}),5);
   const trim=roomFinish(new T.MeshLambertMaterial({color:0x78442d}),5);
   const glass=new T.MeshBasicMaterial({color:0x515960});
   glass.onBeforeCompile=g=>{
     g.vertexShader='varying vec3 glassAt;\n'+g.vertexShader.replace('#include <begin_vertex>',[
       '#include <begin_vertex>','vec4 pt=vec4(position,1.);','#ifdef USE_INSTANCING',
       'pt=instanceMatrix*pt;','#endif','glassAt=(modelMatrix*pt).xyz;'
     ].join('\n'));
     g.fragmentShader='varying vec3 glassAt;\n'+g.fragmentShader.replace('#include <opaque_fragment>',[
       'vec3 d=normalize(glassAt-cameraPosition);',
       'vec2 ray=d.zy / max(.08,d.x);',
       'vec2 p=glassAt.zy+ray*9.5;',
       'float hit=1.-smoothstep(.88,1.28,abs(p.y-2.12));',
       'hit*=1.-smoothstep(5.85,6.16,abs(p.x));',
       'hit*=.79+.07*cos(p.x*32.)+.14*smoothstep(.0,.1,abs(fract(p.x/3.16)-.5));',
       'vec2 light=glassAt.zy+ray*5.1;',
       'float beam=(1.-smoothstep(.06,.19,abs(light.y-3.26)))*(1.-smoothstep(.47,.95,abs(mod(light.x+1.5,3.)-1.5)));',
       'outgoingLight=vec3(.044,.046,.048)+vec3(.095,.082,.056)*hit+vec3(.098,.111,.119)*beam+vec3(.088,.095,.116)*pow(1.-abs(d.x),3.);',
       'vec2 beyond=glassAt.zy+ray*1.62;',
       'outgoingLight+=vec3(.021,.027,.028)*smoothstep(.2,2.42,beyond.y)*smoothstep(0.,.04,abs(fract(.53*beyond.x)-.5));',
       'outgoingLight+=.018*smoothstep(.98,1.03,abs(glassAt.y-1.67));',
       '#include <opaque_fragment>'
     ].join('\n'));
   };
   const knobGeo=new T.SphereGeometry(1,16,10);
   const nickel=new T.MeshPhongMaterial({color:0xbbb8ae,specular:0xf8f3e5,shininess:35});
   for(const b of doors){
     const casing=(off,z,w,h,m=walnut,a=4.971,t=.073)=>box(a,b+off,z,t,w,h,m);
     // Recessed plywood leaf; dark joints and stepped bead on the upper lite.
     for(let k of [-1,1]){
       casing(k*.553,1.43,.074,2.86,trim,4.998,.188);
       casing(k*.582,1.445,.093,2.89,walnut,4.897,.038);
       casing(k*.536,1.431,.014,2.864,trim,4.893,.02);
       casing(k*.454,1.1,.113,2.182);
       casing(k*.513,1.096,.009,2.187,0x37231e);
       casing(k*.395,1.645,.036,.778,trim,4.937,.039);
       casing(k*.484,2.519,.037,.526,walnut,4.956,.075);
       for(let z of [.22,1.05,1.93])casing(k*.518,z,.014,.081,nickel,4.928,.025);
     }
     casing(0,2.829,1.186,.071,trim,4.997,.184);
     casing(0,2.842,1.244,.094,walnut,4.897,.038);
     casing(0,2.23,1.039,.079,trim,4.992,.158);
     casing(0,2.19,1.031,.01,0x301f18,4.957,.051);
     casing(0,2.533,.941,.527,glass,4.986,.011);
     casing(0,2.111,.817,.148);
     casing(0,1.643,.794,.789,glass,4.979,.01);
     for(let z of [1.268,2.02])casing(0,z,.777,.034,trim,4.937,.038);
     casing(0,1.156,.8,.195);
     casing(0,.11,.8,.195);
     casing(0,.641,.794,.883,trim,4.981,.047);
     for(let off of [-.2,.2]){
       casing(off,.631,.367,.789,walnut,4.96,.044);
       for(let z of [.265,1.001])casing(off,z,.341,.022,trim,4.938,.016);
       for(let k of [-1,1])casing(off+.161*k,.632,.019,.721,trim,4.939,.016);
     }
     casing(0,1.048,.786,.03,trim,4.932,.024);
     casing(0,.205,.786,.03,trim,4.932,.024);
     casing(0,.006,1.026,.012,0x241816,4.961,.022);
     for(let [a,r,h] of [[4.929,.049,.015],[4.895,.018,.055]])disk(a,b-.453,.982,r,h,nickel).rotation.z=Math.PI/2;
     box(4.857,b-.453,.982,.039,.034,.034,nickel,false,0,knobGeo);
     disk(4.878,b-.453,.982,.033,.008,0x604130).rotation.z=Math.PI/2;
     contact(4.87,b,.4,1.69);
   }
   // Pair of framed school notices, pin-ups and wall switches by the front door.
   const right=(b,z,w,h,m)=>{const q=art(4.862,b,z,w,h,m);q.rotation.y=-Math.PI/2;return q};
   for(const [i,head] of ['课堂常规','班级公约'].entries()){
     const y=3.399-i*.689;
     box(4.888,y,2.223,.043,.584,.857,0x392b23);
     right(y,2.223,.549,.823,canvasMat(512,768,(g,w,h)=>{
       g.fillStyle='#fcf6e8';g.fillRect(0,0,w,h);g.fillStyle='#8d2832';g.fillRect(0,0,w,75);
       line(g,head,w/2,38,37,'#fffbef');
       const rules=i?['勤学好问，互相帮助。','维护班级荣誉，尊敬老师，团结同学。','爱护公共设施，节约用水用电。','课桌摆放整齐，及时整理个人物品。','课间文明休息，走廊内轻声慢步。','值日同学放学后检查并关好门窗。']:['预备铃响后，请准备好上课用品。','课堂上认真听讲，主动思考。','积极参与讨论，尊重他人发言。','保持端正的读写姿势，注意用眼卫生。','独立完成作业，及时整理和复习。','下课后擦净黑板，开窗通风。'];
       rules.forEach((text,j)=>{const t=114+j*105;g.fillStyle='#483a35';g.textAlign='left';g.font='bold 21px SimSun';g.fillText((j+1)+'、'+text,23,t,459);
         g.fillStyle='#686459';g.font='18px SimSun';g.fillText((i?'从身边小事做起，共同维护良好的班级环境。':'自觉遵守课堂秩序，珍惜时间，提高学习效率。'),49,t+35);
         g.fillStyle='#cebda5';g.fillRect(23,t+61,462,1.5)
       })
     }))
   }
   for(let i=0;i<4;i++){
     const yy=3.628-(i%2)*.279-.017*i,z=1.599-Math.floor(i/2)*.348;
     box(4.89,yy,z,.013,.245,.325,i===1?0xe9e4d7:0xfffdfa);
     const note=canvasMat(256,336,(g,w,h)=>{
       g.fillStyle=i===1?'#f2ecd8':'#f7f6ef';g.fillRect(0,0,w,h);
       line(g,['课程表','卫生值日安排','班级事务','本周计划'][i],128,31,19,'#585955');
       g.strokeStyle='#aaa99d';g.lineWidth=1.4;
       const cols=i===0?6:i===1?4:2;
       for(let row=0;row<9;row++)for(let j=0;j<cols;j++){
         const a=15+226/cols*j,b=54+row*28;
         g.strokeRect(a,b,226/cols,28);
         if(j===0)line(g,String(row+1),a+113/cols,b+15,12,'#645d55');
         else if(!(j>2&&row>6))line(g,[['语文','数学','英语','物理','体育','自习'],['讲台','窗台','地面','黑板','走道','门窗'],['班会','早读','课间操','午休','大扫除','晚自习'],['整理笔记','错题回顾','课外阅读','练字','体育活动','自主复习']][i][(row+j)%6],a+113/cols,b+14,12,'#635f58','normal')
       }
     });
     right(yy,z,.239,.317,note).position.x=4.883;
     box(4.88,yy,z+.161,.004,.078,.02,0xe8dfbd)
   }
   for(let j=0;j<2;j++){
     const yy=3.035-.11*j;
     box(4.893,yy,1.281,.035,.104,.112,ivory);
     box(4.871,yy,1.281,.021,.072,.073,silver).rotation.z=-.13
   }
   for(const y of [3.111,3.31,3.509]){
     box(4.83,y,3.15,.163,.19,.323,0xcac0a1);
     box(4.742,y,3.159,.031,.154,.224,0x464139);
     for(let j=0;j<4;j++)box(4.722,y,3.05+j*.013,.009,.144,.004,silver)
   }
   box(4.866,-.39,3.256,.045,8.876,.034,pale);
   // One uninterrupted, flat writing surface on the back wall. No exit signs, windows or leaves.
   const back=canvasMat(2048,582,(g,w,h)=>{
     let e=431;const r=()=>((e=Math.imul(e,1664525)+1013904223>>>0)/4294967296);
     const a=g.createLinearGradient(0,0,w,0);a.addColorStop(0,'#162c29');a.addColorStop(.6,'#213c37');a.addColorStop(.94,'#35504a');a.addColorStop(1,'#263d38');
     g.fillStyle=a;g.fillRect(0,0,w,h);
     for(let j=0;j<480;j++){
       let xx=r()*w,yy=r()*h;
       g.beginPath();g.moveTo(xx,yy);g.quadraticCurveTo(xx+52,yy+110,xx+r()*88,yy+109+r()*60);
       g.strokeStyle=j%3?'#fffadd05':'#070d0c09';g.lineWidth=11+r()*45;g.stroke()
     }
     for(let j=0;j<16700;j++){g.fillStyle=j%2?'#e9eadd20':'#07090b25';g.fillRect(r()*w,Math.sqrt(r())*h,1.12,1.25)}
     g.strokeStyle='#08151255';g.lineWidth=11;g.strokeRect(0,0,w,h)
   });
   box(0,-6.378,1.819,5.83,.061,1.672,0x49483e);
   art(0,-6.345,1.819,5.741,1.593,back).rotation.y=Math.PI;
   for(const k of [-1,1]){
     box(0,-6.337,1.819+k*.818,5.821,.035,.044,silver);
     box(k*2.892,-6.337,1.819,.043,.035,1.631,silver);
   }
   // White beam soffits, cable cover, ceiling pendants. Two black task lights above the boards.
   const diffuser=new T.MeshBasicMaterial({color:0xf6fcff});
   for(let y of [-6.18,-2.47,1.38,6.17]){
      box(0,y,y>5.8?3.786:3.702,9.88,.304,y>5.8?.212:.382,pale);
      box(0,y,3.841,9.88,.407,.089,ivory);
   }
   for(let a of [-4.838,4.838])box(a,0,3.663,.181,12.8,.425,pale);
   for(let a of [-3.22,0,3.22])for(let b of [-4.88,-1.73,.65,3.69]){
     if(a===0&&b>3)continue;
     for(let k of [-1,1]){
       disk(a,b+k*.542,3.841,.056,.051,ivory);
       disk(a,b+k*.542,3.553,.0065,.551,0x796f63)
     }
     box(a,b,3.279,.362,1.524,.043,silver);
     box(a,b,3.257,.329,1.49,.016,diffuser)
   }
   for(let a of [-1.679,1.679]){
     for(let k of [-1,1]){
       disk(a+k*.482,5.03,3.842,.044,.061,ebony);
       disk(a+k*.482,5.03,3.345,.0083,.999,ebony)
     }
     box(a,5.03,2.84,1.967,.122,.048,ebony);
     box(a,5.03,2.814,1.932,.087,.013,diffuser)
   }
   // Cream sheers. A fluted surface and broad, transmitted mullion shadows avoid opaque flat curtains.
   const veil=canvasMat(768,768,(g,w,h)=>{
     const light=g.createLinearGradient(0,0,0,h);
     for(let [k,v] of [[0,'#a28756'],[.1,'#eeddb2'],[.16,'#fff5cc'],[.206,'#ddc792'],[.23,'#fffad9'],[.63,'#fffce6'],[.776,'#f5e7ba'],[.84,'#e1c592'],[1,'#b8a16d']])light.addColorStop(k,v);
     g.fillStyle=light;g.fillRect(0,0,w,h);
     for(let i=0;i<=4;i++){
       let grad=g.createLinearGradient(i*192-21,0,i*192+21,0);
       grad.addColorStop(0,'#99723400');grad.addColorStop(.52,'#82571842');grad.addColorStop(1,'#ad6d2000');g.fillStyle=grad;g.fillRect(i*192-21,0,42,h);
     }
     for(let i=0;i<w;i++){let u=i/w*Math.PI*34;
       let a=(1-Math.cos(u+.65*Math.sin(5*u/17)))*.097+.2*(Math.abs(i/w-.5)*2)**9+.064*rnd();
       g.fillStyle='rgba(91,58,10,'+a+')';g.fillRect(i,0,1,h);
     }
     g.fillStyle='#67472244';g.fillRect(0,6,w,12);g.fillRect(0,h-17,w,6)
   });
   veil.color.lerp(new T.Color(0xffc289),daylight.x).lerp(new T.Color(0x827f80),daylight.y);
   const folds=new T.PlaneGeometry(1,1,134,10),ap=folds.attributes.position;
   for(let i=0;i<ap.count;i++){
     const u=ap.getX(i)+.5,y=ap.getY(i);
     ap.setZ(i,.036*Math.sin(u*Math.PI*34+.66*Math.sin(10*Math.PI*u))+.019*Math.sin(5*u+y));
     ap.setY(i,y+.0042*Math.cos(25*u)*(1-2*y))
   }
   box(-4.755,.09,3.394,.045,12.29,.042,0x78756f);
   for(let j=0;j<4;j++){
     let b=-4.66+j*3.18;
     box(-4.834,b,2.086,.082,2.992,2.46,windowMat);
     box(-4.784,b,.865,.314,3.086,.083,ivory);
     const cloth=new T.Mesh(folds,veil);cloth.rotation.y=Math.PI/2;
     cloth.position.set(-4.685,1.844,-b);cloth.scale.set(3.098,3.055,1);s.add(cloth);
     box(-4.753,b-1.568,1.878,.179,.118,3.76,pale)
   }
   // Low hardwood dais and front edge. The lectern blocks only its own footprint.
   box(0,5.542,.069,7.4,1.693,.138,0x773b29);
   for(let a=0;a<7;a++)box(0,4.824+a*.243,.143,7.402,.24,.027,wood);
   for(let j=0;j<28;j++)box(-3.67+j*.27,4.696,.068,.006,.005,.133,bronze);
   box(0,4.687,.139,7.44,.039,.035,0x9c6247);contact(0,4.75,9.5,.66);
   // The board and the brushed metal channels.
   const zBoard=1.952;
   box(0,6.331,zBoard,6.52,.144,1.898,0x44382a);
   function chalk(side){
     return canvasMat(640,704,(g,w,h)=>{
       let a=g.createRadialGradient(244,324,5,343,357,430);
       a.addColorStop(0,side<0?'#3c5b50':'#305046');a.addColorStop(.77,'#2b493f');a.addColorStop(1,'#162d29');
       g.fillStyle=a;g.fillRect(0,0,w,h);
       for(let i=0;i<205;i++){
         let x=w*rnd(),y=h*rnd();
         g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x-60+rnd()*110,y+120,x+50*rnd(),y+140+rnd()*123);
         g.strokeStyle=i%2?'#faf5de06':'#06140c09';g.lineWidth=5+40*rnd();g.stroke()
       }
       for(let i=0;i<4900;i++){
         g.fillStyle=i%2?'#faffed27':'#163b352c';g.fillRect(w*rnd(),h*rnd()**.55,1.5,1.5)
       }
       if(side<0){
         g.globalAlpha=.36;line(g,'学习目标',116,62,38,'#eaf6da','normal','KaiTi');
         line(g,'1.   阅读与思考',217,125,34,'#eaf6da','normal','KaiTi');g.globalAlpha=1
       }else{
         line(g,'机制心',450,80,94,'#fffde9','bold','KaiTi');
         g.globalAlpha=.73;g.translate(58,40);g.rotate(-.048);
         const eq=(t,x,z,size=37)=>line(g,t,x,z,size,'#d1e1dc','normal','KaiTi');
         eq('V = (S₁ + S₂ + √(S₁S₂)) h / 3',242,121,33);
         eq('S₁ : S₂ = a² : b²',169,184,34);
         g.strokeStyle='#c3d5cf';g.lineCap='round';g.lineWidth=3;
         function stroke(...pts){
           g.beginPath();for(let pt of pts)g.lineTo(...pt);g.stroke()
         }
         const shape=(x,y,r)=>{
           g.save();g.translate(x,y);g.scale(r,r);
           stroke([0,0],[149,-1],[209,-45],[51,-46],[0,0]);
           stroke([0,0],[43,-146],[114,-145],[149,-1]);
           stroke([43,-146],[74,-168],[146,-166],[114,-145]);
           stroke([146,-166],[209,-45]);
           g.setLineDash([7,7]);stroke([74,-168],[51,-46]);stroke([104,-155],[104,-22]);g.restore();
           eq('h',x+120*r,y-88*r,26);
         };
         shape(25,393,.934);shape(42,588,.85);
         stroke([315,545],[322,355],[458,525],[315,545],[392,457],[322,355]);eq('A',314,327,27);eq('B',294,555,27);eq('C',471,539,27);
       }
     })
   }
   for(let k of [-1,1]){
     art(k*2.317,6.224,zBoard,1.695,1.72,chalk(k));
     for(let a of [1.444,3.206]){
       box(k*a,6.213,zBoard,.069,.082,1.853,bronze);
       box(k*(a-.024),6.167,zBoard,.012,.023,1.83,brass)
     }
     box(k*1.434,6.142,1.873,.029,.043,.18,0x494037);
     for(let a of [1.083,2.809])disk(k*3.206,6.159,a,.012,.022,silver).rotation.x=Math.PI/2
   }
   for(let k of [-1,1]){
     box(0,6.218,zBoard+k*.899,6.48,.102,.084,bronze);
     box(0,6.161,zBoard+k*.923,6.478,.017,.016,brass);
   }
   box(0,6.143,.992,6.503,.191,.039,bronze);
   art(3.034,6.187,1.48,.241,.178,canvasMat(192,142,(g,w,h)=>{
     g.fillStyle='#fff8e7';g.fillRect(0,0,w,h);line(g,'30',96,75,115,'#8c2921','bold','Arial')
   }));
   box(-2.84,6.078,1.045,.183,.067,.063,0x625446);
   for(let i=0;i<6;i++)box(-2.39+.154*i,6.107,1.022,.115,.019,.02,[pale,0xefbeab,0xe4db8a][i%3],false,rnd()*.22);
   box(0,6.243,zBoard,2.877,.099,1.78,0x25282a);
   box(0,6.177,1.139,2.8,.038,.115,silver);
   for(let a=0;a<8;a++)box(1.104+a*.033,6.151,1.141,.022,.026,.016,a===7?0x548f83:0x414141);

   // Default lesson slide: our own drawing over the archive's school render.
   function lesson(){
     let ctx;
     const cover=canvasMat(1440,810,(g,w,h)=>{
       ctx=g;g.fillStyle='#e0e8f9';g.fillRect(0,0,w,h);
     });
     function redraw(image){
       let g=ctx,w=1440,h=810;
       if(image)g.drawImage(image,0,0,w,h);
       let a=g.createLinearGradient(0,0,0,h);
       a.addColorStop(0,'#f7f8ff');a.addColorStop(.34,'#f1f5ffef');a.addColorStop(.56,'#d1dbf895');a.addColorStop(.83,'#e6edffed');a.addColorStop(1,'#f9ffff');
       g.fillStyle=a;g.fillRect(0,0,w,h);
       for(let side of [0,1]){
         g.save();if(side){g.translate(w,0);g.scale(-1,1)}
         g.fillStyle=side?'#994abcef':'#59438acf';
         g.beginPath();g.moveTo(0,h-143);g.quadraticCurveTo(316,h-64,807,h);g.lineTo(0,h);g.fill();g.restore()
       }
       line(g,'百年医脉',355,154,79,'#49275f');
       line(g,'梦想启航',1094,154,79,'#49275f');
       line(g,'山东省平度第一中学   ·   生涯教育课堂',720,271,39,'#33375d');
       g.strokeStyle='#655b86';g.lineWidth=4;g.beginPath();g.arc(720,146,89,0,2*Math.PI);g.stroke();
       g.beginPath();g.arc(720,146,79,0,2*Math.PI);g.stroke();
       line(g,'一中',720,140,60,'#755187','bold','KaiTi');line(g,'PINGDU',720,189,19,'#755187');
       g.fillStyle='#703f89';g.beginPath();g.roundRect(412,621,616,61,30);g.fill();
       line(g,'平度一中    /    探索医学的世界',720,651,29,'#ffffff');
       line(g,'认识职业 · 遇见未来',720,727,26,'#473162');
       cover.map.needsUpdate=true
     }
     redraw();const im=new Image();im.onload=()=>redraw(im);im.src=IMGS.a01;
     return cover
   }
   screen=box(0,6.16,1.981,2.746,.033,1.545,lesson());screen.name='教室 · 多媒体课件';
   defaultSlide=lesson;
   // The wall motto is lettering, not a framed poster. School flag ratio 3:2.
   const redLetters=canvasMat(2560,288,(g,w,h)=>{
     for(const [j,ch] of Array.from('砺志求真感恩报国').entries()){
       const xx=j<4?118+j*246:1703+(j-4)*246;
       line(g,ch,xx+4,155,184,'#67281f99');line(g,ch,xx,149,184,'#a4222d')
     }
   });
   redLetters.transparent=true;redLetters.depthWrite=false;
   art(0,6.334,3.269,5.8,.652,redLetters);
   const flag=canvasMat(600,400,(g,w,h)=>{
     g.fillStyle='#ac1d2b';g.fillRect(0,0,w,h);g.fillStyle='#ffdf5c';
     for(const [xx,yy,r] of [[5,5,3],[10,2,1],[12,4,1],[12,7,1],[10,9,1]]){
       const a=r>1?-Math.PI/2:Math.atan2(5-yy,5-xx);
       g.beginPath();
       for(let i=0;i<10;i++){const t=a+i*Math.PI/5,l=r*(i%2?.382:1);g.lineTo((xx+l*Math.cos(t))*20,(yy+l*Math.sin(t))*20)}
       g.closePath();g.fill()
     }
   });
   box(0,6.365,3.27,.91,.025,.607,flag);
   for(let a of [-2.82,2.61,3.65])box(a,6.396,1.816,.03,.02,3.51,pale);
   box(0,6.387,3.621,9.73,.029,.035,pale);
   disk(.051,6.368,3.75,.06,.033,silver).rotation.x=Math.PI/2;
   // Square clock, wall scroll and flip-card countdown at the front.
   panel(-3.89,6.348,3.227,.58,.471,canvasMat(480,384,(g,w,h)=>{
     g.fillStyle='#f7f6ed';g.fillRect(0,0,w,h);
     g.translate(240,192);
     for(let i=0;i<60;i++){
       let a=i*Math.PI/30;
       if(i%5===0)line(g,String(i/5||12),172*Math.sin(a),142*-Math.cos(a),36,'#30322e');
       else{g.fillStyle='#686750';g.fillRect(207*Math.sin(a),174*-Math.cos(a),3,4)}
     }
     const now=new Date();g.fillStyle='#272d2c';
     for(let [n,l,t] of [[now.getMinutes()/60,119,7],[(now.getHours()+now.getMinutes()/60)/12,85,11]]){
       g.save();g.rotate(n*2*Math.PI);g.fillRect(-t*.5,-l,t,l+16);g.restore()
     }
   }));
   panel(-3.98,6.345,2.328,.73,1.067,canvasMat(528,774,(g,w,h)=>{
     let a=g.createLinearGradient(0,0,0,h);a.addColorStop(0,'#259095');a.addColorStop(.2,'#65bbd2');a.addColorStop(.87,'#fffdf4');a.addColorStop(1,'#81b7ca');
     g.fillStyle=a;g.fillRect(0,0,w,h);line(g,'一中校训',264,76,59,'white');
     ['明礼仪','知廉耻','负责任','守纪律'].forEach((v,j)=>line(g,v,264,199+j*134,69,'#194860','bold','KaiTi'))
   }));
   const scroll=canvasMat(516,730,(g,w,h)=>{
     g.fillStyle='#474437';g.fillRect(0,0,w,h);
     g.fillStyle='#777263';g.fillRect(14,11,w-28,h-22);
     for(const [i,c]of Array.from('你能行').entries())line(g,c,119,336+143*i,133,'#f5eede','bold','KaiTi');
     for(const [i,c]of Array.from('相信自己').entries())line(g,c,419,139+i*94,74,'#ece5ce','normal','KaiTi');
     g.strokeStyle='#dfd8bc';g.lineWidth=11;g.beginPath();g.moveTo(234,631);g.lineTo(387,448);g.lineTo(384,498);g.moveTo(387,448);g.lineTo(342,459);g.stroke()
   });
   art(3.998,6.376,2.139,.725,1.046,scroll);
   for(const k of [-1,1]){
     box(3.998,6.354,2.139+k*.523,.788,.028,.024,0x453c2e);
     box(3.998+k*.16,6.354,2.757,.376,.013,.009,0x67543c).rotation.z=-k*.522;
   }
   panel(3.78,6.317,2.465,.672,.316,canvasMat(632,302,(g,w,h)=>{
     g.fillStyle='#f4eee1';g.fillRect(0,0,w,h);g.fillStyle='#9f222a';g.fillRect(0,0,w,89);
     line(g,'全力以赴　逐梦青春',316,45,49,'#fff6de');
     line(g,'距离',78,146,51,'#453d38');line(g,'高考',78,235,51,'#453d38');
     for(const [j,v]of Array.from('062').entries()){
       const q=218+125*j;g.strokeStyle='#b8a98c';g.lineWidth=3;g.strokeRect(q-57,97,117,193);
       line(g,v,q,204,132,'#8e2726','bold','Arial');
     }
     line(g,'天',575,234,55,'#573d32')
   }));
   box(3.493,6.237,3.48,.332,.347,.332,0xc5c1af);
   box(3.493,6.055,3.481,.296,.023,.267,0x83867b);
   for(let i=0;i<8;i++)box(3.493,6.04,3.368+i*.031,.298,.008,.008,silver);
   box(3.361,6.261,1.397,.192,.249,.657,ebony);
   for(let j of [1.265,1.526])disk(3.361,6.128,j,.069,.017,0x171a1a).rotation.x=Math.PI/2;
   // Floor air conditioner, open cubby and thermos flasks.
   box(-4.431,5.91,1.022,.584,.616,2.039,0xdddace,true);contact(-4.43,5.91,1,1.15);
   box(-4.431,5.594,1.714,.523,.029,.423,ebony);
   for(let j=0;j<8;j++)box(-4.431,5.565,1.527+j*.052,.508,.051,.028,0xd4d0bf);
   box(-4.431,5.583,1.115,.577,.04,.073,0x363939);
   box(-4.266,5.578,1.34,.11,.028,.192,silver);
   box(-4.266,5.554,1.363,.091,.025,.066,0x487470);
   box(-3.658,6.224,.812,.847,.223,1.622,0x7a7469,true);
   for(let side of [-1,1])box(-3.658+side*.419,6.085,.814,.039,.586,1.632,0xdcd5c4);
   for(let j=0;j<=4;j++){
     let z=.054+j*.395;
     box(-3.658,6.079,z,.829,.537,.036,0xe2ddcb);
     if(j<4)for(let k=0;k<5;k++){
       let a=-3.956+k*.143+rnd()*.019,h=.166+rnd()*.146,b=5.917+.084*rnd();
       disk(a,b,z+h/2+.02,.044,h,[0x3e584a,0x958774,0x353842,0xbdbfb6,0x869caa][(j+k)%5]);
       disk(a,b,z+h+.038,.042,.04,ebony);disk(a,b,z+h-.004,.047,.011,silver)
     }
   }
   panel(-3.557,5.988,1.823,.511,.359,canvasMat(580,400,(g,w,h)=>{
     g.fillStyle='#ecd696';g.fillRect(0,0,w,h);g.strokeStyle='#a93023';g.lineWidth=17;g.strokeRect(23,23,w-46,h-46);
     line(g,'奖  状',290,110,80,'#aa241d');line(g,'先进班集体',290,223,51,'#5a4225');line(g,'山东省平度第一中学',293,307,26,'#724c2e');
   }));
   disk(-3.927,6.024,1.69,.081,.078,ebony);disk(-3.927,6.024,1.81,.028,.184,brass);
   box(-3.927,6.024,1.929,.091,.091,.149,brass,false,0,new T.CylinderGeometry(1,.44,1,12));

   // Printer and its side table, power lead and wire cover.
   box(3.997,5.779,.753,1.076,.706,.074,wood,true);
   box(3.997,5.779,.557,1.036,.646,.288,0x9d744f);
   for(let k of [-1,1])for(let t of [-1,1])box(3.997+k*.453,5.779+t*.272,.36,.076,.077,.698,wood);
   box(3.961,5.778,.963,.734,.492,.345,0xd9d2b8);
   box(3.961,5.778,1.131,.746,.527,.036,0x8a8576);
   box(3.961,5.778,1.165,.762,.54,.046,0xeee5cc);
   box(3.953,5.525,1.018,.51,.022,.096,0x252525);
   box(3.953,5.483,.974,.448,.109,.02,0x5d574d);
   box(3.953,5.469,.986,.37,.146,.012,pale);
   box(3.958,5.523,.898,.688,.024,.104,ivory);
   box(3.958,5.506,.918,.174,.013,.028,0x827b6d);
   box(4.186,5.518,1.126,.242,.079,.076,0xe5dabc);
   box(4.132,5.475,1.126,.094,.011,.044,0x313535);
   for(let i=0;i<4;i++)box(4.2+i*.027,5.474,1.126,.017,.012,.018,i===3?0x48877e:0x85847a);
   contact(3.997,5.779,1.91,1.4);
   const cord=new T.CatmullRomCurve3([new V(2.02,1,-6.13),new V(2.44,.623,-6.218),new V(3.146,.538,-6.31),new V(3.684,.794,-6.083)]);
   s.add(new T.Mesh(new T.TubeGeometry(cord,19,.007,5,false),solid(0x4f473a)));
   // Low teacher's table behind a raised lectern, with open shelving and trim.
   box(0,5.227,.55,1.252,.664,.792,wood,true);
   box(0,5.227,1.023,1.344,.734,.156,0xb78250);
   box(0,5.227,1.119,1.389,.754,.043,0xca965e);
   box(0,5.227,.223,1.32,.709,.126,0x754428);
   box(0,4.89,.606,.977,.024,.608,0x935935);
   box(0,4.867,.613,.939,.023,.553,0xbe8753);
   for(let k of [-1,1]){
      box(.555*k,4.887,.609,.051,.053,.68,0xc49061);
      box(1.053*k,5.283,.866,.81,.563,.053,wood,true);
      box(1.404*k,5.283,.5,.052,.506,.691,wood);
   }
   disk(.408,5.305,1.256,.046,.224,0x507873);disk(.408,5.305,1.374,.048,.027,silver);
   const teacher=makeTeacher(T);
   teacher.position.set(-1.94,.157,-5.28);teacher.rotation.y=.13;
   s.add(teacher);s.userData.teacher=teacher;
   obs.push([-1.94,5.28,.49,.38]);
   contact(-1.94,5.28,1.26,.87);s.children.at(-1).position.y=.16;
   window.fitDesks?.({box,contact,canvasMat,s,round,unit,obs,solid,roomFinish,title});

 }else if(music){
   box(0,d-.16,1.85,6.39,.16,2.06,0x8c6842);
   let board=canvasMat(1536,464,(g,w,h)=>{
    g.fillStyle='#183e38';g.fillRect(0,0,w,h);g.fillStyle='#fffcdb';g.font='bold 68px KaiTi,serif';g.textAlign='center';g.fillText('音乐 · 秋日练习曲',768,112);g.font='54px KaiTi';g.fillText('1   2   3   4   5   6   7',768,258);
    g.fillStyle='#e7ca92';g.font='32px KaiTi';g.fillText('Do　 Re　 Mi　 Fa　 Sol　 La　 Si',760,386);
   });
   box(0,d-.256,1.85,6.19,.042,1.9,board);
   box(0,d-.263,3.33,2.4,.12,.49,sign('漫 游 一 中','#9e3028','#ffedd0'));
   box(0,d-.302,.848,6.34,.182,.044,metal);
   box(2,d-.335,.902,.194,.088,.067,wood);
   for(let a=0;a<5;a++)box(-1.17+a*.212,d-.339,.883,.116,.023,.022,a%2?0xf2e087:0xf4efe0,false,-.05+.06*a);
   // The wall clock shows local time at the moment of entry.
   const dial=canvasMat(384,384,(g,w,h)=>{
     g.translate(192,192);g.fillStyle='#f9f7ef';g.fillRect(-192,-192,384,384);
     g.strokeStyle='#314339';g.lineWidth=10;g.beginPath();g.arc(0,0,184,0,Math.PI*2);g.stroke();
     g.fillStyle='#36433e';g.font='bold 36px Arial';g.textAlign='center';g.textBaseline='middle';
     for(let i=0;i<60;i++){
       const a=i*Math.PI/30;g.save();g.rotate(a);g.fillRect(-2,-174,i%5?2:5,i%5?7:15);g.restore();
       if(!(i%5))g.fillText(String(i/5||12),Math.sin(a)*137,-Math.cos(a)*137);
     }
     let now=new Date();
     for(let [r,l,t] of [[now.getMinutes()/60,120,6],[(now.getHours()+now.getMinutes()/60)/12,82,10]]){
        g.save();g.rotate(r*2*Math.PI);g.fillRect(-t*.5,-l,t,l+15);g.restore()
     }
     g.beginPath();g.fillStyle='#992d23';g.arc(0,0,10,0,Math.PI*2);g.fill();
   });
   let clock=new T.Mesh(new T.CircleGeometry(.248,48),dial);clock.position.set(3.89,2.78,-d+.184);s.add(clock);
   box(3.89,d-.138,2.78,.262,.262,.088,0x353e38,false,0,round).rotation.x=Math.PI/2;
   {
     box(.45,3.3,.78,2.3,.58,1.55,0x232425,true);box(.45,2.88,.93,2.3,.39,.08,0x1c1c17,true);
     for(let i=0;i<52;i++){
       box(-.61+i*.0412,2.84,.994,.039,.265,.029,0xf2f2dd);
       if(![2,6].includes(i%7))box(-.59+i*.0412,2.90,1.019,.026,.16,.022,0x202224);
     }
     for(let i=-1;i<=1;i++)for(let j=0;j<3;j++)table(i*2.78,.8-j*1.68,1.67,.59,2);act='弹奏钢琴'
   }
 }else if(hall){
   box(0,d-2.23,.34,W-.46,4.48,.66,wood,true);
   for(let k=-1;k<=1;k++)if(k)for(let j=0;j<49;j++)box(k*(4.32+j*.094),d-.718-.151*Math.sin(j),3.38,.14,.25,6.61,j%3?0x89292a:0x64171e);
   box(0,d-.6,3.47,8.72,.37,4.97,0x222324);screen=box(0,d-.84,3.47,8.4,.16,4.72,photo('01'));
   for(let i=-5;i<=5;i++)for(let j=0;j<9;j++){
      if(!i)continue;let a=i*1.36,b=d-6.12-j*1.46;
      box(a,b,.49,.98,.65,.157,0x982226,true);box(a,b-.35,.784,.99,.159,.903,0xab3630);box(a,b,.23,.64,.46,.42,0x373334);
      for(let k of [-1,1])box(a+k*.535,b,.566,.1,.617,.247,0x693b28);contact(a,b,1.8,1.56)
   }
   act='切换放影片'
 }else if(type==='book'){
   furnishBookstore({T,s,x,d,H,box,contact,sign,canvasMat,lit,obs,roomFinish});act='翻阅新书';
 }else if(reading){
   for(let k=0;k<3;k++){
     let cy=3.87-k*3.76;
     box(3.99,cy,1.36,.648,3.51,2.72,wood,true);
     for(let v=0;v<6;v++){
       box(3.743,cy,.08+v*.437,.558,3.5,.051,0xcf9962);
       for(let j=0;j<22;j++){let b=.248+Math.random()*.139;box(3.6,cy-1.605+j*.15,.116+v*.437+b/2,.193,.134,b,[0x933f3b,0x397061,0xffe9c1,0x35617c,0xeab059][(k*9+j+v*7)%5])}
     }
   }
   for(let i=0;i<4;i++)table(-1.51,3.32-2.1*i,3.32,1.05,4);
   box(0,d-.28,2.5,4.69,.113,1.05,sign('静 心 阅 读','#2e584c','#ffeac5'));act='读一张书签';
 }else{
   box(0,d-.24,2.05,5.2,.165,2.925,photo('28'));
   for(let k=0;k<5;k++){
    let y=d-2.1-3.31*k;
    box(x-.21,y,1.87,.211,2.865,1.728,wood);
    box(x-.336,y,1.878,2.72,.094,1.53,photo(['03','05','08','24','26'][k]),false,-Math.PI/2);
    contact(0,y,4.38,2.91);box(0,y,.48,2.19,1.39,.944,0xd5ccae,true);box(0,y,.97,2.13,1.33,.073,wood);box(0,y,1.027,1.711,1.06,.061,photo(['01','14','18','06','07'][k]))
   }act='翻看校园相册'
 }
 // Batch the classroom furniture, stationary props and stacks of books.
 const batches=new Map();
 for(const ob of s.children.slice()){
   if(ob===screen||!ob.isMesh||ob.userData.unique)continue;
   let g=ob.geometry;
   if(ob.material===cross){
     if(!cross.geo)cross.geo=new T.PlaneGeometry();
     ob.scale.set(g.parameters.width,g.parameters.height,1);g.dispose();g=ob.geometry=cross.geo;
   }
   const key=g.uuid+ob.material.uuid;
   if(!batches.has(key))batches.set(key,[]);
   batches.get(key).push(ob);
 }
 for(const rows of batches.values()){
   if(rows.length<2)continue;
   const set=new T.InstancedMesh(rows[0].geometry,rows[0].material,rows.length);
   rows.forEach((o,i)=>{o.updateMatrix();set.setMatrixAt(i,o.matrix);s.remove(o)});
   set.computeBoundingSphere();s.add(set);
 }
 const album=cls?['','01','03','04','06','07','08','14','18','24','28']:['01','04','06','07','09','14','18','24','28'];
 let prevent=(a,b)=>Math.abs(a)>x-.54||Math.abs(b)>d-.54||obs.some(([u,v,w,l])=>Math.abs(a-u)<w&&Math.abs(b-v)<l);
 function move(a,b,dx,dy){let n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.107));for(let i=0;i<n;i++){if(!prevent(a+dx/n,b))a+=dx/n;if(!prevent(a,b+dy/n))b+=dy/n}return [a,b]}
 return {scene:s,act,type,move,exitAt,free:(a,b)=>!prevent(a,b),ceiling:H,yaw:0,x:gallery?-2.34:hall||cls?0:music?-1.425:1.05,y:cls?-5.2:-d+1.04,
 next(){idx=(idx+1)%album.length;if(screen){screen.material.map.dispose();screen.material.dispose();screen.material=cls&&idx===0?defaultSlide():photo(album[idx])}return IMGS['a'+(album[idx]||'01')]},
 close(){const assets=new Set();s.traverse(o=>{if(o.material){if(o.isInstancedMesh)o.dispose();assets.add(o.material.map);assets.add(o.material);assets.add(o.geometry)}});assets.forEach(res=>res?.dispose());s.clear()}}
};

