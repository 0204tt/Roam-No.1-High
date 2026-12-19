/* 漫游一中 · 西操场 100 米 | real 100 m home straight from sports._oval, Blender metres.
   start hands off input and locomotion to the host; update receives seconds and XY north-up. */
(function(){
'use strict';
const spot=Object.freeze({x:-190.71,y:740/2.6+Math.PI*18.4,yaw:Math.PI});
const ENTRY='pdyz.west.sprint.v1',HALF=2.65,PERIOD=1.28;
let active=null,sessionBest=Infinity;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const fx=k=>window.CampusSound?.play?.(k);
function record(){
 try {const best=Number(localStorage.getItem(ENTRY));if(best>0&&isFinite(best))sessionBest=Math.min(sessionBest,best)}catch(e){}
 return sessionBest;
}
function build(T,scene){
 const root=new T.Group();root.name='西操场 · 百米';root.position.set(spot.x,.139,-spot.y);scene.add(root);
 const pine=0x123e36,ivory=0xfff8e5,gold=0xffc65d;
 const batches=new Map();
 function bar(c,x,y,z,sx,sy,sz,yaw=0){
  const tmp=new T.Object3D();
  tmp.position.set(x,y,z);tmp.rotation.y=yaw;tmp.scale.set(sx,sy,sz);tmp.updateMatrix();
  if(!batches.has(c))batches.set(c,[]);
  batches.get(c).push(tmp.matrix);
 }
 // Bold edge flags beside the run, never centered on the player's route.
 function board(text,x,y,z,w,h,color,ink,fs){
  const canvas=document.createElement('canvas');
  canvas.width=Math.round(256*w/h);canvas.height=256;
  let ctx=canvas.getContext('2d');
  ctx.fillStyle=color;ctx.fillRect(0,0,canvas.width,256);
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=ink;
  ctx.font='bold '+fs+'px "Microsoft YaHei", sans-serif';ctx.fillText(text,canvas.width/2,133,canvas.width*.91);
  const texture=new T.CanvasTexture(canvas);texture.colorSpace=T.SRGBColorSpace;
  texture.anisotropy=4;
  let sign=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:texture,toneMapped:false}));
  sign.position.set(x,y,z);sign.rotation.y=Math.PI;root.add(sign);
 }
 for(const s of [-1,1]){
  // Amber racing edge; white dashes every 5 m.
  bar(gold,s*HALF,.012,50,.080,.016,100);
  for(let m=5;m<100;m+=5){
   bar(ivory,s*(HALF-.18),.018,m,.4,.014,.11);
   if(m%25===0)continue;
   for(const d of [-1,1])bar(gold,d*.20,.017,m,.13,.018,.65,-d*.75);
  }
  for(const m of [0,25,50,75,100]){
   const h=m===100?4.02:1.54,x=s*(HALF+.04);
   bar(pine,x,h*.5,m,.126,h,.142);
   bar(gold,x,h-.08,m,.154,.16,.156);
   bar(gold,x,.33,m,.148,.22,.158);
   bar(pine,x,.054,m,.44,.105,.44);
   if(m&&m<100){
    bar(gold,x+(.4*s),1.42,m-.058,.928,.53,.068);
    board(m+' m',x+.4*s,1.42,m-.096,.88,.48,'#123e36','#fff8e5',138);
   }
  }
 }
 for(const m of [0,25,50,75])bar(m?gold:ivory,0,.019,m,HALF*2,.012,m?.065:.17);
 for(let i=0;i<20;i++)for(let j=0;j<2;j++)bar((i+j)%2?pine:ivory,HALF*((i+.5)/10-1),.023,100+j*.263,HALF/10,.018,.263);
 bar(pine,0,3.6,100,HALF*2+.28,.91,.159);bar(gold,0,3.137,100,HALF*2+.28,.067,.167);
 board('终 点  /  FINISH',0,3.6,99.916,4.65,.8,'#123e36','#fff8e5',153);
 for(const side of [-1,1])for(let k=0;k<3;k++)bar(gold,side*(2.32+k*.13),3.6,99.911,.065,.58,.022);
 for(const [color,matrices] of batches){
  const m=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshBasicMaterial({color,toneMapped:false}),matrices.length);
  matrices.forEach((mat,i)=>m.setMatrixAt(i,mat));m.instanceMatrix.needsUpdate=true;root.add(m);
 }
 return root;
}
function makeUI(){
 const host=document.createElement('div');host.id='pd-sprint';
 const shadow=host.attachShadow({mode:'open'});
 shadow.innerHTML='<style>'+
 ':host{all:initial;position:fixed;inset:0;z-index:99998;pointer-events:none;color:#fffae9;font:500 14px/1.4 "Microsoft YaHei",sans-serif;--g:#ffc971;--bg:#0b302aea;--p:#fffae9;user-select:none;-webkit-user-select:none}'+
 '*{box-sizing:border-box}#hud{position:absolute;top:max(24px,env(safe-area-inset-top));left:50%;transform:translateX(-50%);border-radius:18px;min-width:280px;width:min(358px,92vw);padding:13px 18px 14px;background:var(--bg);box-shadow:0 8px 34px #0926202b;border:1px solid #ffedbf36}'+
 '.row{display:flex;align-items:center;justify-content:space-between;gap:12px}.tag{letter-spacing:.13em;color:var(--g);font-weight:700}.pb{font-size:12px;color:#f1f3e6c9;font-variant-numeric:tabular-nums}.time{font:700 30px/1.32 "Consolas",monospace;letter-spacing:-.03em}.time small{font-size:17px}#distance{font:600 16px "Consolas",monospace}.dim{color:#fffae98c;font-size:13px}'+
 '.track{background:#7193816b;height:4px;position:relative;overflow:hidden;border-radius:4px;margin:5px 0 2px}.track:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent 0 98%,#0b302a 98% 100%) 0 0/25% 100%}#bar{height:100%;width:0;background:var(--g)}'+
 '#cue{position:absolute;top:34%;left:50%;transform:translateX(-50%);text-align:center;color:var(--p);text-shadow:0 3px 26px #0b2822b5;white-space:nowrap}#title{font:800 clamp(40px,6.5vw,90px)/1.1 "Microsoft YaHei",sans-serif;letter-spacing:.05em}#cue em{display:inline-block;font-size:15px;line-height:1.55;font-style:normal;margin-top:13px;border-radius:12px;padding:6px 15px;background:var(--bg);color:var(--g)}'+
 '#rhythm{position:absolute;left:50%;transform:translateX(-50%);bottom:max(17%,96px);text-align:center;font-size:13px;letter-spacing:.06em;min-width:258px;padding:12px 18px;border:1px solid #fff4;border-radius:14px;background:var(--bg);pointer-events:auto;touch-action:none;color:var(--p);font-family:inherit;cursor:pointer}#rhythm:focus-visible{outline:2px solid var(--g)}'+
 '.beat{height:7px;position:relative;margin:0 5px 11px;border-radius:10px;background:#c7edca47}.zone{position:absolute;inset:0 38%;background:var(--g);border-radius:8px}#dot{position:absolute;top:-5px;left:0;transform:translateX(-50%);width:6px;height:17px;background:#fff;border-radius:4px;box-shadow:0 0 0 2px #06242666}'+
 '#rhythm.hit{background:#f5c576;color:#10332c}#rhythm.hit .beat{background:#133d3566}#rhythm.hit .zone{background:#0d3e36}.skip{opacity:.82}'+
 '@media(max-width:680px){#hud{top:calc(env(safe-area-inset-top) + 66px);width:min(284px,84vw);padding:9px 14px}.time{font-size:25px}#rhythm{bottom:25%}#cue em{font-size:13px}#title{font-size:45px}}'+
 '@media(max-height:510px){#hud{top:10px;width:270px;padding:4px 12px}#title{font-size:38px}#rhythm{bottom:12%;padding:8px 16px}.time{font-size:20px}}'+
 '</style>'+
 '<div id="hud"><div class="row"><span class="tag">西操场 · 100 米</span><span id="best" class="pb"></span></div><div class="row"><span class="time"><span id="time">0.00</span> <small>s</small></span><span><b id="distance">0</b><span class="dim"> / 100 m</span></span></div><div class="track"><div id="bar"></div></div></div>'+
 '<div id="cue"><div id="title">3</div><em id="tip">准备起跑</em></div>'+
 '<button type="button" id="rhythm" aria-label="节拍加速"><div class="beat"><span class="zone"></span><span id="dot"></span></div><span id="hint"></span></button>';
 document.body.append(host);
 const els={host};
 for(const key of ['best','time','distance','bar','cue','title','tip','rhythm','dot','hint'])els[key]=shadow.getElementById(key);
 return els;
}

function cue(g,title,tip=''){
 const ui=g.ui;ui.cue.hidden=!title;
 if(ui.title.textContent!==title)ui.title.textContent=title;
 if(ui.tip.textContent!==tip)ui.tip.textContent=tip;
}
function showBest(g){
 g.ui.best.textContent=Number.isFinite(g.best)?'个人最佳   '+g.best.toFixed(2)+' s':'首次挑战';
}
function start(scene,onExit){
 if(active)exit();
 const T=window.THREE;
 const g=active={ui:makeUI(),scene,root:build(T,scene),onExit,phase:'wait',best:record(),countdown:3,elapsed:0,progress:0,boost:1,lastBeat:-1,bonus:0,signal:'',signed:0,feedback:0,hold:0};
 const touch=!!window.matchMedia?.('(pointer: coarse)').matches;
 g.help=touch?'白标进入金色区时，点此加速':'白标进入金色区时，按空格加速';
 g.ui.hint.textContent=g.help;
 g.wait=touch?'前推摇杆，冲向终点':'按住 W + Shift，冲向终点';
 showBest(g);cue(g,'3',g.wait);
 g.key=e=>{
  if(e.code!=='Space'&&e.key!==' ')return;
  e.preventDefault();e.stopImmediatePropagation();
  if(!e.repeat)tap();
 };
 window.addEventListener('keydown',g.key,true);
 g.ui.rhythm.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();tap()});
 g.ui.rhythm.addEventListener('click',e=>{e.preventDefault();e.stopPropagation()});
 fx('click');
}
function tap(){
 const g=active;
 if(!g||g.phase!=='run')return;
 const t=g.elapsed/PERIOD,i=Math.floor(t),q=Math.abs(t-i-.5);
 if(g.lastBeat===i)return;
 g.lastBeat=i;g.feedback=.49;
 if(q<=.12){
  const sharp=q<=.055;
  g.bonus=sharp?.35:.22;
  g.signed=g.elapsed+1.02;
  g.signal=sharp?'完美节拍  ·  速度 +35%':'节拍命中  ·  速度 +22%';
  g.ui.rhythm.className='hit';
  fx('click');
 }else{
  g.signal=t-i<.5?'早了一点，等下一拍':'晚了一点，等下一拍';
  g.ui.rhythm.className='skip';
 }
 g.ui.hint.textContent=g.signal;
}
function update(dt,x,y){
 const g=active;if(!g||!(dt>=0)||!Number.isFinite(dt+x+y))return;
 const ui=g.ui;
 if(g.phase==='wait'){
  const old=Math.ceil(g.countdown);
  g.countdown-=dt;
  if(g.countdown>1e-6){
   const n=Math.ceil(g.countdown-1e-6);
   if(n<old&&ui.title.textContent!==String(n)){fx('click');cue(g,String(n),g.wait)}
   return;
  }
  g.phase='run';cue(g,'跑！',g.wait);fx('bell');return;
 }
 if(g.phase==='done'){
  g.hold-=dt;
  if(g.hold<=0)finish({time:g.elapsed,best:g.best});
  return;
 }
 const prev=g.progress;g.progress=spot.y-y;
 const offset=x-spot.x;
 // Crossing the finish line out of bounds is not a completed run.
 const onTrack=Math.abs(offset)<=HALF;
 if(g.progress>=100&&prev<100&&onTrack){
  let t=prev<100?clamp((100-prev)/Math.max(1e-8,g.progress-prev),0,1):1;
  g.elapsed=Math.max(.01,g.elapsed+dt*t);
  const pb=g.elapsed<g.best;
  g.phase='done';g.boost=1;g.hold=1.85;
  g.best=Math.min(g.elapsed,g.best);sessionBest=g.best;
  if(pb)try{localStorage.setItem(ENTRY,String(g.best))}catch(e){}
  showBest(g);ui.distance.textContent='100';ui.bar.style.width='100%';
  ui.time.textContent=g.elapsed.toFixed(2);ui.rhythm.hidden=true;
  cue(g,g.elapsed.toFixed(2)+' s',pb?'新的个人最佳！':'冲线成功！');fx('win');
  return;
 }
 g.elapsed+=dt;g.feedback-=dt;
 g.boost=1+(onTrack?g.bonus*clamp((g.signed-g.elapsed)*5,0,1):0);
 ui.time.textContent=g.elapsed.toFixed(2);ui.distance.textContent=String(clamp(Math.floor(g.progress),0,99));
 ui.bar.style.width=clamp(g.progress,0,99.95)+'%';
 if(g.progress>=100)cue(g,'折返','请从终点线前跑过拱门');
 else if(!onTrack)cue(g,offset>0?'→':'←','回到金色跑道线内');
 else if(g.progress<-.8)cue(g,'转身','朝南跑向终点');
 else if(g.elapsed>.54)cue(g,'');
 const t=g.elapsed/PERIOD;
 ui.dot.style.left=(100*(1-Math.abs(t%2-1)))+'%';
 if(g.feedback<=0&&ui.hint.textContent!==g.help){ui.hint.textContent=g.help;ui.rhythm.className=''}
}
function finish(result){
 const g=active;if(!g)return;
 active=null;
 window.removeEventListener('keydown',g.key,true);
 g.ui.host.remove();g.scene.remove(g.root);
 g.root.traverse(o=>{
  if(o.isInstancedMesh)o.dispose?.();
  o.geometry?.dispose();o.material?.map?.dispose();o.material?.dispose();
 });
 g.onExit?.(result);
}
function exit(){finish(null)}
window.Sprint=Object.freeze({start,spot,update,exit,get active(){return !!active},get frozen(){return !!active&&active.phase!=='run'},get boost(){return active?.boost??1}});
})();
