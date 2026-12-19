/* 11 米点球 | 场景坐标及门框依据 sports._football() 与 _goal() 的真实几何。 */
(()=>{
'use strict';
const PX=-147.5,PY=740/2.6-41.5,DIST=11,FLOOR=.151,R=.11,HALF=3.66,CROSS=2.455,POST=.06;
const G=9.81,clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const CampusSound=window.CampusSound||{play(){},unlock(){}};
const audio=(id,p)=>CampusSound.play(id,p);
let game=null;
function makeBall(T){
  // Voronoi panels of the regular truncated icosahedron, in equirectangular coordinates.
  const ico=new T.IcosahedronGeometry(1,0),pos=ico.attributes.position,panels=[];
  for(let i=0;i<pos.count;i+=3){
    const center=new T.Vector3();
    for(let j=0;j<3;j++){
      const v=new T.Vector3().fromBufferAttribute(pos,i+j);center.add(v);
      if(!panels.some(k=>k.distanceTo(v)<1e-4)){v.dark=true;panels.push(v);}
    }
    center.normalize().multiplyScalar(1.017);panels.push(center);
  }
  ico.dispose();
  const w=512,h=256,raw=new Uint8Array(w*h*4);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
    const a=i*2*Math.PI/w,b=Math.PI*(j/h-.5);
    const x=-Math.cos(b)*Math.cos(a),y=Math.sin(b),z=Math.cos(b)*Math.sin(a);
    let hi=-2,second=-2,dark=false;
    for(const k of panels){
      const d=k.x*x+k.y*y+k.z*z;
      if(d>hi){second=hi;hi=d;dark=k.dark;}
      else if(d>second)second=d;
    }
    const seam=hi-second;
    const color=seam<.005?[32,39,45]:dark?[23,38,51]:[248,246,232];
    const v=(.925+.106*Math.random())*Math.min(1,.66+seam*22);
    const off=(j*w+i)*4;for(let k=0;k<3;k++)raw[off+k]=color[k]*v;raw[off+3]=255;
  }
  const map=new T.DataTexture(raw,w,h);map.colorSpace=T.SRGBColorSpace;
  map.magFilter=T.LinearFilter;map.minFilter=T.LinearMipmapLinearFilter;map.generateMipmaps=true;map.needsUpdate=true;
  const o=new T.Mesh(new T.SphereGeometry(R,42,28),new T.MeshStandardMaterial({map,roughness:.73}));
  o.castShadow=true;o.receiveShadow=true;return o;
}

function disk(T){
  const raw=new Uint8Array(64*64*4);
  for(let j=0;j<64;j++)for(let i=0;i<64;i++)
    raw[4*(64*j+i)+3]=Math.floor(249*Math.max(0,1-Math.hypot(i-32,j-32)/32)**1.36);
  const m=new T.DataTexture(raw,64,64);m.needsUpdate=true;m.magFilter=T.LinearFilter;
  const obj=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({transparent:true,map:m,depthWrite:false}));
  obj.rotation.x=-Math.PI/2;return obj;
}

function createHUD(g){
  const node=document.createElement('div');
  node.id='pd-kick';document.body.appendChild(node);
  const root=node.attachShadow({mode:'open'});
  root.innerHTML=`<style>
  :host{all:initial;pointer-events:none;position:fixed;inset:0;z-index:99999;--cream:#fff9e9;--gold:#ffcb74;--bg:#0c302bdd;color:var(--cream);font:500 15px "Microsoft YaHei",sans-serif;user-select:none;-webkit-user-select:none;touch-action:none;text-shadow:0 1px 2px #08212022}
  *{box-sizing:border-box}button{font:inherit;font-weight:bold;color:inherit;cursor:pointer;pointer-events:auto;touch-action:none;padding:12px 19px;border:1px solid #fff2;border-radius:36px;background:var(--bg);white-space:nowrap}button:hover{color:var(--gold)}
  header,footer{position:absolute;left:0;right:0;display:flex;align-items:center;justify-content:space-between;padding:clamp(12px,3.3vmin,42px);gap:14px}
  header{top:env(safe-area-inset-top);align-items:start}
  footer{bottom:env(safe-area-inset-bottom);flex-direction:column;gap:12px}
  .title{background:var(--bg);padding:14px 20px;border-radius:16px;display:flex;align-items:center;gap:18px}
  b,small{display:block}small{font:600 11px Arial,sans-serif;color:var(--gold);letter-spacing:.13em;margin-bottom:5px}
  b{font-weight:600;font-size:17px;line-height:1.2}
  .score{padding-left:16px;border-left:1px solid #fff3}.score b{font:600 21px/1 Arial}.score small{letter-spacing:.02em}
  .ret{border:2px solid var(--cream);box-shadow:0 0 3px #05241e99;position:absolute;width:22px;height:22px;transform:translate(-50%,-50%);border-radius:50%;display:grid;place-items:center}
  .bonus{position:absolute;border:3px solid #ffbe55;box-shadow:0 0 0 1px #1d36248c,inset 0 0 0 1px #1d36248c;background:#fbd07233;border-radius:100%;transform:translate(-50%,-50%);display:grid;place-items:center}.ret:after{content:"";height:5px;width:5px;border-radius:50%;background:currentColor;box-shadow:0 0 3px #061f1a}
  .ret.ready{border-color:#ffd273;color:#fff;background:#e590333a}
  .meter{background:var(--bg);border:1px solid #fffaeb30;backdrop-filter:blur(9px);border-radius:20px;padding:15px 22px 17px;width:min(440px,97vw);text-align:center}
  .caption{display:flex;justify-content:space-between;align-items:center;font-size:13px;gap:8px;white-space:nowrap}
  .status{font-size:15px;font-weight:bold;color:var(--gold)}
  .track{margin:12px 0 0;border-radius:12px;background:#d9daca36;height:9px;position:relative}
  .track i,.track em,.track span{position:absolute;left:0;height:100%;background:#ecffeb96;border-radius:10px;display:block}
  .track em{left:57%;width:18%;background:var(--gold);box-shadow:0 0 6px #fbbb4570}
  .track span{background:#fff;transform:translate(-50%,-5px);width:4px;height:19px;box-shadow:0 1px 4px #183625}
  .help{margin-top:13px;color:#f8f8ebdd;font-size:13px;letter-spacing:.03em}
  .hands{display:none;pointer-events:auto}
  .hands button{min-width:66px;font-size:18px}.hands button.throw{font-size:15px;background:var(--gold);color:#152f29;padding:10px 22px}
  .ret[hidden],.help.touch{display:none}
  .hands.touch{display:flex;gap:10px}
  @media (max-width:580px),(max-height:500px){.title{padding:10px 13px;gap:11px;border-radius:12px}.meter{padding:10px 16px;border-radius:14px;width:min(355px,94vw)}.caption,.help{font-size:12px}.status{font-size:13px}.help{margin-top:11px}.score b,b{font-size:16px}.score{padding-left:10px}small{font-size:10px;margin-bottom:3px}button{font-size:13px;padding:10px 13px}.hands button{padding:7px 12px;min-width:56px}.hands button.throw{font-size:14px}footer{gap:6px}.track{margin:9px 0 2px}}
  @media (max-height:430px){.hands.touch{position:absolute;justify-content:space-between;left:14px;right:14px;bottom:16px;pointer-events:none}.hands.touch button{pointer-events:auto}.meter{width:260px}.caption{font-size:11px}.hands.touch .throw{order:5}.hands.touch .right{margin-right:auto}.hands.touch .left,.hands.touch .right{min-width:40px}.hands.touch .throw{padding:6px 12px}}
  @media(max-width:390px){header{gap:5px;padding:8px}.title{padding:9px;gap:8px}.score{padding-left:7px}header button{padding:8px;font-size:12px}small{font-size:9px}.title b{font-size:14px}}
  </style>
  <header><div class="title"><div><small>PENALTY</small><b>点球挑战</b></div><div class="score"><small>进球 / 射门</small><b>0 / 0</b></div><div class="score points"><small>得分</small><b>0</b></div></div>
  <button class="exit">返回 · E</button></header>
  <div class="bonus"></div><div class="ret ready"></div>
  <footer><div class="meter"><div class="caption"><span class="status">准备射门</span><span class="tip">金色区松开，射入金环加分</span></div>
  <div class="track"><i></i><em></em><span></span></div>
  <div class="help">A / D 调整方向　长按空格或鼠标左键蓄力</div></div>
  <div class="hands"><button class="left" aria-label="向左">‹</button><button class="throw">长按蓄力</button><button class="right" aria-label="向右">›</button></div></footer>`;
  const $=x=>root.querySelector(x);
  const ui=g.ui={node,ret:$('.ret'),status:$('.status'),tip:$('.tip'),count:$('.score b'),points:$('.points b'),bonus:$('.bonus'),fill:$('.track i'),marker:$('.track span'),exit:$('.exit')};
  const touch=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>0;
  if(touch){$('.help').classList.add('touch');$('.hands').classList.add('touch');ui.exit.textContent='返回';}
  for(const [el,key] of [[$('.left'),'ArrowLeft'],[$('.right'),'ArrowRight'],[$('.throw'),'throw']]){
    el.onpointerdown=e=>{e.preventDefault();el.setPointerCapture(e.pointerId);if(key==='throw')charge(e.pointerId);else{g.keys.add(key);aim(g.aim+(key==='ArrowLeft'?-.14:.14));}};
    const end=e=>{if(key==='throw')release(e.pointerId);else g.keys.delete(key);};
    el.onpointerup=end;el.onpointercancel=el.onlostpointercapture=e=>{g.keys.delete(key);if(g.input===e.pointerId)cancel();};
  }
  ui.exit.onclick=()=>exit();
}

function stats(){return game?{made:game.made,shots:game.shots,streak:game.streak,points:game.points}:{made:0,shots:0,streak:0,points:0};}
function start(scene,camera,onExit,onScore){
  if(game)return false;
  const T=window.THREE;CampusSound.unlock();
  const g=game={scene,camera,onExit,onScore,origin:new T.Group(),ball:makeBall(T),disk:disk(T),input:null,keys:new Set(),v:new T.Vector3(),reticle:new T.Vector3(),aim:0,time:0,power:0,state:'ready',made:0,shots:0,streak:0,points:0,
    saved:{pos:camera.position.clone(),quat:camera.quaternion.clone(),fov:camera.fov,near:camera.near}, remove:[]};
  
  const trail=new T.InstancedMesh(new T.CircleGeometry(1,16),new T.MeshBasicMaterial({color:0xfff9d9,transparent:true,opacity:.69,depthWrite:false}),14);
  trail.frustumCulled=false;g.trail=trail;g.point=new T.Object3D();g.origin.add(trail);g.lastGuide=999;
  g.origin.position.set(PX,FLOOR,-PY);g.origin.add(g.ball,g.disk);scene.add(g.origin);
  camera.near=.06;g.ball.rotation.set(.34,.68,-.16);g.ball.position.set(0,R,0);
  createHUD(g);
  const listen=(name,fn)=>{window.addEventListener(name,fn,true);g.remove.push(()=>window.removeEventListener(name,fn,true));};
  listen('keydown',e=>{
    if(e.code==='Escape'||e.code==='KeyE'){
      e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)exit();return;
    }
    if(!['KeyA','KeyD','KeyS','KeyW','Space','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.code))return;
    e.preventDefault();e.stopImmediatePropagation();
    if(e.code==='Space'){if(!e.repeat)charge('key');}
    else if(!e.repeat){g.keys.add(e.code);if(['KeyA','ArrowLeft'].includes(e.code))aim(g.aim-.14);if(['KeyD','ArrowRight'].includes(e.code))aim(g.aim+.14);}
  });
  listen('keyup',e=>{g.keys.delete(e.code);if(e.code==='Space'){e.preventDefault();e.stopImmediatePropagation();release('key');}});
  listen('mousedown',e=>{if(e.button===0&&e.target!==g.ui.node&&!e.sourceCapabilities?.firesTouchEvents){e.preventDefault();e.stopImmediatePropagation();charge('mouse');}});
  listen('mousemove',e=>{if(document.pointerLockElement&&g.state!=='flying'&&Math.abs(e.movementX)<120)aim(g.aim+e.movementX*.015);});
  listen('mouseup',e=>{if(e.button===0)release('mouse');});
  listen('blur',()=>{g.keys.clear();cancel();});
  update(0);return true;
}
function exit(){
  if(!game)return;
  const g=game,s=stats();game=null;
  g.remove.forEach(f=>f());g.ui.node.remove();g.scene.remove(g.origin);
  g.trail.dispose();
  for(const o of [g.ball,g.disk,g.trail]){o.geometry.dispose();o.material.map?.dispose();o.material.dispose();}
  const c=g.camera;c.position.copy(g.saved.pos);c.quaternion.copy(g.saved.quat);
  c.fov=g.saved.fov;c.near=g.saved.near;c.updateProjectionMatrix();c.updateMatrixWorld();
  if(typeof g.onExit==='function')g.onExit(s);
}
function aim(x){if(game&&game.state!=='flying'&&Number.isFinite(x))game.aim=clamp(x,-4.58,4.58);}
function charge(id){
  if(!game||game.state!=='ready')return;
  game.state='charging';game.input=id;game.held=0;game.power=0;
  game.ui.status.textContent='蓄力中';CampusSound.unlock();
}
function cancel(){
  if(game&&game.state==='charging'){game.input=null;game.state='ready';game.ui.status.textContent='准备射门';game.power=0;}
}
function release(id){if(game&&game.input===id&&game.state==='charging')shoot(game.power);}
const targets=[[0,1.27],[2.72,1.54],[-2.55,1.15],[1.67,.80],[-1.35,1.70],[2.82,1.16],[-2.85,1.60]];
function target(g){return targets[(g.shots-(g.state==='flying'?1:0))%targets.length];}
function shoot(power=.66){
  const g=game;if(!g||g.state==='flying')return false;
  g.power=clamp(Number.isFinite(power)?power:.66,0,1);
  const vz=5.2+19*g.power,vy=1.42+8*g.power*g.power,t=DIST/vz;
  g.spin=2.05*g.aim;
  g.v.set(-g.aim/t-.5*g.spin*t,vy,vz);
  g.state='flying';g.input=null;g.flight=0;g.carry=0;g.result=null;g.shots++;
  g.ball.position.set(0,R,0);
  g.ui.status.textContent='射门！';g.ui.tip.textContent='';g.ui.count.textContent=g.made+' / '+g.shots;
  g.ui.ret.hidden=true;audio('bounce',.9);audio('release');
  return true;
}
function finish(g,scored,msg){
  if(g.result)return;
  g.result={time:g.flight,scored};
  g.ui.tip.textContent=msg;
  if(scored){
    const p=g.ball.position,[x,y]=target(g);
    const bonus=Math.hypot(p.x+x,p.y-y)<=.63;
    g.made++;g.streak++;g.points+=bonus?3:1;
    g.ui.status.textContent=bonus?'金环命中！ +3':'进球！ +1';
    g.ui.count.textContent=g.made+' / '+g.shots;
    g.ui.points.textContent=g.points;
    g.ui.tip.textContent=g.streak>1?'连续进球 '+g.streak+' 次':bonus?'下一球，试试换个角度':'射入金环可得三分';
    audio(bonus?'win':'swish');
    if(typeof g.onScore==='function')g.onScore(g.made,g.shots);
  }else{
    g.streak=0;g.ui.status.textContent='再接再厉';
  }
}
function step(g,h){
  const p=g.ball.position,v=g.v;
  g.flight+=h;
  p.addScaledVector(v,h);p.y-=.5*G*h*h;v.y-=G*h;
  if(!g.result&&p.y>R+.001){p.x+=.5*g.spin*h*h;v.x+=g.spin*h;}
  if(p.y<R&&v.y<0){
    if(v.y<-1)audio('bounce',Math.min(.42,-v.y*.08));
    p.y=R;v.y*=-.41;v.x*=.915;v.z*=.915;
    if(v.y<.38)v.y=0;
  }
  g.ball.rotation.x+=v.z*h*.88/R;g.ball.rotation.z-=v.x*h*.88/R;
  if(!g.result){
    const sx=Math.sign(p.x),a=Math.abs(p.x),dx=a-HALF,dy=p.y-CROSS,dz=p.z-DIST;
    const post=a>HALF-POST-R&&p.y<CROSS+R&&Math.hypot(dx,dz)<=R+POST;
    const bar=a<HALF+R&&Math.hypot(dy,dz)<=R+POST;
    if(post||bar){
      const n=(post?dx:dy),d=Math.max(1e-5,Math.hypot(n,dz));
      const f=(v.z*dz+(post?v.x*sx:v.y)*n)/d;
      if(f<0){
        v.z-=1.58*f*dz/d;
        if(post)v.x-=1.58*f*n*sx/d;else v.y-=1.58*f*n/d;
        v.multiplyScalar(.75);audio('rim');g.metal=true;
      }
    }
    if(dz>=R){
      if(a<HALF-R&&p.y<CROSS-R)finish(g,true);
      else finish(g,false,a>HALF-R?'偏出立柱，调一调方向':'越过横梁，少蓄一点力');
    }else if(g.metal&&v.z<0)finish(g,false,'击中门框，差一点！');
    else if(g.flight>2.08||(p.y<=R&&v.z<1))finish(g,false,'力量偏小，再蓄一会儿');
  }
  if(g.result?.scored){
    const net=DIST+1.96*(1-.39*p.y/CROSS+.073*Math.sin(Math.PI*p.y/CROSS)*(1-(p.x/HALF)**2))-R;
    if(p.z>net){
      p.z=net;v.z*=-.105;v.x*=.23;v.y*=.52;
      if(!g.net){audio('page');g.net=true;}
    }
    if(Math.abs(p.x)>HALF-R){p.x=Math.sign(p.x)*(HALF-R);v.x*=-.28;}
    if(p.y>CROSS-R){p.y=CROSS-R;v.y*=-.32;}
  }
}
function pose(g){
  const c=g.camera,t=g.state==='flying'?Math.min(1,g.flight*1.33):0;
  let slide=t*t*(3-2*t);
  if(g.result){
    const u=clamp((g.flight-g.result.time-.57)/.43,0,1);slide*=1-u*u*(3-2*u);
  }
  const z=5.14-1.68*slide;
  c.position.set(PX,FLOOR+1.68,-PY-z);
  c.lookAt(PX,FLOOR-1.02+slide*2.04,-PY+DIST);
  c.fov=Math.max(40-8*slide,2*Math.atan(5.03/(DIST+z)/c.aspect)*180/Math.PI);
  c.updateProjectionMatrix();c.updateMatrixWorld();

  g.trail.visible=g.state!=='flying';
  if(g.trail.visible&&g.lastGuide!==g.aim){
    const point=g.point;point.rotation.x=-Math.PI/2;
    for(let i=0;i<14;i++){
      const u=(i+1)/15;
      point.position.set(-g.aim*(u+.395*u*(1-u)),.011,u*DIST);
      point.scale.setScalar(.039+.023*u);point.updateMatrix();
      g.trail.setMatrixAt(i,point.matrix);
    }
    g.trail.instanceMatrix.needsUpdate=true;g.lastGuide=g.aim;
  }
  const [x,y]=target(g);
  const v=g.reticle.set(PX-x,FLOOR+y,-PY+DIST).project(c);
  const d=innerHeight*.63/(Math.tan(c.fov*Math.PI/360)*(DIST+z));
  g.ui.bonus.style.cssText='width:'+d+'px;height:'+d+'px;left:'+(50+50*v.x)+'%;top:'+(50-50*v.y)+'%;';
  if(g.state!=='flying'){
    v.set(PX-g.aim,FLOOR+y,-PY+DIST).project(c);
    g.ui.ret.style.left=(50+50*v.x)+'%';g.ui.ret.style.top=(50-50*v.y)+'%';
    g.ui.ret.classList.toggle('ready',Math.abs(g.aim-x)<.56);
  }
  const p=g.ball.position;
  g.disk.position.set(p.x,.008,p.z);g.disk.scale.setScalar(.43+p.y*.17);g.disk.material.opacity=.77/(1+p.y*.93);
}
function update(dt){
  const g=game;if(!g)return;
  dt=clamp(dt||0,0,.16);
  if(g.state==='flying'){
    g.carry+=dt;while(g.carry>=1/300){step(g,1/300);g.carry-=1/300;if(game!==g)return;}
    if(g.result&&g.flight-g.result.time>1.05){
      g.state='ready';g.power=0;g.ui.ret.hidden=false;g.ui.status.textContent='准备射门';g.ui.tip.textContent='金色区松开，射入金环加分';
      g.result=null;g.net=false;g.metal=false;g.ball.position.set(0,R,0);
    }
  }else{
    const right=g.keys.has('KeyD')||g.keys.has('ArrowRight'),left=g.keys.has('KeyA')||g.keys.has('ArrowLeft');
    aim(g.aim+(Number(right)-Number(left))*3.48*dt);
    if(g.state==='charging'){g.held+=dt;g.power=1-Math.abs((g.held*.86)%2-1);}
  }
  pose(g);
  if(g.shown!==g.power){
    g.shown=g.power;const q=(g.power*100).toFixed(2)+'%';g.ui.fill.style.width=q;g.ui.marker.style.left=q;
  }
}
window.Kick=Object.freeze({start,exit,update,shoot,aim,get active(){return !!game;},get stats(){return stats();},spot:{x:PX,y:PY},goal:{x:PX,y:PY-DIST}});
})();
