/* 东侧硬地球场：垫排球 / 颠羽毛球。用原模型的北向球网作背景。 */
(()=>{
'use strict';
const tau=2*Math.PI, clamp=(n,l,r)=>Math.min(r,Math.max(l,n));
const sound=(id,x)=>window.CampusSound?.play(id,x);
let g=null;
function build(T,s){
 const root=new T.Group(),ball=new T.Group(),guide=new T.Group(),bat=new T.Group();
 const lam=(color)=>new T.MeshLambertMaterial({color,side:T.DoubleSide});
 const ivory=lam(0xfffcef),blue=lam(0x1e464f),gold=lam(0xeba538);
 const mesh=(group,geo,m,x=0,y=0,z=0)=>{let o=new T.Mesh(geo,m);group.add(o);o.position.set(x,y,z);return o;};
 root.add(ball,guide,bat);
 if(s){
    // Sixteen separate tapered feather vanes, a cork base and twin bindings.
    const vertices=[],idx=[];
    for(let j=0;j<16;j++){
      const start=vertices.length/3;
      for(let [y,r,w] of [[-.016,.012,.05],[.005,.024,.08],[.022,.033,.193],[.048,.048,.20],[.061,.05,.19],[.066,.049,.075]]){
        for(let k of [-1,0,1]){
          let a=j*tau/16+w*k+y*2.6,d=r+(k===0?.0014:0);
          vertices.push(Math.cos(a)*d,y,Math.sin(a)*d);
        }
      }
      for(let i=0;i<5;i++)for(let f=0;f<2;f++){let a=start+i*3+f;idx.push(a,a+3,a+1,a+3,a+4,a+1);}
    }
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.setIndex(idx);geo.computeVertexNormals();mesh(ball,geo,ivory);
    mesh(ball,new T.SphereGeometry(.019,18,12),ivory,0,-.026);
    mesh(ball,new T.CylinderGeometry(.019,.019,.013,18),blue,0,-.016);
    for(let y of [.008,.016])mesh(ball,new T.TorusGeometry(.024+(y-.004)*.60,.00143,5,24),ivory,0,y).rotation.x=Math.PI/2;
    ball.scale.setScalar(1.33);
    const hoop=mesh(bat,new T.TorusGeometry(.163,.007,6,56),blue);
    hoop.rotation.x=-Math.PI/2;hoop.scale.y=1.18;
    const net=[];
    for(let j=-12;j<=12;j++){
      const t=j/12.6,v=Math.sqrt(1-t*t),x=.163,z=.192;
      net.push(t*x,0,v*z,t*x,0,-v*z,v*x,.001,t*z,-v*x,.001,t*z);
    }
    let stringGeo=new T.BufferGeometry();
    stringGeo.setAttribute('position',new T.Float32BufferAttribute(net,3));
    bat.add(new T.LineSegments(stringGeo,new T.LineBasicMaterial({color:0xffedb4,transparent:true,opacity:.86})));
    for(let [z,d,r,m] of [[.336,.3,.007,blue],[.49,.042,.012,gold],[.705,.402,.019,blue],[.573,.018,.022,gold]]){
      mesh(bat,new T.CylinderGeometry(r,r,d,9),m,0,0,z).rotation.x=Math.PI/2;
    }
    bat.rotation.y=.42;
 } else{
    // A pinwheel of alternating curved panels, with a narrow seam and matte grain.
    const w=512,h=256,d=new Uint8Array(w*h*4);
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){
      let b=Math.PI*(j/h-.5),a=i/w*tau;
      const p=[Math.cos(a)*Math.cos(b),Math.sin(b),Math.sin(a)*Math.cos(b)];
      let k=0;if(Math.abs(p[1])>Math.abs(p[k]))k=1;if(Math.abs(p[2])>Math.abs(p[k]))k=2;
      const x=p[(k+1)%3]/p[k],y=p[(k+2)%3]/p[k],t=(p[k]>0?x:y)+.24*(1-Math.max(x*x,y*y));
      const seam=Math.min(1-Math.max(Math.abs(x),Math.abs(y)),Math.abs(Math.abs(t)-.36));
      let rgb=[[255,192,24],[248,246,229],[29,91,177]][(k+(t<-.36?0:t<.36?1:2))%3];
      const o=4*(j*w+i),v=(.95+Math.random()*.063)*(seam<.017?.7:1);
      for(let m=0;m<3;m++)d[o+m]=v*rgb[m];d[o+3]=255;
    }
    const tex=new T.DataTexture(d,w,h);tex.colorSpace=T.SRGBColorSpace;tex.generateMipmaps=true;
    tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;tex.needsUpdate=true;
    mesh(ball,new T.SphereGeometry(.107,38,24),new T.MeshStandardMaterial({map:tex,roughness:.82}));
    ball.rotation.set(.18,-.27,.55);
 }
 const halo=new T.MeshBasicMaterial({color:0xffc357,transparent:true,opacity:.98});
 const size=s?.232:.315;
 mesh(guide,new T.TorusGeometry(size,.009,6,64),halo).rotation.x=Math.PI/2;
 const echo=mesh(guide,new T.TorusGeometry(size,.005,5,48),new T.MeshBasicMaterial({color:0xfffed7,transparent:true,opacity:0}));
 echo.rotation.x=Math.PI/2;
 return {root,ball,guide,bat,halo,echo};
}
function hud(a){
 const node=document.createElement('div');node.id='pd-balance';document.body.appendChild(node);
 const view=node.attachShadow({mode:'open'});
 view.innerHTML=`<style>
 :host{all:initial;position:fixed;inset:0;pointer-events:none;color:#fffbed;font:500 15px "Microsoft YaHei",sans-serif;--pine:#0c302be3;--gold:#ffcc72;z-index:99997;user-select:none;touch-action:none;-webkit-user-select:none}
 header{position:absolute;inset:calc(3vmin + env(safe-area-inset-top)) 3vmin auto;display:flex;align-items:flex-start;justify-content:space-between}
 button,section,footer{background:var(--pine);border:1px solid #fff2;border-radius:16px;padding:13px 19px}
 button{appearance:none;color:inherit;pointer-events:auto;cursor:pointer;font:inherit;border-radius:32px;touch-action:none}
 section{display:flex;align-items:center;gap:17px}
 section>div+div{border-left:1px solid #fff3;padding-left:17px}
 small{display:block;font:600 11px Arial,sans-serif;letter-spacing:.08em;color:var(--gold);margin-bottom:4px}
 b{font:600 21px/1 Arial}strong{font-size:17px}
 footer{position:absolute;bottom:calc(3vmin + env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);width:min(350px,88vw);box-sizing:border-box;text-align:center}
 footer b{font:bold 17px "Microsoft YaHei";color:var(--gold)}footer p{color:#ebf5ea;font-size:13px;margin:6px 0 0}
 footer.hit{border-color:#f4ca78;box-shadow:0 0 0 3px #ffd18130}
 @media(max-width:600px),(max-height:470px){section,button{padding:10px 12px}button{font-size:13px}section{gap:10px}section>div+div{padding-left:10px}b{font-size:17px}small{font-size:9px;margin-bottom:3px}strong{font-size:15px}footer{padding:9px;max-width:300px}footer p{font-size:12px;margin-top:3px}footer b{font-size:15px}}
 </style><header><section><div><small>`+(a.s?'BADMINTON':'VOLLEYBALL')+`</small><strong>`+(a.s?'颠羽毛球':'垫排球')+`</strong></div>
 <div><small>连击</small><b id="hits">0</b></div><div><small>最佳</small><b id="best">0</b></div></section>
 <button>返回 · E</button></header><footer><b></b><p>球落回金圈时，再接一次</p></footer>`;
 const q=sel=>view.querySelector(sel);
 a.ui={node,hits:q('#hits'),best:q('#best'),foot:q('footer'),prompt:q('footer b'),hint:q('footer p')};
 if(matchMedia('(pointer:coarse)').matches)q('button').textContent='返回';
 q('button').onclick=exit;
}

function start(scene,camera,shuttleBoolean,onExit,onScore){
  if(g)return false;
  const T=window.THREE,s=!!shuttleBoolean;
  const a=g={s,scene,camera,onExit,onScore,parts:build(T,s),time:0,cycle:0,state:'ready',hits:0,best:0,swing:0,x:0,z:s?-1.245:-1.54,y:1.29,dx:0,off:[],
    before:{pos:camera.position.clone(),quat:camera.quaternion.clone(),near:camera.near,fov:camera.fov}};
  a.parts.root.position.set(s?-123.15:-108.8,.15,s?-100:-151);
  scene.add(a.parts.root);
  camera.position.copy(a.parts.root.position);camera.position.y+=1.68;
  camera.fov=64;camera.near=.052;
  camera.lookAt(camera.position.x,1.833,camera.position.z-1.5);
  camera.updateProjectionMatrix();camera.updateMatrixWorld();
  hud(a);
  const listen=(key,f)=>{window.addEventListener(key,f,true);a.off.push(()=>window.removeEventListener(key,f,true));};
  listen('keydown',e=>{
    if(!['KeyE','Escape','Space','Enter'].includes(e.code))return;
    e.preventDefault();e.stopImmediatePropagation();
    if(!e.repeat){if(e.code==='Escape'||e.code==='KeyE')exit();else tap();}
  });
  listen('pointerdown',e=>{
    if(e.button!==0||e.target===a.ui.node)return;
    e.preventDefault();e.stopImmediatePropagation();tap();
  });
  update(0);return true;
}
function exit(){
  if(!g)return;
  const a=g;g=null;
  a.off.forEach(f=>f());a.ui.node.remove();a.scene.remove(a.parts.root);
  const mats=new Set();
  a.parts.root.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material)mats.add(o.material);});
  mats.forEach(m=>{m.map?.dispose();m.dispose();});
  a.camera.position.copy(a.before.pos);a.camera.quaternion.copy(a.before.quat);
  a.camera.near=a.before.near;a.camera.fov=a.before.fov;a.camera.updateProjectionMatrix();a.camera.updateMatrixWorld();
  if(typeof a.onExit==='function')a.onExit();
}
function canHit(a){
  return !!a&&a.state==='air'&&a.cycle>=a.period-.143&&a.cycle<=a.period+.086;
}
function tap(){
  const a=g;if(!a)return false;
  if(a.state==='lost'&&a.cycle<.35)return false;
  window.CampusSound?.unlock();
  const good=canHit(a);
  if(a.state==='air'&&!good){
    a.hurry=.17;return false;
  }
  if(good){
    a.hits++;a.best=Math.max(a.hits,a.best);
    a.ui.hits.textContent=a.hits;a.ui.best.textContent=a.best;
    a.perfect=Math.abs(a.cycle-a.period)<.038;
    if(a.hits%5===0)sound('win');
    else if(a.perfect)sound('click');
  }else{
    a.hits=0;a.ui.hits.textContent=0;
  }
  a.cycle=0;a.state='air';a.swing=1;a.hurry=0;
  a.period=(a.s?1.38:1.13)-.016*Math.min(a.hits,10)+.063*Math.sin(a.hits*2.003);
  a.height=(a.s?.836:.99)*(.98+.05*Math.cos(a.hits*1.67));
  a.dx=a.x;a.end=.138*Math.sin(a.hits*1.941+1.13);
  sound(a.s?'page':'bounce',.62);
  if(good&&typeof a.onScore==='function')a.onScore(a.hits);
  return true;
}
function update(dt){
  const a=g;if(!a)return;
  const {ball,guide,echo,halo,bat}=a.parts;
  dt=clamp(dt||0,0,.133);a.time+=dt;a.cycle+=dt;a.swing=Math.max(0,a.swing-dt*2.9);
  const swing=Math.sin(a.swing*Math.PI);
  const floor=1.42,contact=a.s?.062:.108;
  if(a.state==='air'){
    let u=a.cycle/a.period;
    // More air drag on the feather skirt; rise is faster than the descent.
    const progress=a.s?u+.41*u*(1-u):u;
    a.y=floor+4*a.height*progress*(1-progress);
    a.x=a.dx+(a.end-a.dx)*clamp(u,0,1)+.073*Math.sin(u*Math.PI);
    if(a.s){
      ball.rotation.z=Math.PI*clamp(1-(progress-.19)/.49,0,1)+.12*Math.sin(u*6);
      ball.rotation.y+=dt*4;
    }else{ball.rotation.x+=dt*3.1;ball.rotation.z+=dt*.7;}
    if(a.cycle>a.period+.086){a.state='lost';a.cycle=0;a.below=a.y;a.prev=a.hits;a.hits=0;a.ui.hits.textContent='0';}
  }
  if(a.state==='lost'){
    a.y=Math.max(contact,a.below-a.cycle*(a.s?1.66:2.91)-3*a.cycle*a.cycle);
    if(a.cycle>.94){a.state='ready';a.cycle=0;}
  }
  if(a.state==='ready'){
    a.x=0;a.y=floor;if(a.s)ball.rotation.z=0;
  }
  const good=canHit(a);
  ball.position.set(a.x,a.y,a.z);
  guide.position.set(a.x,floor-contact,a.z);
  bat.position.set(a.x,floor-contact-.016+.089*swing-(a.state==='air'?.09*(1-a.swing):0),a.z);
  if(a.state==='lost')bat.position.x+=clamp(a.cycle*5,0,1)*.38;
  bat.rotation.x=-.08+.25*swing;
  echo.scale.setScalar(1+(1-a.swing)*.54);echo.material.opacity=a.swing;
  halo.opacity=good?1:a.state==='air'?.54:.95;
  halo.color.setHex(good?0xffcb41:0xffda85);
  guide.scale.setScalar(good?1.13:1);
  a.hurry=Math.max(0,(a.hurry||0)-dt);
  const msg=a.state==='ready'?'空格或点屏幕发球':a.state==='lost'?'本轮连续 '+a.prev+' 次 · 再试一次':good?'接球！':a.hurry?'稍等，球还没落下':a.hits&&a.cycle<.48?(a.perfect?'完美接球！':'接住了！'):'等待下落';
  if(a.msg!==msg){a.msg=msg;a.ui.prompt.textContent=msg;a.ui.foot.classList.toggle('hit',good);}
}
window.Juggle=Object.freeze({start,exit,update,tap,get active(){return !!g;},get canHit(){return canHit(g);},get stats(){return {hits:g?.hits||0,best:g?.best||0};}});
})();

