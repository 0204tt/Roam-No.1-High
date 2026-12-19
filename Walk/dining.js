/* One free-roam interior, joint at y=d. As elsewhere, x=east, y=north; THREE uses (x,height,-y). */
window.makeDining=function(title,daylight=new THREE.Vector4()){ 
 const T=THREE,pi=Math.PI,s=new T.Scene(),obs=[];
 const H=4.65,d=13.5,offset=13.18,west=title.includes('西餐厅');
 const east=12+offset,nDoor=14.99,wDoor=-11.9;
 s.background=new T.Color(0xd2e4e6);
 s.add(new T.HemisphereLight(0xeef7ff,0xd4d6de,2.79));
 const sun=new T.DirectionalLight(0xffefd2,.75);sun.position.set(-7,8,-2);s.add(sun);
 sun.color.lerp(new T.Color(0xffb67a),daylight.x).lerp(new T.Color(0xb3c8fa),daylight.y);
 sun.intensity*=1-.51*daylight.y;
 // Shared, continuous light across the join. Tile phase and flecks use world coordinates.
 function roomFinish(m){
   m.onBeforeCompile=g=>{
     g.uniforms.skylight={value:daylight};
     g.vertexShader='varying vec3 roomP;\n'+g.vertexShader.replace('#include <begin_vertex>',[
       '#include <begin_vertex>','vec4 seat=vec4(position,1.);',
       '#ifdef USE_INSTANCING','seat=instanceMatrix*seat;','#endif','roomP=(modelMatrix*seat).xyz;'
     ].join('\n'));
     g.fragmentShader=[
       'varying vec3 roomP;uniform vec4 skylight;',
       'float dust(vec2 a){vec3 f=fract(a.xyx*.1031);f+=dot(f,f.yzx+33.33);return fract((f.x+f.y)*f.z);}',
       'float fleck(vec2 p){vec2 f=fract(p),q=floor(p);f=f*f*(3.-2.*f);return mix(mix(dust(q),dust(q+vec2(1.,0.)),f.x),mix(dust(q+vec2(0.,1.)),dust(q+vec2(1.)),f.x),f.y);}',
       g.fragmentShader.replace('#include <opaque_fragment>',[
        'vec3 P=roomP;vec3 n=abs(normalize(cross(dFdx(P),dFdy(P))));',
        'vec2 face=n.y>.65 ? P.xz : vec2(n.x>.68?P.z:P.x,P.y);',
        'float dx=P.x+12., dz=13.5-P.z;',
        'vec3 shade=mix(vec3(.63,.64,.68),vec3(1.),smoothstep(.02,.85,P.y));',
        'if(n.y>.7 && P.y<.012){',
        'vec2 tile=face/.69,dist=abs(fract(tile+.5)-.5);',
        'float gap=min(dist.x,dist.y);float aa=max(.001,fwidth(gap));',
        'shade=vec3(.91+.048*dust(floor(tile))+.116*fleck(face*193.));',
        'shade*=mix(1.-min(.25,.0018/aa),1.,smoothstep(.0,.003+aa,gap));',
        'vec3 ray=normalize(P-cameraPosition);',
        'vec2 glint=face-ray.xz*4.15/min(ray.y,-.03);',
        'glint=mod(glint+vec2(.16,3.08),vec2(3.295,6.16))-vec2(1.648,3.08);',
        'outgoingLight+=vec3(.107,.112,.123)*exp(-dot(glint*vec2(1.69,.77),glint*vec2(1.69,.77)));',
        '}else if(P.y>4.54){',
        'vec2 lamp=mod(face+vec2(.16,3.08),vec2(3.295,6.16))-vec2(1.648,3.08);',
        'outgoingLight+=vec3(.21,.215,.22)*exp(-dot(lamp*vec2(2.2,1.12),lamp*vec2(2.2,1.12)));',
        '}',
        'float wu=mod(dz-.34*dx,3.375);float v=P.y+.58*dx;',
        'float frame=min(min(wu-.25,3.125-wu),min(min(v-1.08,3.09-v),min(abs(v-2.63)-.03,abs(fract((wu-.25)/.719+.5)-.5)*.719-.032)));',
        'shade*=vec3(.93,.946,.982)+vec3(.34,.41,.51)*exp(-dx*.53);',
        'shade+=mix(vec3(.37,.313,.225),vec3(.617,.318,.123),skylight.x)*(1.-skylight.y)*smoothstep(-.1,.1,frame)*(.36+.64*n.y);',
        'outgoingLight*=shade;','#include <opaque_fragment>'
       ].join('\n'))
     ].join('\n');
   };
   m.customProgramCacheKey=()=>'dining-interior-v6';
   return m
 }
 const unit=new T.BoxGeometry(),round=new T.CylinderGeometry(1,1,1,12),plane=new T.PlaneGeometry();
 const paint=roomFinish(new T.MeshLambertMaterial()),groups=new Map();
 // Use compact transient transforms; no scene objects per stool leg or item of food.
 function box(a,b,z,w,l,h,m,stop=false,r=0,geo=unit){
   const mat=typeof m==='number'?paint:m,key=mat.id+':'+geo.id;
   if(!groups.has(key))groups.set(key,{geo,mat,rows:[]});
   const part={a,b,z,w,l,h,m,r,rotation:{}};groups.get(key).rows.push(part);
   if(stop)obs.push([a,b,w*.5+.225,l*.5+.225]);
   return part
 }
 function canvasMat(w,h,draw){
   const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);
   const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;
   return new T.MeshBasicMaterial({map:t})
 }
 function sign(txt,bg,color,spacing=1){
   return canvasMat(768,192,(g,w,h)=>{g.fillStyle=bg;g.fillRect(0,0,w,h);g.fillStyle=color;g.textAlign='center';g.textBaseline='middle';g.font='bold '+Math.min(110,Math.floor(630/txt.length*spacing))+'px SimSun';g.fillText(txt,w/2,h/2+3)})
 }
 const ao=canvasMat(128,128,(g,w,h)=>{const f=g.createRadialGradient(64,64,0,64,64,64);f.addColorStop(0,'#21170fa5');f.addColorStop(1,'#20140800');g.fillStyle=f;g.fillRect(0,0,w,h)});
 ao.transparent=true;ao.depthWrite=false;
 function contact(a,b,w,l){box(a,b,.012,w,1,l,ao,false,0,plane).rotation={x:-pi/2}}
 const white=0xf1ede4,steel=0xaab2b1;
 for(const i of [0,1]){
   const x=offset*i/2,y=d*i*2,w=24+i*offset;
   box(x,y,-.06,w,d*2,.12,0xc8beaf);
   box(x,y,H,w,d*2,.15,white)
 }
 // Only perimeter walls. No invisible collision edge at the join.
 function wall(x,y,w,l){
   box(x,y,H/2,w,l,H,white);
   const wide=w>l;
   box(x,y,.46,wide?w:.27,wide?.27:l,.92,0xc9ccc8);
   box(x,y,.067,wide?w:.304,wide?.304:l,.134,0x756f69);
   box(x,y,.92,wide?w:.294,wide?.294:l,.025,steel)
 }
 wall(-12,d,.18,4*d);wall(12,0,.18,2*d);wall(east,d*2,.18,2*d);
 wall(0,-d,24,.18);wall(offset/2,3*d,24+offset,.18);wall(12+offset/2,d,offset,.18);
 const windowMat=new T.MeshBasicMaterial({map:new T.TextureLoader().load(IMGS.a11)});
 windowMat.map.colorSpace=T.SRGBColorSpace;
 windowMat.onBeforeCompile=g=>{
   g.uniforms.skylight={value:daylight};
   g.vertexShader='varying vec3 vRoom;\n'+g.vertexShader.replace('#include <begin_vertex>',[
    '#include <begin_vertex>','vRoom=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;'].join('\n'));
   g.fragmentShader='uniform vec4 skylight;varying vec3 vRoom;\n'+g.fragmentShader.replace('#include <map_fragment>',[
     'vec3 view=normalize(vRoom-cameraPosition);',
     'vec2 pane=vec2(.5-.405*vRoom.z/42.-.064*view.z,.52+.156*(vRoom.y-2.1)+.107*view.y);',
     'vec3 outside=texture2D(map,clamp(pane,.002,.998)).rgb;',
     'diffuseColor.rgb=(outside*1.52+vec3(.072,.111,.142))*mix(vec3(1.),vec3(1.12,.63,.34),skylight.x)*mix(vec3(1.),vec3(.045,.068,.14),skylight.y)+vec3(.14,.136,.114)*pow(abs(view.z),4.);'
   ].join('\n'))
 };
 for(let n=0;n<16;n++){
   const y=-d+(n+.5)*3.375;
   box(-11.866,y,2.08,.07,2.875,2.067,windowMat);
   box(-11.78,y,1.02,.39,2.98,.104,0x8c7f6a);
   for(let i=-2;i<=2;i++)box(-11.793,y+.719*i,2.069,.1,.067,2.153,white);
   for(let z of [1.04,2.63,3.12])box(-11.791,y,z,.1,2.918,.07,white)
 }
 window.fitCafeteria({s,box,contact,canvasMat,round,obs,roomFinish,H,d,offset});
 // One freestanding white screen, 2.01 m high. Both ends stay clear of the next table.
 const ax=-1.48;
 box(ax,d,1.059,5.07,.088,1.898,0xfaf9f4,true);
 for(let i=-2;i<=2;i++){
   const x=ax+i*1.27;box(x,d,1.032,.039,.104,1.952,steel);
   if(i%2===0){
     box(x,d,.041,.078,.601,.076,0x969e9b);box(x,d,.1,.068,.111,.199,steel);
     obs.push([x,d,.27,.533]);contact(x,d,1,1.24)
   }
 }
 for(const h of [.117,1.994])box(ax,d,h,5.115,.114,.044,steel);
 contact(ax,d,7.1,1.13);
 box(-1.48,-d+.193,3.503,2.76,.097,.602,sign('西 餐 厅','#813525','#fff6d7'),false,pi);
 const exit=sign('安 全 出 口','#13634c','#fffef2');
 const pane=canvasMat(300,512,(g,w,h)=>{
   const grad=g.createLinearGradient(0,0,0,h);
   grad.addColorStop(0,'#c7d9e1');grad.addColorStop(.37,'#dde4dc');grad.addColorStop(.62,'#9ca793');grad.addColorStop(.74,'#bac4b4');grad.addColorStop(1,'#d8d6d3');
   g.fillStyle=grad;g.fillRect(0,0,w,h);g.fillStyle='#fff6';g.fillRect(36,0,6,h);g.fillRect(52,0,19,h)
 });
 for(const side of [true,false]){
   const door=(x,z,t,w,h,l,m)=>box(side?12-t:nDoor-x,side?wDoor-x:d+t,z,w,l,h,m,false,side?-pi/2:pi);
   door(0,1.37,.157,2.514,2.74,.095,0x555d5d);
   for(const k of [-1,1]){
      door(k*.604,1.19,.211,1.163,2.302,.031,steel);
      door(k*.604,1.37,.236,1.041,1.79,.022,pane);
      door(k*.604,1.2,.256,1.071,.084,.021,0x952823);
      for(let h of [.92,1.39])door(k*.182,h,.311,.036,.04,.117,0x626b68);
      door(k*.182,1.151,.37,.042,.5,.036,0x626b68)
   }
   door(0,2.528,.211,2.34,.287,.049,pane);
   door(0,2.939,.169,1.079,.26,.088,exit)
 }
 const tmp=new T.Object3D(),color=new T.Color();
 for(const {geo,mat,rows} of groups.values()){
   const mesh=new T.InstancedMesh(geo,mat,rows.length);
   rows.forEach(({a,b,z,w,l,h,m,r,rotation},i)=>{
     tmp.position.set(a,z,-b);tmp.scale.set(w,h,l);
     tmp.rotation.set(rotation.x||0,r,rotation.z||0,rotation.order||'XYZ');
     tmp.updateMatrix();mesh.setMatrixAt(i,tmp.matrix);
     if(mat===paint)mesh.setColorAt(i,color.setHex(m))
   });
   mesh.computeBoundingSphere();s.add(mesh)
 }
 groups.clear();
 function free(a,b){
   if(a< -11.58||a>east-.42||b< -d+.42||b>3*d-.42||(a>11.58&&b<d+.42))return false;
   return !obs.some(([u,v,w,l])=>Math.abs(a-u)<w&&Math.abs(b-v)<l)
 }
 function move(a,b,dx,dy){
   const n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.104));
   for(let i=0;i<n;i++){if(free(a+dx/n,b))a+=dx/n;if(free(a,b+dy/n))b+=dy/n}
   return [a,b]
 }
 function exitAt(a,b){
   if(a>10.62&&Math.abs(b-wDoor)<1.18)return 'food';
   if(b<d+1.38&&Math.abs(a-nDoor)<1.2&&b>d)return 'dining';
   return ''
 }
 function close(){
   const materials=new Set(),geometries=new Set();
   s.traverse(o=>{if(o.material){if(o.isInstancedMesh)o.dispose();materials.add(o.material);geometries.add(o.geometry)}});
   materials.forEach(m=>{m.map?.dispose();m.dispose()});geometries.forEach(g=>g.dispose());s.clear()
 }
 return {scene:s,type:'cafe',act:'抽午餐签',ceiling:H,free,move,close,exitAt,
   x:west?8.9:nDoor,y:west?wDoor:16.45,yaw:west?-1.18:-.27,
   wingAt:(a,b)=>b<d?'food':'dining'}
};
