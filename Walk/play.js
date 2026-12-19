/* 西操场 / 场景音效与自由罚球。无需网络、素材文件或浏览器插件。 */
(() => {
'use strict';
const clamp = (v,a,b) => Math.min(b,Math.max(a,v));
const TAU = Math.PI * 2;
const CampusSound = window.CampusSound = (() => {
  let c,master,air,water,noise,muted=false,steps=.16,song=2,swirl=1;
  function bed(freq,type,level){
    const n=c.createBufferSource(), f=c.createBiquadFilter(), g=c.createGain();
    n.buffer=noise;n.loop=true;f.type=type;f.frequency.value=freq;f.Q.value=.58;g.gain.value=level;
    n.connect(f).connect(g).connect(master);n.start(0,Math.random()*3);
    return g.gain;
  }
  function unlock(){
    const AC=window.AudioContext || window.webkitAudioContext;
    if(!AC)return;
    try {
      if(!c){
        c=new AC(); master=c.createGain();master.gain.value=muted?0:.50;master.connect(c.destination);
        noise=c.createBuffer(1,Math.floor(c.sampleRate*5.2),c.sampleRate);
        const data=noise.getChannelData(0);
        for(let i=0;i<data.length;++i)data[i]=Math.random()*2-1;
        air=bed(675,'lowpass',.046); water=bed(1500,'bandpass',0);
      }
      if(c.state==='suspended'||c.state==='interrupted')c.resume().catch(()=>{});
    } catch(e) { /* A silent session remains fully playable. */ }
  }
  function mute(flag){
    muted=!!flag;
    if(c)master.gain.setTargetAtTime(muted?0:.50,c.currentTime,.025);
    if(!muted)unlock();
  }
  function tone(f,e,dur,vol,t=0,type='sine',attack=.008){
    if(!c||muted)return;
    const b=c.currentTime+t,n=c.createOscillator(),g=c.createGain();
    n.type=type;n.frequency.setValueAtTime(f,b);n.frequency.exponentialRampToValueAtTime(e,b+dur*.82);
    g.gain.setValueAtTime(.00001,b); g.gain.linearRampToValueAtTime(vol,b+attack);
    g.gain.exponentialRampToValueAtTime(.00001,b+dur);
    n.connect(g).connect(master);n.start(b);n.stop(b+dur+.01);
  }
  function hiss(f,dur,vol,t=0,q=.64){
    if(!c||muted)return;
    const b=c.currentTime+t,n=c.createBufferSource(),g=c.createGain(),filter=c.createBiquadFilter();
    filter.type='bandpass';filter.frequency.value=f;filter.Q.value=q;n.buffer=noise;
    g.gain.setValueAtTime(.00001,b);g.gain.linearRampToValueAtTime(vol,b+dur*.085);
    g.gain.exponentialRampToValueAtTime(.00001,b+dur);
    n.connect(filter).connect(g).connect(master);n.start(b,Math.random()*3);n.stop(b+dur+.01);
  }
  function ping(hz,d,t=0,v=.12){
    tone(hz,hz*.998,d,v,t);
    tone(hz*2.006,hz*2.002,d*.57,v*.23,t);
    tone(hz*3.01,hz*3.01,d*.41,v*.06,t);
  }
  function bird(){
    const f=1580+Math.random()*1060,k=Math.random();
    tone(f*.85,f*1.37,.176,.015,0,'sine',.04);
    tone(f*1.06,f*.65,.22,.013,.184,'sine',.04);
    if(k>.38)tone(f*1.11,f*.84,.18,.011,.435,'sine',.034);
    if(k>.78)tone(f*1.11,f*.77,.24,.009,.678,'sine',.022);
  }
  function play(what='click',gain=1) {
    if(!c||muted||c.state!=='running')return;
    switch(what){
      case 'lift':hiss(850,.126,.063);break;
      case 'land':hiss(367,.14,.17);tone(114,60,.105,.069);break;
      case 'phone':hiss(2300,.095,.19);[0,.27,.53].forEach((t,i)=>{tone(770,770,.16,.082,t+.12);tone([1336,1209,1477][i],[1336,1209,1477][i],.16,.068,t+.12)});tone(442,442,1.2,.086,1.08);tone(479,479,1.2,.077,1.08);break;
      case 'bell': [659,523,587,392,392,587,659,523].forEach((h,i)=>ping(h,1.9,.40*i+(i>=4?.5:0),.105));break;
      case 'stamp': hiss(630,.19,.25);tone(157,86,.15,.18); ping(659,.47,.072);ping(988,1,.18);break;
      case 'win': [440,554.37,659.25,880,1108.73].forEach((f,i)=>ping(f,1.4,i*.118,.088));break;
      case 'water':hiss(1430,.55,.126);hiss(2100,.6,.05,.2);
        for(let i=0;i<7;i++){let h=310+Math.random()*420;tone(h,h*1.6,.1,.069/(1+.2*i),.08+.08*i);}
        break;
      case 'page':hiss(1470,.3,.114);hiss(2650,.26,.06,.16);break;
      case 'bounce':hiss(419,.185,.26*gain);tone(154,78,.28,.26*gain);tone(329,264,.11,.06*gain);break;
      case 'rim':hiss(688,.12,.18);ping(445,.26,0,.086);ping(977,.18,.012,.038);break;
      case 'swish':hiss(2370,.29,.16);hiss(1310,.27,.09,.07);ping(783.99,.46,.12,.074);ping(1174.66,.95,.23,.083);break;
      case 'release':hiss(930,.26,.084);hiss(589,.09,.11);break;
      case 'bird':bird();break;
      default:ping(578,.175,0,.075);break;
    }
  }
  function update(dt,x=0,y=0,speed=0){
    if(!c||c.state!=='running'||muted||!Number.isFinite(dt+x+y+speed))return;
    const t=c.currentTime;
    const dLake=Math.hypot(Math.max(0,171-x,x-213),Math.max(0,-86-y,y-218));
    const dPond=Math.max(0,Math.hypot(x*.73,y)-12.8);
    const wet=clamp(1-Math.min(dLake,dPond)/19,0,1);
    const breeze=.9+.16*Math.sin(.54*t)+.095*Math.sin(.38*t);
    air.setTargetAtTime(.052*breeze,t,.28);water.setTargetAtTime(wet*.091*breeze,t,.15);
    swirl-=dt;
    if(wet>.38&&swirl<=0){hiss(1400,.48,.036*wet);swirl=.4+Math.random()*1.6;}
    song-=dt;
    if(song<=0){bird();song=4.1+Math.random()*10;}
    if(speed>.24){
      steps-=dt;
      if(steps<=0){
        const fast=clamp((speed-2.9)/4.1,0,1),v=.70+Math.random()*.24+fast*.22;
        steps=clamp(.38-fast*.125,.245,.43);
        tone(117+Math.random()*22,53,.168,.088*v);hiss(365,.126,.123*v);
        hiss(1430+Math.random()*400,.132,.043*v,.048);
      }
    } else steps=.11;
  }
  return {unlock,mute,play,update,get muted(){return muted;}};
})();

const PX=(342.4-700)/2.6,PY=(1635-1397)/2.6-8.2,FLOOR=.136;
const RIM=3.05,DIST=4.225, R=.119, RR=.232, RT=.013, G=9.81;
let game=null;
const audio = CampusSound.play;

/* Oranges, recessed black channels and an irregular pebble grain in UV space. */
function makeBall(T){
  const w=512,h=256,raw=new Uint8Array(w*h*4);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
    const a=i*TAU/w,b=Math.PI*(j/h-.5);
    const x=Math.cos(b)*Math.cos(a),y=Math.sin(b),z=Math.cos(b)*Math.sin(a);
    const edge=Math.min(Math.abs(x),Math.abs(z),Math.abs(Math.abs(y)-.26-.42*x*x));
    const mult=.90+.18*Math.random()-.09*Math.sin(i*2)*Math.cos(j*2);
    const rgb=edge<.015?[37,28,24]:edge<.027?[136,49,14]:edge<.038?[248,144,55]:[225,98,32];
    const o=(j*w+i)*4;for(let k=0;k<3;k++)raw[o+k]=Math.min(255,rgb[k]*mult);
    raw[o+3]=255;
  }
  const map=new T.DataTexture(raw,w,h);map.colorSpace=T.SRGBColorSpace;
  map.minFilter=T.LinearMipmapLinearFilter; map.magFilter=T.LinearFilter;
  map.generateMipmaps=true;map.needsUpdate=true;
  const ball=new T.Mesh(new T.SphereGeometry(R,40,28),new T.MeshStandardMaterial({map,roughness:.81,metalness:0}));
  ball.castShadow=true;ball.receiveShadow=true;
  return ball;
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
  node.id='pd-freethrows';document.body.appendChild(node);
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
  .ret:after{content:"";height:5px;width:5px;border-radius:50%;background:currentColor;box-shadow:0 0 3px #061f1a}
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
  </style>
  <header><div class="title"><div><small>FREE THROW</small><b>课间罚球</b></div><div class="score"><small>命中 / 出手</small><b>0 / 0</b></div></div>
  <button class="exit">返回校园 · E</button></header>
  <div class="ret ready"></div>
  <footer><div class="meter"><div class="caption"><span class="status">准备投篮</span><span class="tip">对准篮筐，在金色区松开</span></div>
  <div class="track"><i></i><em></em><span></span></div>
  <div class="help">A / D 调整方向　长按空格或鼠标左键蓄力</div></div>
  <div class="hands"><button class="left" aria-label="向左">‹</button><button class="throw">长按蓄力</button><button class="right" aria-label="向右">›</button></div></footer>`;
  const $=x=>root.querySelector(x);
  const ui=g.ui={node,ret:$('.ret'),status:$('.status'),tip:$('.tip'),count:$('.score b'),fill:$('.track i'),marker:$('.track span'),exit:$('.exit')};
  const touch=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>0;
  if(touch){$('.help').classList.add('touch');$('.hands').classList.add('touch');ui.exit.textContent='返回校园';}
  for(const [el,key] of [[$('.left'),'ArrowLeft'],[$('.right'),'ArrowRight'],[$('.throw'),'throw']]){
    el.onpointerdown=e=>{e.preventDefault();el.setPointerCapture(e.pointerId);if(key==='throw')charge(e.pointerId);else{g.keys.add(key);aim(g.aim+(key==='ArrowLeft'?-.052:.052));}};
    const end=e=>{if(key==='throw')release(e.pointerId);else g.keys.delete(key);};
    el.onpointerup=end;el.onpointercancel=el.onlostpointercapture=e=>{g.keys.delete(key);if(g.input===e.pointerId)cancel();};
  }
  ui.exit.onclick=()=>exit();
}

function stats(){return game?{made:game.made,shots:game.shots,streak:game.streak}:{made:0,shots:0,streak:0};}
function start(scene,camera,onExit,onScore){
  if(game)return false;
  const T=window.THREE;CampusSound.unlock();
  const g=game={scene,camera,onExit,onScore,origin:new T.Group(),ball:makeBall(T),disk:disk(T),input:null,keys:new Set(),v:new T.Vector3(),reticle:new T.Vector3(),aim:0,time:0,power:0,state:'ready',made:0,shots:0,streak:0,
    saved:{pos:camera.position.clone(),quat:camera.quaternion.clone(),fov:camera.fov,near:camera.near}, remove:[]};
  g.origin.position.set(PX,FLOOR,-PY);g.origin.add(g.ball,g.disk);scene.add(g.origin);
  camera.position.set(PX,FLOOR+1.68,-PY);camera.lookAt(PX,FLOOR+2.69,-PY+DIST);
  g.hand=clamp(camera.aspect*.21,.083,.207);g.track=0;
  camera.fov=camera.aspect<.8?71:65;camera.near=.047;camera.updateProjectionMatrix();camera.updateMatrixWorld();
  g.ball.rotation.set(.28,.82,-.19);g.ball.position.set(-g.hand,1.58,.70);
  createHUD(g);
  const listen=(name,fn)=>{window.addEventListener(name,fn,true);g.remove.push(()=>window.removeEventListener(name,fn,true));};
  listen('keydown',e=>{
    if(e.code==='Escape'||e.code==='KeyE'){
      e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)exit();return;
    }
    if(!['KeyA','KeyD','KeyS','KeyW','Space','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.code))return;
    e.preventDefault();e.stopImmediatePropagation();
    if(e.code==='Space'){if(!e.repeat)charge('key');}
    else if(!e.repeat){g.keys.add(e.code);if(['KeyA','ArrowLeft'].includes(e.code))aim(g.aim-.045);if(['KeyD','ArrowRight'].includes(e.code))aim(g.aim+.045);}
  });
  listen('keyup',e=>{g.keys.delete(e.code);if(e.code==='Space'){e.preventDefault();e.stopImmediatePropagation();release('key');}});
  listen('mousedown',e=>{if(e.button===0&&e.target!==g.ui.node&&!e.sourceCapabilities?.firesTouchEvents){e.preventDefault();e.stopImmediatePropagation();charge('mouse');}});
  listen('mousemove',e=>{if(document.pointerLockElement&&g.state!=='flying'&&Math.abs(e.movementX)<120)aim(g.aim+e.movementX*.0019);});
  listen('mouseup',e=>{if(e.button===0)release('mouse');});
  listen('blur',()=>{g.keys.clear();cancel();});
  update(0);return true;
}
function exit(){
  if(!game)return;
  const g=game,s=stats();game=null;
  g.remove.forEach(f=>f());g.ui.node.remove();g.scene.remove(g.origin);
  for(const o of [g.ball,g.disk]){o.geometry.dispose();o.material.map.dispose();o.material.dispose();}
  const c=g.camera;c.position.copy(g.saved.pos);c.quaternion.copy(g.saved.quat);
  c.fov=g.saved.fov;c.near=g.saved.near;c.updateProjectionMatrix();c.updateMatrixWorld();
  if(typeof g.onExit==='function')g.onExit(s);
}
function aim(x){if(game&&game.state!=='flying'&&Number.isFinite(x))game.aim=clamp(x,-.88,.88);}
function charge(id){
  if(!game||game.state!=='ready')return;
  game.state='charging';game.input=id;game.held=0;game.power=0;
  game.ui.status.textContent='蓄力中';CampusSound.unlock();
}
function cancel(){
  if(game&&game.state==='charging'){game.input=null;game.state='ready';game.ui.status.textContent='准备投篮';game.power=0;}
}
function release(id){if(game&&game.input===id&&game.state==='charging')shoot(game.power);}
function offset(x){return Math.abs(x)<.087?0:x-Math.sign(x)*.06;}

function shoot(power=.66){
  if(!game||game.state==='flying')return false;
  const g=game,p=g.ball.position;
  g.power=clamp(Number.isFinite(power)?power:.66,0,1);
  const delta=g.power-.66,aimDist=DIST+delta*Math.abs(delta)*(delta<0?5.85/(1+4*delta*delta):6+300*delta*delta);
  const t=1.075+.095*delta;p.set(-g.hand,1.681,.70);
  g.v.set((-offset(g.aim)-p.x)/t,(RIM-p.y)/t+.5*G*t,(aimDist-p.z)/t);
  g.state='flying';g.input=null;g.flight=0;g.carry=0;g.metal=-1;g.scored=false;g.ground=false;g.out=false;g.shots++;
  g.ui.status.textContent='出手';g.ui.tip.textContent='';g.ui.count.textContent=g.made+' / '+g.shots;
  g.ui.ret.hidden=true;audio('release');return true;
}
function contact(g){
  if(g.flight-g.metal>.064){audio('rim');g.metal=g.flight;}
}
function step(g,h){
  const v=g.v,p=g.ball.position,before=p.y;
  g.flight+=h;
  p.addScaledVector(v,h);p.y-=.5*G*h*h;v.y-=G*h;
  g.ball.rotation.x-=h*8;g.ball.rotation.y+=h*.53;
  const board=DIST+.375-.055/2;
  if(p.z>board-R&&p.z<board+R&&v.z>0&&Math.abs(p.x)<.905+R*.67&&p.y>2.9-R*.61&&p.y<3.959+R*.61){
    p.z=board-R;v.z*=-.61;v.x*=.86;v.y*=.85;contact(g);
  }
  if(!g.scored){
    const u=p.z-DIST,rad=Math.hypot(u,p.x),dy=p.y-RIM;
    const m=Math.hypot(rad-RR,dy);
    if(m<R+RT&&m>1e-6&&rad>1e-6){
      const s=(rad-RR)/(rad*m),nx=p.x*s,ny=dy/m,nz=u*s;
      const push=R+RT-m+.0002;
      p.x+=push*nx;p.y+=push*ny;p.z+=push*nz;
      const norm=v.x*nx+v.y*ny+v.z*nz;
      if(norm<0){
        v.x-=1.60*norm*nx;v.y-=1.60*norm*ny;v.z-=1.60*norm*nz;
        v.multiplyScalar(.92);contact(g);
      }
    }
    if(!g.out&&before>=RIM&&p.y<RIM&&v.y<0&&Math.hypot(p.z-DIST,p.x)<RR-R*.80){
      g.scored=true;g.made++;g.streak++;g.v.x*=.09;g.v.z*=.09;g.v.y*=.77;
      audio('swish');g.ui.count.textContent=g.made+' / '+g.shots;
      g.ui.status.textContent=g.streak>1?'连中 '+g.streak+' 球！':'进球！';
      g.ui.tip.textContent=g.metal>=0?'擦筐入网':'空心入网';
      if(typeof g.onScore==='function')g.onScore(g.made,g.shots);
      if(game!==g)return;
    }
  } else if(p.y>RIM-.44){
    const damp=Math.pow(.985,h*240);p.x*=damp;p.z=DIST+(p.z-DIST)*damp;
  }
  if(!g.out&&!g.scored&&((p.y<2.58&&v.y<0&&g.flight>.82)||g.flight>2.15)){
    g.out=true;g.streak=0;g.ui.status.textContent='再试一次';
    g.ui.tip.textContent=Math.abs(g.aim)>.148?'方向稍偏，试着对准篮圈':g.power<.66?'稍微多蓄一点力':'下次早一点松开';
  }
  if(p.y<R+.014&&v.y<0){
    if(v.y<-.53)audio('bounce',Math.min(1,-v.y/7));
    p.y=R+.014;v.y*=-.64;v.x*=.72;v.z*=.72;
    if(!g.ground){g.ground=true;g.bounceTime=g.flight;}
  }
}
function update(dt){
  const g=game;if(!g)return;
  dt=clamp(dt||0,0,.16);g.time+=dt;
  if(g.state==='flying'){
    g.carry+=dt;while(g.carry>=1/300){step(g,1/300);g.carry-=1/300;if(game!==g)return;}
    if((g.ground&&g.flight-g.bounceTime>.86)||g.flight>3.12){
      g.state='ready';g.power=0;g.ui.ret.hidden=false;g.ui.status.textContent='再来一球';g.ui.tip.textContent='对准篮筐，在金色区松开';
    }
  }
  if(g.state!=='flying'){
    const right=g.keys.has('KeyD')||g.keys.has('ArrowRight'),left=g.keys.has('KeyA')||g.keys.has('ArrowLeft');
    aim(g.aim+(Number(right)-Number(left))*.625*dt);
    const t=g.reticle.set(PX-offset(g.aim),FLOOR+RIM,-PY+DIST).project(g.camera);
    g.ui.ret.style.left=((1+t.x)*50)+'%';g.ui.ret.style.top=((1-t.y)*50)+'%';g.ui.ret.classList.toggle('ready',Math.abs(offset(g.aim))<.092);
    if(g.state==='charging'){g.held+=dt;g.power=1-Math.abs((g.held*.86)%2-1);}
    const y=g.state==='charging'?Math.min(1,g.held*3.66):0;
    const p=g.ball.position;p.lerp(g.reticle.set(-g.hand-.028*g.aim,1.58+.101*y+.008*Math.sin(g.time*2.2),.70),1-Math.exp(-dt*14));
    if(p.z>1.65||Math.abs(p.y-1.65)>.66)p.copy(g.reticle);
    g.ball.rotation.y+=dt*.17;
  }
  const follow=g.state==='flying'?Math.sin(Math.PI*Math.min(1,g.flight/1.11))**2:0;
  if(g.track!==follow){g.track=follow;g.camera.lookAt(PX,FLOOR+2.69+follow*.64,-PY+DIST);g.camera.updateMatrixWorld();}
  if(g.shown!==g.power){
    g.shown=g.power;const q=(g.power*100).toFixed(2)+'%';g.ui.fill.style.width=q;g.ui.marker.style.left=q;
  }
  const p=g.ball.position;
  g.disk.position.set(p.x,.021,p.z);g.disk.scale.setScalar(.43+p.y*.18);
  g.disk.material.opacity=.69/(1+p.y*.95);
}
window.Hoops=Object.freeze({start,exit,update,shoot,aim,get active(){return !!game;},get stats(){return stats();},spot:{x:PX,y:PY},rim:{x:PX,y:PY-DIST,z:RIM+FLOOR}});
})();

