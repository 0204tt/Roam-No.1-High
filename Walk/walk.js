'use strict';
(async function(){
 const $=s=>document.querySelector(s),T=THREE,nav=WalkNav,S=CampusSound,pi=Math.PI,rad=pi/180,canvas=$('#view');
 const icons={
 audio:'M11 4 5 9H2v6h3l6 5ZM15 8a6 6 0 0 1 0 8m3-11a10 10 0 0 1 0 14',mute:'M11 4 5 9H2v6h3l6 5ZM16 9l6 6m-6 0 6-6',
 wide:'M3 9V4h6m6 0h6v5m0 6v5h-6M9 20H3v-5',help:'M12 22A10 10 0 1 0 12 2a10 10 0 0 0 0 20ZM9 9a3 3 0 1 1 5 2c-1 .8-2 1.1-2 3m0 3h.01',
 cam:'M4 6h3l2-3h6l2 3h3a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2ZM12 17a4 4 0 1 0 0-8 4 4 0 1 0 0 8Z',
 sun:'M12 17a5 5 0 1 0 0-10 5 5 0 1 0 0 10ZM12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.6 1.6M18.4 18.4 20 20M4 20l1.6-1.6M18.4 5.6 20 4',
 map:'m3 5 6-2 6 2 6-2v16l-6 2-6-2-6 2Zm6-2v16m6 2V5',close:'M5 5l14 14M19 5 5 19',check:'m4 12 5 5L20 6'
 };
 const icon=n=>'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+icons[n]+'"/></svg>';
 const save=(k,v)=>{try{localStorage.setItem('pdyz.walk.'+k,JSON.stringify(v))}catch{}};
 const read=(k,v)=>{try{return JSON.parse(localStorage.getItem('pdyz.walk.'+k))??v}catch{return v}};
 const show=(id,flag)=>$(id).hidden=!flag;
 const set=(id,html)=>{if($(id).innerHTML!==html)$(id).innerHTML=html};
 const clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+t*(b-a);
 const touch=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>0;
 document.body.classList.toggle('touchUI',touch);
 let muted=read('mute',false),light=0,eco=read('eco',matchMedia('(pointer:coarse)').matches),state='load',introT=0,savedLock=false;
 let sense=clamp(+read('sense',1.45)||1.45,.3,3.2);
 const player={x:12.8,y:-115.5,z:1.71,yaw:-.17,pitch:.019,speed:0},held=new Set(),stick={x:0,y:0};
 let time=0,step=0,focus=null,nearest=null,guide=null,toastTimer,prevAction='',fadeBusy=false,chosen=0;
 const idN=n=>String(n+1).padStart(2,'0');
 const plan=new Image();plan.src=IMGS.plan;
 const places=[
 // id, title, interaction position, look-at heading, pitch, range, verb, description
 ['gate','南门外 · 校名石',12.8,-115.5,-6,1,27,'领取校园手记','从门外起步，穿过校名石右侧的入口进入校园，绕过五星花坛。水池边、竹风报告厅和操场都留有一枚印章。'],
 ['flag','五星花坛',12.8,-66.4,-30,19,16,'仰望旗帜','花坛尽头是升旗台。按 E 拉近镜头看风中的国旗，移动即可恢复漫游。'],
 ['pool','涌泉广场',1,-19,0,4,15,'开启喷泉','在白色群雕前试着开启水花，再按一次可以关掉。'],
 ['class','南区教学楼',-22,39,0,17,14,'听下课铃','三座教学楼一栋比一栋向后退。站在楼前，听一遍课间铃。'],
 ['garden','馨园月洞门',-148,-25,1,1,11,'拾取一枚秋叶','穿过圆形月洞门，红瓦亭和林间小道就在前面。'],
 ['hoop','篮球场',Hoops.spot.x,Hoops.spot.y,180,12,14,'挑战罚球','用 A、D 微调瞄准，按住空格或鼠标左键蓄力，在金色区松开。投中一次收集印章。'],
 ['run','田径场',Sprint.spot.x,Sprint.spot.y,180,-3,17,'百米计时','在西直道起跑。按住 W 和 Shift 向前跑，跟着节拍按空格提速，冲过终点收集印章。'],
 ['hall','竹风报告厅',-9.4,168.1,-97,12,15.5,'补全墙上金字','走进两座德源楼之间的小院，面朝西边低矮的报告厅，看看砖墙上的两行金字。'],
 ['deyuan','德源楼 · 一层连廊',20.31,159.91,-92.2,-1.3,10.8,'在连廊内留影','从东门进入，左边有咖啡角和藤椅，右边是展板。沿灰色地砖向西走，穿过玻璃门就是报告厅内院。'],
 ['luo','罗竹风像',39.1,211.08,90,0,10.5,'献上一束白菊','沿北区路口走进东园，在刻有「春华秋实」的影壁前，可以看到朝西的罗竹风坐像。'],
 ['liu','刘谦初纪念广场',150.05,187.34,-95,0,15.5,'敬献鲜花','水杉路以西，沿林间小路走到圆形纪念广场，从东侧走近朝东的刘谦初像，献上一束花。'],
 ['marker','永进无止',131.1,146.3,-26,0,10,'读石刻，切换时光','沿刘谦初纪念广场南面的绿带走到小路边。读一读石上的四个字，看看夕照。'],
 ['cedar','水杉路',155,-37,0,6,19,'收藏秋日明信片','东湖西岸的树荫里，水杉排成两列。找个喜欢的角度，把眼前的风景拍成明信片。'],
 ['bridge','三孔石桥',172,87.1,137,-5,14,'听水，看湖','过桥向北是艺术楼，向南能看到东湖。站定片刻，听听水声。'],
 ['food','西餐厅',-22,249.42,-90,9,11.6,'进入西餐厅','操场东侧，顺着西餐厅门前的台阶进去。向北拐弯，另一边是北餐厅。'],
 ['art','艺术楼',183,101,0,14,11,'弹一段旋律','沿着东岸石阶走近艺术楼。试试在这里演奏一段自己的课间旋律。']
, ...otherStops ].map(([id,n,x,y,yaw,pitch,r,act,desc],i)=>({id,n,x,y,yaw:yaw*rad,pitch:pitch*rad,r,act,desc,i}));
 await nav.ready;
 for(const p of places)[p.x,p.y]=nav.nearest(p.x,p.y);
 let glassShot=null,atDesk=false,aisle=null;
 const glassViews={gable:[1.70,29.4,0,.343023,.09635],avenue:[2.05,29,.08,-1.16829688044,.027823106],spire:[1.95,18.35,.054,2.443154117,.261553122]};
 let room=null,seat=null,crouched=false,lap=null,route=[],routeKey='',lastNav=-99;
 const stamps=new Set(read('stamps',[]).filter(id=>places.find(a=>a.id===id)));
 function toast(msg,ms=2500){clearTimeout(toastTimer);$('#toast').textContent=msg;show('#toast',true);toastTimer=setTimeout(()=>show('#toast',false),ms)}
 function sound(v){muted=v;save('mute',v);if(muted||state!=='load')S.mute(muted);$('#sound').innerHTML=icon(v?'mute':'audio');$('#sound').setAttribute('aria-label',v?'打开声音':'静音')}
 sound(muted);$('#sound').onclick=()=>{S.unlock();sound(!muted);S.play('click')};
 $('#wide').innerHTML=icon('wide');$('#camera').innerHTML=icon('cam');$('#help').innerHTML=icon('help');
 async function full(){try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{toast('可用 F11 切换浏览器全屏')}}
 $('#wide').onclick=full;
 function report(v,s){$('#statusLabel').textContent=s;$('#pct').textContent=v+'%';$('#bar b').style.width=v+'%'}
 const app=await openCampus(canvas,report,eco),{scene,camera,renderer}=app;
 const pos=camera.position;
 const rig=createCampusRig(app,nav,player);
 let third=false;
 function syncView(){
    $('#perspective span').textContent=third?'第三人称':'第一人称';
    $('#perspective').title='切换至'+(third?'第一人称':'第三人称')+' · G';
    $('#perspective').setAttribute('aria-pressed',String(third));
    document.body.dataset.view=third?'third':'first'
 }
 function changeView(){
   if(!['walk','room'].includes(state)||fadeBusy)return;
   if(atDesk)desk();
   if(rig.calling)rig.hang();
   crouched=false;glassShot=null;third=!third;syncView();
   rig.refresh();walkCamera(0);toast(third?(touch?'第三人称 · 拖动画面环顾':'第三人称 · 移动鼠标环顾，按 G 切回'):'第一人称 · 低头可看见校服',1550)
 }
 function jump(){
   if(!['walk','room'].includes(state)||fadeBusy)return;
   if(atDesk){desk();return}
   if(crouched){crouched=false;return}
   if(!rig.calling){glassShot=null;rig.jump()}
 }
 $('#perspective').onclick=changeView;$('#jump').onpointerdown=e=>{e.preventDefault();jump()};
 syncView();
 const lock=()=>!touch&&document.pointerLockElement===canvas;
 function capture(){
    if(touch||lock()||!canvas.requestPointerLock)return;
    try{canvas.requestPointerLock()?.catch(()=>{})}catch{}
 }
 function resetKeys(){
   held.clear();stick.x=stick.y=0;$('#stick i').style.transform='';player.speed=0;
 }
 function release(){if(lock())document.exitPointerLock();resetKeys()}
 const dial=$('#timeSlider'),panel=$('#skyPanel'),timeBtn=$('#light');
 const presets=[...document.querySelectorAll('#timeSteps button')];
 const timeText=m=>String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0');
 const period=m=>m<300?'深夜':m<355?'拂晓':m<430?'晨曦':m<540?'清晨':m<690?'上午':m<795?'正午':m<977?'午后':m<1020?'斜阳':m<1089?'落日':m<1155?'暮色':m<1350?'夜晚':'深夜';
 function tuneSky(m){
   light=clamp(Math.round(m),0,1439);
   const view=Object.keys(glassViews).find(k=>glassShot===glassViews[k]);
   app.setMinute(light,view||null);
   const label=period(light),clock=timeText(light);
   set('#clockTime',clock);set('#clockPeriod',label);
   dial.value=light;dial.setAttribute('aria-valuetext',clock+' '+label);
   timeBtn.setAttribute('aria-label','调整校园时间，当前'+clock+' '+label);
   set('#light',icon('sun')+'<span>'+label+'  '+clock+'</span><svg class="arrow" viewBox="0 0 16 16"><path d="m3 6 5 5 5-5"/></svg>');
   for(const el of presets)el.setAttribute('aria-pressed',period(+el.dataset.at)===label?'true':'false')
 }
 function showTime(active){
   show('#skyPanel',active);timeBtn.setAttribute('aria-expanded',String(active));
   if(active){release();if(!touch)dial.focus({preventScroll:true})}
   else if(panel.contains(document.activeElement))document.activeElement.blur()
 }
 function toggleTime(){showTime(panel.hidden);S.play('click')}
 $('#skyClose').innerHTML=icon('close');
 $('#skyClose').onclick=()=>showTime(false);
 dial.oninput=()=>tuneSky(+dial.value);
 for(const el of presets)el.onclick=()=>{tuneSky(+el.dataset.at);S.play('click');if(!touch)dial.focus({preventScroll:true})};
 $('#sunView').onclick=()=>{
   if(state!=='walk')return;
   showTime(false);tuneSky(1038);
   go({x:25,y:1,yaw:Math.atan2(-42,-6),pitch:.101});
   hud();S.play('click');toast('涌泉广场 · 按 T 微调夕阳，按 P 拍照',2400)
 };
 document.addEventListener('pointerdown',e=>{
   if(!panel.hidden&&!panel.contains(e.target)&&!timeBtn.contains(e.target))showTime(false)
 },true);
 tuneSky(900);
 function paintBook(){$('#book').innerHTML=icon('map')+'地图 · '+stamps.size+' / '+places.length}
 function reward(p,msg){
   let fresh=!stamps.has(p.id);
   if(fresh){stamps.add(p.id);save('stamps',[...stamps]);paintBook();if(stamps.size===places.length){S.play('win');toast('集齐了全校 '+places.length+' 枚秋日印章！',4200);return}}
   if(msg||fresh)toast((msg||p.n)+(fresh?'  ·  新印章  '+stamps.size+'/'+places.length:''),2800);
 }
 paintBook();
 function mode(next){
    state=next;const walk=state==='walk',home=state==='home';
    show('#home',home||state==='load');show('#cinema',state==='fly');show('#hud',walk);show('#tools',walk||home);
    show('#camera',walk);show('#light',walk);show('#help',walk);
    show('#touch',(walk||state==='race'||next==='room')&&touch);
    show('#perspective',walk||next==='room');show('#jump',walk||next==='room');
    if(['home','fly','hoop','juggle','kick','race','seat'].includes(next))rig.clear();
    show('#floatingBar',next==='room'||next==='seat');
    show('#quitGame',next==='race');show('#overlay',state==='panel'||state==='map');show('#photoPane',state==='photo');
    if(!walk){showTime(false);show('#toast',false);show('#action',false);prevAction=''}
    document.body.dataset.mode=next;
    if(document.activeElement?.tagName==='BUTTON')document.activeElement.blur();
 }
 function go(p){
    rig.clear();
    const [x,y]=nav.nearest(p.x,p.y);player.x=x;player.y=y;player.z=nav.floor(x,y)+1.65;player.yaw=p.yaw;player.pitch=p.pitch;resetKeys();step=0;
    guide=null;focus=null;radar.last=-5;crouched=false;lap=null;camera.clearViewOffset();
    glassShot=glassViews[p.id]||null;
    app.setMinute(light,glassShot?p.id:null);
    if(glassShot){player.z=glassShot[0];player.yaw=glassShot[3];player.pitch=glassShot[4]}
    walkCamera(0);
 }
 function walkCamera(dt,motion=null){
   let bob=player.speed>.15?.029*Math.sin(step*2):0;
   if(!seat&&!glassShot&&!atDesk)player.z=lerp(player.z,(room?0:nav.floor(player.x,player.y))+(crouched?1.05:1.65),1-Math.exp(-dt*19));
   pos.set(player.x,player.z+bob,-player.y);
   camera.rotation.set(player.pitch,-player.yaw,.0035*Math.sin(step)*Math.min(1,player.speed),'YXZ');
   camera.fov=lerp(camera.fov,(held.has('KeyZ')?39:68)+clamp(player.speed-5,0,6),dt?1-Math.exp(-dt*8):1);
   if(glassShot){
     const w=innerWidth,h=innerHeight,f=Math.min(w/h,2.1);
     camera.fov=glassShot.flag?clamp(14/Math.min(f,1),14,34):clamp(360/pi*Math.atan(18/(Math.max(f,1.05)*glassShot[1])),32,84);
     camera.setViewOffset(w,h,0,-glassShot[2]*Math.min(w,h*2.1),w,h)
   }else if(camera.view?.enabled)camera.clearViewOffset();
   camera.near=room?.066:.168;camera.far=room?.type==='cafe'?93:room?54:2650;camera.updateProjectionMatrix();camera.updateMatrixWorld();
   rig.pose(dt,room,third,motion,seat||atDesk||crouched||glassShot||state==='race')
 }
 // The normal afternoon take is rendered at a fixed frame rate from this
 // very scene, not tied to shader costs or the display's refresh interval.
 // Alternate lighting, portrait and decoder errors use the same live spline.
 const movie=$('#arrival'),flight=window.entryFlight;
 let inTake=false,gateReady=false,serial=0,mediaPos=-1,lastAdvance=0,smoothed=0,ignoreDelta=true;
 function aerial(t=0){flight.pose(camera,t)}
 function resetClock(){smoothed=0;ignoreDelta=true}
 function useTake(){
   const ratio=innerWidth/innerHeight;
   return light===900&&ratio>=1.22&&ratio<=2.16&&movie.hasAttribute('src')&&!movie.error;
 }
 function frameTake(t){
   // Match the vertical field of view on both sides of the dissolve.
   // On wide desktop windows reveal the edges of the live gate together,
   // rather than snapping from a cropped 16:9 image to a wider camera.
   const ratio=innerWidth/innerHeight;
   const end=clamp((flight.seconds-t)/.91,0,1);
   const zoom=1+Math.max(0,ratio*9/16-1)*end*end*(3-2*end);
   const transform=zoom>1?'scale('+zoom+')':'';
   if(movie.style.transform!==transform)movie.style.transform=canvas.style.transform=transform;
   // Keep the campus to the right of the title on narrower screens.
   const pan=clamp(1-t/4.7,0,1);
   if(ratio<16/9)movie.style.objectPosition=(50+19*pan*pan*(3-2*pan))+'% 50%';
 }
 function warmGate(t){
   go(places[0]);app.draw(t,0);gateReady=true;
 }
 function cover(){
   // Let the decoder hold frame zero as the cover. Compile the gate and its
   // shadows behind it BEFORE starting the clock, not mid-descent.
   gateReady=false;
   if(useTake()&&!movie.seeking&&movie.currentTime<.001&&movie.readyState>=2){
     frameTake(0);movie.style.opacity='1';
     warmGate(time+flight.seconds);
   }else{
     movie.style.opacity='0';movie.style.transform=canvas.style.transform='';
     aerial();app.draw(time,.016)
   }
 }
 function restartCover(){
   release();mode('home');guide=null;
   if(useTake()&&movie.currentTime>0)movie.currentTime=0;
   cover()
 }
 for(const event of ['loadeddata','seeked','error'])movie.addEventListener(event,()=>{
   if(state==='home'&&(!gateReady||movie.error))cover()
 });
 function stopTake(){
   ++serial;inTake=false;movie.pause();movie.style.opacity='0';
   movie.style.transform=canvas.style.transform=''
 }
 function live(){
   stopTake();resetClock();
   // Set a stable render budget once. Avoid reallocating the framebuffer mid-shot.
   app.density(Math.min([1,.84,.7][resStep],Math.sqrt(870000/Math.min(eco?920000:2000000,innerWidth*innerHeight*devicePixelRatio**2))));
   aerial(introT)
 }
 function playTake(){
   const attempt=++serial;inTake=true;lastAdvance=performance.now();
   const recover=()=>{if(attempt===serial&&state==='fly')live()};
   try{movie.play().catch(recover)}catch{recover()}
 }
 const begin=(skip=false)=>{
   if(state!=='home')return;
   S.unlock();S.play('page');capture();introT=0;resetKeys();
   if(skip){land();return}
   mode('fly');resetClock();mediaPos=-1;
   if(useTake()){
      if(movie.currentTime>0)movie.currentTime=0;
      playTake();
   }else live();
 };
 function land(){
   const restore=state==='fly'&&!inTake;
   stopTake();
   if(restore)app.density([1,.84,.7][resStep]);
   fpsSum=fpsN=0;coolUntil=time+1.5;
   go(places[0]);mode('walk');hud();toast(touch?'左侧摇杆移动 · 右侧拖动看向四周':'W 向前进校  ·  C 直达教室  ·  M 打开地图',3800)
 }
 document.addEventListener('visibilitychange',()=>{
   resetClock();
   if(inTake){
     if(document.hidden){++serial;movie.pause()}
     else playTake()
   }
 });
 function stepTake(){
   const m=movie.currentTime;
   if(movie.ended){land();return false}
   const now=performance.now();
   if(m>mediaPos+.0001){lastAdvance=now;mediaPos=m}
   if(movie.error||now-lastAdvance>1250){live();return false}
   if(movie.readyState>=2){
     introT=clamp(m/flight.seconds,0,1);frameTake(m);
     const alpha=clamp(Math.min(gateReady?1:m/.21,(flight.seconds-m)/.27),0,1);
     const opacity=String(alpha*alpha*(3-2*alpha));
     if(movie.style.opacity!==opacity)movie.style.opacity=opacity;
     // Only needed if playback began before decoding, or on a resize.
     if(!gateReady&&m>.22)warmGate(time+flight.seconds-m)
   }
   return true
 }
 $('#begin').onclick=()=>begin();$('#skipIntro').onclick=()=>begin(true);$('#skip').onclick=land;
 $('#light').onclick=toggleTime;
 function enterPanel(type,html){
   if(!['panel','map'].includes(state))savedLock=lock();
   release();mode(type);
   $('#modal').className=type==='map'?'atlas':'';$('#modal').innerHTML='<button id="dismiss" aria-label="关闭">'+icon('close')+'</button>'+html;
   $('#modal').scrollTop=0;$('#dismiss').onclick=closePanel;
 }
 function closePanel(){mode(room?'room':seat?'seat':'walk');if(savedLock)capture();S.play('click')}
 $('#overlay').onclick=e=>{if(e.target===$('#overlay'))closePanel()};
 function card(title,txt,actions,sub='平度一中  /  秋日手记'){
   enterPanel('panel','<div class="kicker">'+sub+'</div><h2>'+title+'</h2>'+txt+'<div class="row">'+actions.map(([n],i)=>'<button class="'+(i?'plain':'main')+'">'+n+'</button>').join('')+'</div>');
   $('#modal').querySelectorAll('.row button').forEach((b,i)=>b.onclick=actions[i][1])
 }
 const plane=(x,y)=>[(x+4)/537.037+.5,.5-(y-143)/580];
 const mark=(x,y)=>{let [u,v]=plane(x,y);return 'left:'+100*u+'%;top:'+100*v+'%'};
 const dist=p=>Math.hypot(player.x-p.x,player.y-p.y);
 function openMap(index){
   if(state==='map'){closePanel();return}if(lap){lap=null;guide=null}
   if(typeof index!=='number')index=guide&&guide.i>=0?guide.i:(nearest?.i??0);
   S.play('page');
   let zone=0,pick=guide?.id==='drop'?guide:places[index];
   enterPanel('map','<div><div id="mapPhoto"><img alt="平度一中正射图 · 上北下南" draggable="false">'+
     places.map(p=>'<button title="'+p.n+'" aria-label="'+p.n+'" class="pin '+(stamps.has(p.id)?'done':'')+'" style="'+mark(p.x,p.y)+'" data-pt="'+p.i+'">'+idN(p.i)+'</button>').join('')+
     '<i id="you" style="'+mark(player.x,player.y)+'"></i><span hidden id="customMark">自由落点</span></div><small id="mapCaption">上北下南 · 蓝点是你。点击地图空白处可自选落点</small></div><div><div class="kicker">校园手记 &nbsp; / &nbsp; '+stamps.size+' 枚印章 · 共 '+places.length+' 枚</div><h2>校园地图</h2>'+
     '<div id="zones">'+zones.map((s,i)=>'<button data-z="'+i+'">'+s+'</button>').join('')+'</div>'+
     '<div id="places">'+places.map(p=>'<button data-pt="'+p.i+'"><b>'+idN(p.i)+'</b>'+p.n+(stamps.has(p.id)?'<i>✓</i>':'')+'</button>').join('')+
     '</div><div id="description"></div><div class="row"><button id="travel" class="main">前往这里</button><button id="entryDoor" class="plain" hidden>到门口</button><button id="trace" class="plain">步行指引</button></div></div>');
   $('#mapPhoto img').src=plan.src;
   const inZone=q=>!zone||(zone===7?glassViews[q.id]:zone===6?roomType[q.id]:placeZone(q.i)===zone);
   // Stack no two controls over each other: preserve the true point with a short leader.
   function layOutPins(){
     if(state!=='map')return;
     const frame=$('#mapPhoto'),scale=frame.clientWidth/537.037;
     if(!scale)return;
     const ordered=[...frame.querySelectorAll('.pin:not([hidden])')].sort((a,b)=>weight(a)-weight(b));
     function weight(el){return el.classList.contains('sel')?0:el.classList.contains('mini')?2:1}
     let placed=[{x:player.x*scale,y:-player.y*scale,r:8}];
     for(let el of ordered){
       const p=places[+el.dataset.pt],ax=p.x*scale,ay=-p.y*scale,r=el.offsetWidth/2;
       let x=ax,y=ay;
       for(let n=1;n<440&&placed.some(o=>Math.hypot(x-o.x,y-o.y)<r+o.r+1.8);n++){
         const angle=(n+p.i)*2.39996323,d=Math.sqrt(n)*1.84;
         x=ax+Math.cos(angle)*d;y=ay+Math.sin(angle)*d;
       }
       placed.push({x,y,r});
       let d=Math.hypot(x-ax,y-ay);
       el.style.translate=(x-ax)+'px '+(y-ay)+'px';
       el.toggleAttribute('data-line',d>r+2);
       el.style.setProperty('--bearing',Math.atan2(ay-y,ax-x)+'rad');
       el.style.setProperty('--leader',Math.max(0,d-r)+'px');
       el.style.setProperty('--edge',r+'px');
     }
   }
   function select(p){
     pick=p;
     if(p.id!=='drop')chosen=p.i;
     $('#customMark').hidden=p.id!=='drop';if(p.id==='drop')$('#customMark').style.cssText=mark(p.x,p.y);
     $('#modal').querySelectorAll('[data-pt]').forEach(el=>{
       const a=places[+el.dataset.pt],on=p===a,listed=!!inZone(a);
       el.classList.toggle('sel',on);el.hidden=!listed;
       if(el.classList.contains('pin'))el.classList.toggle('mini',zone===0&&!on&&![0,2,4,5,6,7,9,10,12,13,17,32,37].includes(a.i));
     });
     layOutPins();
     $('#zones').querySelectorAll('button').forEach(el=>el.classList.toggle('chosen',+el.dataset.z===zone));
     let el=$('#places .sel'),sc=$('#places');if(el)sc.scrollTop+=el.getBoundingClientRect().top-sc.getBoundingClientRect().top-.38*sc.clientHeight;
     $('#description').innerHTML='<b>'+p.n+' &nbsp;·&nbsp; '+Math.round(dist(p))+' 米</b><p>'+p.desc+'</p>';
     $('#trace').textContent=guide===p?'取消指引':'步行指引';
     $('#travel').textContent=roomType[p.id]?(roomType[p.id]==='class'?'直接进教室':'直接进入'):'前往这里';
     $('#entryDoor').hidden=!roomType[p.id]
   }
   $('#mapPhoto img').onclick=e=>{
     const r=e.target.getBoundingClientRect();
     let x=clamp((e.clientX-r.left)/r.width*537.037-272.5185,-224,215),y=clamp(433-(e.clientY-r.top)/r.height*580,-121.5,385);
     let [xx,yy]=nav.nearest(x,y);
     select({id:'drop',i:-1,n:'自由落点',x:xx,y:yy,pitch:0,yaw:player.yaw,r:4,desc:'已对齐到附近可行走的地面。选「前往这里」直接抵达，或沿小地图上的金线步行。'});
     $('#customMark').style.cssText=mark(xx,yy);S.play('click')
   };
   $('#modal').querySelectorAll('[data-pt]').forEach(el=>el.onclick=()=>{S.play('click');select(places[+el.dataset.pt])});
   $('#zones').querySelectorAll('button').forEach(el=>el.onclick=()=>{zone=+el.dataset.z;S.play('click');select(pick.i>=0&&inZone(pick)?pick:places.find(inZone))});
   select(pick);$('#mapPhoto').reflow=layOutPins;
   $('#trace').onclick=()=>{guide=guide===pick?null:pick;routeKey='';closePanel();toast(guide?'跟随小地图金线前往 '+guide.n:'已关闭步行指引')};
   $('#travel').onclick=()=>visit(pick,!!roomType[pick.id]);
   $('#entryDoor').onclick=()=>visit(pick,false);
 }
 function visit(p,inside){
    if(fadeBusy||!['walk','map'].includes(state))return;
    S.unlock();if(state==='map')closePanel();resetKeys();
    fadeBusy=true;$('#fade').classList.add('on');
    setTimeout(()=>{
      try{
        go(p);hud();
        if(inside)enterRoom(p);
        else toast('已到达 · '+p.n+(p.id==='drop'?'':touch?'　点击下方互动':'　按 E 互动'),1750);
      }finally{$('#fade').classList.remove('on');fadeBusy=false}
    },188)
 }
 $('#toClass').onclick=()=>visit(places[50],true);
 $('#book').onclick=$('#mini').onclick=()=>openMap();
 function handbook(){
   let list=[['W A S D','前后左右移动'],['鼠标 / 方向键','环顾四周'],['G / 空格','切换第一、第三人称 / 跳跃'],['Shift / Z','快跑 / 按住变焦'],['E / M / C','互动 / 地图 / 直达教室'],['Q / R','返回室外 / 回到南门'],['P / T','拍明信片 / 滑动调时间'],['V / F','声音 / 全屏'],['Esc / H','释放鼠标 / 操作指南']];
   card('课间指南','<div id="sensitivity"><div><label for="sens">视角灵敏度</label><span>− / ＋ 随时微调</span><output id="sensVal">'+Math.round(sense*100)+'%</output></div><input type="range" id="sens" min="30" max="320" step="5" value="'+Math.round(sense*100)+'"></div>'+list.map(([x,y])=>'<div class="help"><b>'+x+'</b><span>'+y+'</span></div>').join('')+'<p>地图可直达室内，也能选「到门口」或「步行指引」。教室里按 X 入座，B 上下课，E 翻页。</p>',
    [[eco?'开启精细画面':'开启流畅模式',()=>{eco=!eco;save('eco',eco);app.quality(eco);resStep=fpsSum=fpsN=0;coolUntil=time+3;closePanel();toast(eco?'已开启流畅模式':'已开启精细画面')}],['重看航拍',restartCover]],'CAMPUS WALK  /  操作说明');
   $('#sens').oninput=e=>setSense(+e.target.value/100);
 }
 $('#help').onclick=$('#senseHint').onclick=handbook;
 function postcard(p){
   const c=document.createElement('canvas'),w=canvas.width,h=canvas.height,u=Math.max(52,Math.floor(w*.071));
   c.width=w;c.height=h+u;let ctx=c.getContext('2d');if(room)app.compose(room.scene);else app.draw(time,0);ctx.drawImage(canvas,0,0);
   ctx.fillStyle='#fcf5e7';ctx.fillRect(0,h,w,u);ctx.fillStyle='#11362d';ctx.textBaseline='middle';ctx.font='bold '+Math.round(u*.35)+'px SimSun,serif';ctx.fillText('漫游一中  /  '+(p||room?.place||seat?.place||nearest).n,u*.34,h+u*.52);
   ctx.textAlign='right';ctx.fillStyle='#97622b';ctx.font=Math.round(u*.24)+'px Georgia';ctx.fillText('PINGDU   ·   '+period(light)+' '+timeText(light),w-u*.34,h+u*.52);
   const url=c.toDataURL('image/jpeg',.94);$('#photoPane img').src=url;$('#save').href=url;$('#save').download='漫游一中-'+(p||room?.place||seat?.place||nearest).n+'-'+Date.now()+'.jpg';
   S.play('click');savedLock=lock();release();mode('photo')
 }
 $('#camera').onclick=()=>postcard();$('#back').onclick=closePanel;
 function face(p){player.yaw=p.yaw;player.pitch=p.pitch;walkCamera(0)}
 function melody(p){
   card('艺术楼 · 课间钢琴','<p>点按琴键试一段旋律，或用数字键 1 到 7 演奏。</p><div id="keys" style="display:flex;gap:4px;height:125px">'+
   ['Do','Re','Mi','Fa','Sol','La','Si'].map((k,i)=>'<button style="flex:1;padding:0;align-items:end;padding-bottom:14px;border-radius:0 0 7px 7px;border:1px solid #17342a40;background:#fffdf6" data-key="'+i+'">'+k+'</button>').join('')+'</div>',
   [['返回校园',closePanel]]);
   let audio;
   document.querySelectorAll('#keys button').forEach((el,i)=>el.onclick=()=>{
    if(!muted){
      audio=window.noteCtx||(window.noteCtx=new AudioContext());audio.resume();
      const at=audio.currentTime;
      for(let k=1;k<=3;k++){
       const g=audio.createGain(),o=audio.createOscillator();o.frequency.value=[261.63,293.66,329.63,349.23,392,440,493.88][i]*k;
       g.gain.setValueAtTime(.001,at);g.gain.exponentialRampToValueAtTime(.23/(k*k),at+.012);g.gain.exponentialRampToValueAtTime(.0001,at+1.9/k);
       o.connect(g).connect(audio.destination);o.start(at);o.stop(at+2)
      }
    }
    el.style.background='#efc37c';setTimeout(()=>el.style.background='#fffdf6',194);reward(p)
   })
 }
 function pauseLocal(a,b,verb){
    $('#floatingBar').innerHTML='<div>'+a+'<small>'+b+'</small></div><button id="localDo">'+verb+'</button><button id="localExit">返回 Q</button>';
    $('#localDo').onclick=localAction;$('#localExit').onclick=leaveLocal
 }
 function enterRoom(p){
    rig.clear();atDesk=false;glassShot=null;const roomObj=makeInterior(roomType[p.id],p.n,app.daylight);room=roomObj;room.place=p;room.entryId=p.id;
    room.back={...player};Object.assign(player,{x:room.x,y:room.y,yaw:room.yaw||0,pitch:0,z:1.65,speed:0});crouched=false;
    if(third&&room.type!=='cafe'){
      // Leave space for the follow camera at the doorway. Never skip a wall or desk.
      for(let j=0;j<17;j++){const b=player.y+.10;if(!room.free(player.x,b))break;player.y=b}
    }
    resetKeys();step=0;walkCamera(0);mode('room');pauseLocal(p.n,room.type==='cafe'?'绕过白色挡板可到'+(p.id==='food'?'北餐厅':'西餐厅'):room.type==='class'?'实拍参考 · 自由走动':'室内示意 · 可自由走动','E  '+room.act);
    if(room.type==='class'){
       $('#localExit').insertAdjacentHTML('beforebegin','<button class="minor" id="inSeat">X 入座</button><button class="minor" id="classTime"></button>');
       $('#inSeat').onclick=desk;
       const t=room.scene.userData.classGroup;
       if(t){
         const label=()=>$('#classTime').textContent=t.visible?'B 下课':'B 上课';
         label();$('#classTime').onclick=()=>{t.visible=!t.visible;label();S.play('bell');toast(t.visible?'上课了，坐回座位吧':'下课了，去走廊转一转吧')}
       }else $('#classTime').hidden=true;
    }
    S.play('page');reward(p)
 }
 function desk(){
    if(room?.type!=='class')return;
    atDesk=!atDesk;resetKeys();
    if(atDesk){
      aisle={...player};Object.assign(player,{x:.75,y:3.45-1.21*3-.51,z:1.23,yaw:-.108,pitch:.051,speed:0})
    }else Object.assign(player,aisle);
    if(atDesk){room.activeDoor='';$('#localDo').textContent='E  '+room.act}
    $('#inSeat').textContent=atDesk?'X 起身':'X 入座';S.play('page');walkCamera(0)
 }
 function sit(p){
    seat={place:p,back:{...player},i:0};mode('seat');
    Object.assign(player,stands(p.id==='northstand',0));resetKeys();walkCamera(0);
    pauseLocal(p.n,'环顾赛场 · 四个观众席位','E  切换座位');reward(p)
 }
 function updateDining(){
   const id=room.wingAt(player.x,player.y);
   if(room.place.id!==id){
     room.place=places.find(p=>p.id===id);reward(room.place);
     $('#floatingBar>div').firstChild.nodeValue=room.place.n;
     $('#floatingBar small').textContent='绕过白色挡板可到'+(id==='food'?'北餐厅':'西餐厅')
   }
   const door=room.exitAt(player.x,player.y);
   if(door!==room.activeDoor){
     room.activeDoor=door;$('#localDo').textContent='E  '+(door?'从'+(door==='food'?'西':'北')+'餐厅出门':room.act);
   }
 }
 function leaveLocal(){
   const wing=room?.type==='cafe'&&(room.exitAt(player.x,player.y)||room.wingAt(player.x,player.y));
   const target=wing&&wing!==room.entryId&&places.find(p=>p.id===wing);
   rig.clear();atDesk=false;aisle=null;Object.assign(player,(seat||room).back);if(room)room.close();
   room=seat=null;resetKeys();mode('walk');if(target)go(target);walkCamera(0);S.play('page')
 }
 function localAction(){
   if(seat){
     Object.assign(player,stands(seat.place.id==='northstand',++seat.i));walkCamera(0);S.play('click');return;
   }
   if(!room)return;
   const t=room.type;
   if(t==='class'){
     if(!atDesk&&room.exitAt(player.x,player.y)){leaveLocal();return}
     room.next();S.play('page')
   }
   if(t==='book'){
      const shelf=[
        ['朝花夕拾','鲁迅','一座百草园、一间三味书屋。读到课桌和书页时，想想自己最熟悉的校园角落，十年后你还会记得什么？'],
        ['梦溪笔谈','沈括','从磁针的偏转到活字印刷，古人的笔记里藏着不少小实验。试着找出一则可以在今天的课堂上复现的观察。'],
        ['海底两万里','儒勒·凡尔纳','跟随鹦鹉螺号潜入海底。读到海中森林时，留意光线和颜色是怎样随深度改变的。'],
        ['东坡词','苏轼','在密州的中秋夜，苏轼举杯问月。找找词里哪些地方写的是天空，哪些地方写的是思念。'],
        ['徐霞客游记','徐霞客','沿着山路、溪流和洞穴读下去，试试只用游记中的方位、距离和地形，画出其中一天的路线。'],
        ['诗经','佚名','先从《蒹葭》读起，比较三章里白露和水岸的变化。反复出现的句子，让你听见了怎样的节奏？']
      ];
      const read=i=>{
        room.page=(i+shelf.length)%shelf.length;
        const [book,author,note]=shelf[room.page];S.play('page');
        card('《'+book+'》','<p style="margin-top:.4em">'+author+'</p><p>'+note+'</p>',[['上一本',()=>read(room.page-1)],['下一本',()=>read(room.page+1)],['放回书架',closePanel]],'新华书店  /  课间导读  '+(room.page+1)+' · '+shelf.length)
      };
      read((room.page??-1)+1)
   }
   if(t==='piano')melody(room.place);
   if(t==='hall'){room.next();S.play('page')}
   if(t==='cafe'){if(room.exitAt(player.x,player.y))leaveLocal();else lunch()}
   if(t==='gallery')card('校园影廊','<img src="'+room.next()+'" style="width:100%;border-radius:8px">',[['下一张',localAction],['收起相册',closePanel]]);
   if(t==='read'){
      S.play('page');const list=['有空的时候，绕操场走一圈。','把今天的晚霞，夹进明天要读的书里。','在水杉路，听一听落叶的声音。'];
      card('书页间的留言','<p>“'+list[room.page=(1+(room.page??-1))%list.length]+'”</p>',[['翻一页',localAction],['合上书',closePanel]],'阅览室  /  秋日书签');
   }
 }
 function lunch(){
    const menu=['番茄炒蛋 · 米饭 · 紫菜汤','白菜猪肉水饺 · 小米粥','香菇炖鸡 · 馒头 · 时蔬','牛肉面 · 茶叶蛋 · 苹果','土豆烧肉 · 青菜 · 米饭'];
    S.play('page');card((room?.place.n||'餐厅')+' · 今日午餐签','<p>课间小游戏 · 随机搭配</p><p style="font:bold 19px SimSun">'+menu[Math.floor(Math.random()*menu.length)]+'</p>',[['就吃这个',closePanel],['再抽一张',lunch]])
 }
 function walkTo(p){guide=p;routeKey='';toast('跟随小地图金线前往 '+p.n)}
 const checkpoints=['northstand','stands','bend','easttrack'].map(id=>places.find(p=>p.id===id));
 function nextLap(){
   if(!lap)return;
   if(lap.phase===4){const stamp=lap.p;let duration=time-lap.start;lap=null;guide=null;reward(stamp,'跑完一圈 · 用时 '+duration.toFixed(1)+' 秒');return}
   guide=checkpoints[lap.phase];routeKey='';toast('操场环跑 · '+(lap.phase+1)+'/4　'+guide.n)
 }
 $('#quitGame').onclick=()=>Sprint.exit();
 function interact(){
   if(state!=='walk'||fadeBusy)return;
   if(rig.calling){rig.hang();toast('已挂断',900);return}
   const p=focus;if(!p){toast(touch?'点击小地图，或点「进教室」':'按 M 查看附近可以互动的地点');return}
   resetKeys();S.unlock();if(!lap)guide=null;
   if(roomType[p.id]){enterRoom(p);return}
   switch(p.id){
    case 'kick':go(p);mode('kick');Kick.start(scene,camera,s=>{resetKeys();mode('walk');walkCamera(0);toast('点球 · '+s.shots+' 次射门，进球 '+s.made+' 个')},()=>reward(p));break;
    case 'phone':{
      if(rig.pickup()){
        glassShot=null;crouched=false;walkCamera(0);
        reward(p,'接通了 · “下课啦，我在操场南边的路口等你。”')
      }else toast('站到电话前方再按 E 试试');break
    }
    case 'openwalk':case 'court':case 'depass':{
      reward(p);if(p.id!=='depass'){go(places[5]);hud();interact()}else walkTo(places[8]);break
    }
    case 'volley':case 'badminton':go(p);mode('juggle');Juggle.start(scene,camera,p.id==='badminton',()=>{resetKeys();mode('walk');walkCamera(0)},()=>reward(p));break;
    case 'stands':case 'northstand':sit(p);break;
    case 'easttrack':lap={p,phase:0,start:time};nextLap();break;
    case 'terrace':case 'gazebo':crouched=!crouched;S.play('bird');reward(p,crouched?'坐下来歇一会儿 · 移动即可起身':'起身');break;
    case 'northway':case 'residence':tuneSky(p.id==='northway'?430:1090);S.play(p.id==='northway'?'bird':'bell');reward(p,period(light)+' '+timeText(light)+' · '+p.n);break;
    case 'link':case 'eastlink':S.play('bell');reward(p);walkTo(places[p.id==='link'?25:50]);break;
    case 'pine':case 'rosary':S.play('stamp');reward(p,'拾起一枚秋叶，夹进书里');break;
    case 'boat':face(p);player.pitch=-.05;S.play('water');reward(p,'乌篷舟 · 按住 Z 望远');break;
    case 'pond':S.play('water');reward(p,'北塘 · 侧耳听水');break;
    case 'history':card('校史庭院','<p>纪念碑之后是星徽门楼，沿中轴再往北走，可以参观旧址北楼的校园影廊。</p>',[['去看门楼',()=>{closePanel();walkTo(places[37])}],['继续漫步',closePanel]]);reward(p);break;
    case 'tower':face(p);player.pitch=.75;reward(p,'抬头，红色塔尖就在树梢上方');break;
    case 'gable':case 'avenue':case 'spire':go(p);postcard(p);reward(p);break;
    case 'centre':case 'bend':case 'oldgate':case 'plaza':case 'pier':postcard(p);reward(p);break;
    case 'gate': S.play('page');card('从南门开始','<p>你站在平度一中南门外。沿着右侧门道走进校园，绕过五星花坛，沿中轴往北走，先去看看涌泉广场上的群雕吧。</p><p>地图上的 '+places.length+' 处地点都可以交互。沿途收集印章，也可以自由闲逛。</p>',[['出发去水池',()=>{closePanel();guide=places[2]}],['打开地图',()=>openMap(2)]]);reward(p);break;
    case 'flag': player.yaw=Math.atan2(1.53-player.x,-47.31-player.y);player.pitch=Math.min(1.38,Math.atan2(18.51-player.z,Math.hypot(1.53-player.x,-47.31-player.y)));glassShot=Object.assign([player.z,68,0,player.yaw,player.pitch],{flag:true});walkCamera(0);reward(p,'国旗下 · 仰望秋空');S.play('stamp');break;
    case 'pool': app.fountain.visible=!app.fountain.visible;player.yaw=Math.atan2(-player.x,-player.y);player.pitch=.049;S.play('water');reward(p,app.fountain.visible?'喷泉已开启':'喷泉已关闭');break;
    case 'class':S.play('bell');reward(p,'叮铃铃，下课了');break;
    case 'garden':S.play('page');card('馨园 · 一叶知秋','<p style="font-size:40px;color:#b58030">❧</p><p>弯腰拾起一枚落叶，夹进校园手记。穿过月洞门，还可以沿园路找到六角亭。</p>',[['收进手记',closePanel]]);reward(p);break;
    case 'hoop':go(p);mode('hoop');Hoops.start(scene,camera,s=>{resetKeys();mode('walk');walkCamera(0);toast('罚球 · '+s.shots+' 投 '+s.made+' 中')},()=>reward(p));break;
    case 'run':go(p);mode('race');Sprint.start(scene,result=>{resetKeys();mode('walk');if(result)reward(p,'百米成绩 '+result.time.toFixed(2)+' 秒  ·  最佳 '+result.best.toFixed(2)+' 秒');else toast('已退出百米挑战')});break;
    case 'hall':card('金字墙上的下半句','<p>竹风报告厅东墙上写着「明礼仪　知廉耻」。请选出下面一行。</p>',[['负责任　守纪律',()=>{closePanel();S.play('stamp');reward(p,'答对了 · 负责任，守纪律')}],['勤学习　爱劳动',()=>{closePanel();face(p);toast('再看看报告厅的第二行金字吧')}]],'德源楼内院  /  观察挑战');break;
    case 'eastwing':case 'cedar':case 'deyuan':postcard(p);reward(p);break;
    case 'luo':case 'liu':{
      const luo=p.id==='luo';player.yaw=Math.atan2((luo?47.45:136.4)-player.x,(luo?211.08:187.8)-player.y);player.pitch=-.01;
      app.flower(p.id,...(luo?[45.68,211.08,.493]:[137.94,187.8,.429]));S.play('page');reward(p,luo?'在罗竹风像前献上白菊':'在刘谦初像前敬献鲜花');break
    }
    case 'marker':player.yaw=Math.atan2(127.6-player.x,153.25-player.y);player.pitch=-.02;tuneSky(light<600?900:light<1020?1038:light<1100?1122:390);S.play('page');reward(p,'永進無止 · '+period(light)+' '+timeText(light));break;
    case 'bridge':S.play('water');face(p);reward(p,'三孔桥畔 · 静听秋水');break;
    case 'food':case 'dining':enterRoom(p);break;
    case 'art':melody(p);break
   }
 }
 $('#action').onclick=interact;


 const ctx=$('#radar').getContext('2d');
 const v3=new T.Vector3();
 function radar(){
   let [a,b]=plane(player.x,player.y);
   ctx.clearRect(0,0,248,248);ctx.save();ctx.translate(124,124);
   const z=2.17;
   ctx.drawImage(plan,-a*537*z,-b*580*z,537*z,580*z);
   ctx.fillStyle='#05161169';ctx.fillRect(-124,-124,248,248);
   for(let p of places){
     let dx=p.x-player.x,dy=player.y-p.y;
     let d=Math.hypot(dx,dy),g=p===guide;
     if(d>51&&!g)continue;
     let zoom=Math.min(z,111/Math.max(d,1));
     ctx.beginPath();ctx.arc(dx*zoom,dy*zoom,g?10:6,0,2*pi);
     ctx.fillStyle=g?'#ffba40':stamps.has(p.id)?'#8edbbc':'#ffe6ae';ctx.strokeStyle='#19372c';ctx.lineWidth=2;ctx.fill();ctx.stroke();
   }
   if(route.length>1){
      ctx.lineCap='round';ctx.lineJoin='round';ctx.beginPath();ctx.moveTo(0,0);for(const [x,y] of route.slice(1))ctx.lineTo((x-player.x)*z,(player.y-y)*z);
      ctx.strokeStyle='#182b23';ctx.lineWidth=9;ctx.stroke();ctx.strokeStyle='#ffcb5c';ctx.lineWidth=5;ctx.stroke();
   }
   ctx.rotate(player.yaw);ctx.fillStyle='#e6f5ff63';ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,76,-2.15,-.99);ctx.fill();
   ctx.fillStyle='#fffef4';ctx.strokeStyle='#233c36';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(0,-19);ctx.lineTo(13,11);ctx.lineTo(0,6);ctx.lineTo(-13,11);ctx.closePath();ctx.fill();ctx.stroke();ctx.restore();
 }
 function hud(){
   let best=9999;focus=null;
   if(lap&&guide&&dist(guide)<16){lap.phase++;nextLap()}
   for(const p of places){let d=dist(p);
     if(d<best){nearest=p;best=d}
     if((p.id==='room'||p.id==='middleclass'||p.id==='eastclass')&&Math.abs(player.y-p.y+.27)>1.55)continue;
     if((d<=p.r||p.id==='pool'&&Math.abs(player.y)<22&&Math.abs(player.x)<30)&&(!focus||d<dist(focus)))focus=p;
   }
   if(rig.byPhone())focus=nearest=places[52];
   if(guide&&!lap&&dist(guide)<(guide.id==='drop'?1.5:2.5)&&(guide.id==='drop'||focus===guide)){guide=null;S.play('click')}
   if(guide&&(routeKey!==guide.id||time-lastNav>.58)){
      route=makeRoute(player.x,player.y,guide.x,guide.y);lastNav=time;routeKey=guide.id;
   }if(!guide)route=[];
   const dorm=player.x>44&&player.x<166&&player.y>233&&player.y<337;
   let text=focus?.n||(dorm?'北苑 · 宿舍区':best<36?nearest.n:player.x<-90?(player.y>180?'西操场':'西苑林道'):player.y>210?'北苑':player.x>150?'东湖岸边':player.y<24?'中轴广场':player.x>47?'东园':'教学区');
   if($('#location').textContent!==text)$('#location').textContent=text;
   let key=focus?focus.id+app.fountain.visible+stamps.size+rig.calling:'';
   if(prevAction!==key||!!focus===$('#action').hidden){
     show('#action',!!focus);prevAction=key;
     if(focus)$('#action').innerHTML='<kbd>'+(touch?'›':'E')+'</kbd><span><small>'+focus.n+(stamps.has(focus.id)?'  ✓':'')+'</small>'+((focus.id==='pool'&&app.fountain.visible)?'关闭喷泉':rig.calling?'挂断电话':focus.act)+'</span>'
   }
   let p=guide||(!focus&&best<40?nearest:null),label=$('#guidePin');
   if(p){
     let i=1;while(i<route.length-1&&Math.hypot(route[i][0]-player.x,route[i][1]-player.y)<.85)i++;
     let [px,py]=route.length>1?route[i]:[p.x,p.y],yaw=Math.atan2(px-player.x,py-player.y)-player.yaw;
     v3.set(px,nav.floor(px,py)+1.9,-py).project(camera);
     let behind=v3.z>1||v3.z< -1;
     if((!behind&&Math.abs(v3.x)<1.17)||guide){
       const sign=behind?Math.sign(Math.sin(yaw)):v3.x;
       let x=clamp(sign*.5+.5,.135,.865),y=behind?.49:clamp(.5-v3.y*.5,.33,.67);
       label.textContent=(x<.14?'‹  ':'')+p.n+' · '+Math.round(dist(p))+' m'+(x>.86?'  ›':'');
       label.style.left=x*100+'%';label.style.top=y*100+'%';label.hidden=false
     }else label.hidden=true;
   }else label.hidden=true;
   if(time-(radar.last??-1)>.052||radar.guide!==guide){radar();radar.last=time;radar.guide=guide}
 }
 function setSense(v){
   sense=clamp(Math.round(v*100)/100,.3,3.2);save('sense',sense);
   let label=Math.round(sense*100)+'%';
   if(state==='panel'&&$('#sens')){$('#sens').value=Math.round(sense*100);$('#sensVal').textContent=label}
   else toast('视角灵敏度 · '+label,1100)
 }
 function look(x,y){
   if(!['walk','race','room','seat'].includes(state))return;
   const scale=glassShot?.flag ? .26 : 1;
   player.yaw+=x*sense*scale;
   player.pitch=clamp(player.pitch-y*sense*scale, -1.515,1.37);
 }
 let drag;
 canvas.addEventListener('pointerdown',e=>{
   if(!['walk','race','room','seat'].includes(state))return;
   if(e.pointerType!=='touch'&&!lock()){S.unlock();capture()}
   drag=[e.pointerId,e.clientX,e.clientY];
   if(e.pointerType==='touch')canvas.setPointerCapture(e.pointerId)
 });
 window.addEventListener('pointermove',e=>{
   if(!lock()&&drag&&drag[0]===e.pointerId){
     const s=e.pointerType==='touch'?.00365:.0028;
     look((e.clientX-drag[1])*s,(e.clientY-drag[2])*s);drag[1]=e.clientX;drag[2]=e.clientY;
   }
 });
 window.addEventListener('pointerup',()=>{drag=null});
 document.addEventListener('mousemove',e=>{if(lock()&&Math.abs(e.movementX)<650&&Math.abs(e.movementY)<650){
   let q=held.has('KeyZ')?.00135:.0024;look(e.movementX*q,e.movementY*q)
 }});
 document.addEventListener('pointerlockchange',()=>{$('#lookHint').textContent=lock()?'Esc 释放鼠标':'点击画面控制视角';drag=null});
 const joy=$('#stick');
 function stickMove(e){const r=joy.getBoundingClientRect(),x=e.clientX-r.x-r.width/2,y=e.clientY-r.y-r.height/2,n=Math.max(36,Math.hypot(x,y));stick.x=x/n;stick.y=-y/n;$('#stick i').style.transform='translate('+stick.x*34+'px,'+(-stick.y*34)+'px)'}
 joy.onpointerdown=e=>{joy.setPointerCapture(e.pointerId);stickMove(e)};
 joy.onpointermove=e=>{if(joy.hasPointerCapture(e.pointerId))stickMove(e)};
 joy.onlostpointercapture=()=>{stick.x=0;stick.y=0;$('#stick i').style.transform=''};
 $('#dash').onpointerdown=e=>{$('#dash').setPointerCapture(e.pointerId);held.add('ShiftLeft')};$('#dash').onlostpointercapture=()=>held.delete('ShiftLeft');
 window.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.altKey||e.metaKey||Hoops.active||Kick.active||window.Juggle?.active||fadeBusy)return;
   const k=e.code;
   if(!panel.hidden){
     if(k==='Escape'||k==='KeyT'){e.preventDefault();if(!e.repeat)showTime(false);return}
     if(k.startsWith('Arrow')||['End','Home','PageDown','PageUp'].includes(k))return;
     if(k==='Tab'||k==='Enter'||k==='Space'&&e.target.tagName==='BUTTON')return;
     if(!e.repeat)showTime(false)
   }
   if(['walk','room','seat','race'].includes(state)||state==='panel'&&$('#sens')){
     if(['Minus','Equal','NumpadSubtract','NumpadAdd','BracketLeft','BracketRight'].includes(k)){
       e.preventDefault();setSense(sense+(['Minus','NumpadSubtract','BracketLeft'].includes(k)?-.1:.1));return
     }
   }
   if(k==='Space'&&e.repeat){e.preventDefault();return}
   if(state==='home'&&(k==='Enter'||k==='Space')){e.preventDefault();begin();return}
   if(state==='fly'&&(k==='Space'||k==='Escape'||k==='Enter')){e.preventDefault();land();return}
   if(state==='panel'||state==='map'||state==='photo'){
     if(k==='Escape'||k==='KeyM'&&state==='map'||k==='KeyP'&&state==='photo'||k==='KeyH'&&state==='panel')closePanel();
     if(/^Digit[1-7]$/.test(k))$('#keys button:nth-child('+k.at(-1)+')')?.click();return
   }
   if(state==='walk'||state==='room'){
     if(k==='Space'){e.preventDefault();if(!e.repeat)jump();return}
     if(k==='KeyG'){if(!e.repeat)changeView();return}
     if(k==='KeyH'){if(!e.repeat)handbook();return}
     if(rig.calling&&(k==='Escape'||k==='KeyQ')){rig.hang();return}
   }
   if(state==='seat'||state==='room'){
     if(e.repeat)return;
     if(k==='KeyQ'||k==='Escape'){leaveLocal();return}
     if(k==='KeyE'){localAction();return}
     if(k==='KeyX'){desk();return}
     if(k==='KeyB'&&room?.type==='class'){$('#classTime').click();return}
     if(k==='KeyP'){postcard();return}
     if(k==='KeyM'){leaveLocal();openMap();return}
     if(k==='KeyF'){full();return}
     if(k.startsWith('Arrow')||k==='Space')e.preventDefault();
     held.add(k);return
   }
   if(!['walk','race'].includes(state))return;
   if(k.startsWith('Arrow')||k==='Space'||k==='Tab')e.preventDefault();
   if(e.repeat)return;
   held.add(k);
   if(state==='race'){if(k==='KeyE'||k==='Escape')Sprint.exit();return}
   const actions={KeyC:()=>visit(places[50],true),KeyM:()=>openMap(),KeyH:handbook,KeyE:interact,KeyF:full,KeyT:toggleTime,KeyP:()=>postcard(),KeyV:()=>$('#sound').click(),KeyR:()=>{go(places[0]);hud();toast('已回到南门外')},Escape:()=>{release()}};
   if(actions[k])actions[k]()
 });
 window.addEventListener('keyup',e=>held.delete(e.code));window.addEventListener('blur',resetKeys);
 function stroll(dt){
   const h=k=>held.has(k)?1:0;
   if(fadeBusy){walkCamera(0);return}
   if(state==='race'&&Sprint.frozen){walkCamera(dt);return}
   look((h('ArrowRight')-h('ArrowLeft'))*dt*1.86,(h('ArrowDown')-h('ArrowUp'))*dt*1.31);
   let fw=h('KeyW')-h('KeyS')+stick.y,sw=h('KeyD')-h('KeyA')+stick.x;
   let l=Math.hypot(fw,sw),run=h('ShiftLeft')||h('ShiftRight')||state==='race'&&touch;
   if(l>0&&atDesk){desk();return}
   if(l>0&&rig.calling)rig.hang();
   if((l>0||h('KeyZ'))&&glassShot){glassShot=null;app.setMinute(light)}
   let goal=(run?(state==='race'?8.23:8.15):room?2.64:3.55)*(state==='race'?Sprint.boost:1)*Math.min(1,l);
   if(l>0){
    crouched=false;
    let length=lerp(player.speed,goal,1-Math.exp(-27*dt))*dt;
    let dx=(Math.sin(player.yaw)*fw+Math.cos(player.yaw)*sw)*length/l,dy=(Math.cos(player.yaw)*fw-Math.sin(player.yaw)*sw)*length/l;
    let [x,y]=(room||nav).move(player.x,player.y,dx,dy);
    player.speed=Math.min(12,Math.hypot(x-player.x,y-player.y)/Math.max(dt,.001));step+=player.speed*dt*1.94;player.x=x;player.y=y;
   }else player.speed=0;
   if(room?.type==='cafe')updateDining();
   if(room?.type==='class'){
     const door=atDesk?'':room.exitAt(player.x,player.y);
     if(door!==room.activeDoor){
       room.activeDoor=door;$('#localDo').textContent='E  '+(door?'从'+door+'出去':room.act)
     }
   }
   walkCamera(dt,l>0?player.yaw+Math.atan2(sw,fw):null)
 }
 window.addEventListener('resize',()=>{app.resize();if(state==='home')cover();if(state==='fly'&&inTake){if(!useTake())live();else gateReady=false}if(state==='map')$('#mapPhoto')?.reflow?.()});
 // Downshift render density only after sustained slow frames, not a one-off shader compile.
 let last=0,lastCover=-1,fpsSum=0,fpsN=0,resStep=0,coolUntil=0;
 function tuneFrame(real){
   if(time<coolUntil||state!=='walk'||real<=0||fadeBusy)return;
   fpsSum+=Math.min(real,.45);fpsN++;
   if(fpsSum<2.4||fpsN<7||(fpsN<28&&fpsSum/fpsN<.105))return;
   const ms=1000*fpsSum/fpsN;
   const next=ms>104?2:ms>32?Math.min(2,resStep+1):ms<16.1?Math.max(0,resStep-1):resStep;
   if(next!==resStep){resStep=next;app.density([1,.84,.7][next]);coolUntil=time+6}
   fpsSum=0;fpsN=0
 }
 function loop(ms){
   const real=(ms-last)*.001,dt=Math.max(.0001,Math.min(real,.09));last=ms;
   if(document.hidden){requestAnimationFrame(loop);return}
   time+=dt;tuneFrame(real);
   if(state==='home'){
     if(gateReady||ms-lastCover<100){requestAnimationFrame(loop);return}
     lastCover=ms;aerial()
   }else if(state==='fly'){
     if(inTake&&stepTake()){
       S.update(dt,player.x,player.y,0);
       requestAnimationFrame(loop);return
     }
     if(state==='fly'){
       // Exclude the first frame and background time. A long GPU stall
       // must not skip over the gate, regardless of how long it lasted.
       if(ignoreDelta)ignoreDelta=false;
       else {
         const frame=clamp(real,0,.0625);
         smoothed=smoothed?smoothed+.32*(frame-smoothed):frame;
         introT=Math.min(1,introT+smoothed/flight.seconds)
       }
       if(introT>=1)land();else aerial(introT)
     }
   }else if(state==='room'){stroll(dt)}else if(state==='seat'){look(((+held.has('ArrowRight'))-(+held.has('ArrowLeft')))*dt*1.8,((+held.has('ArrowDown'))-(+held.has('ArrowUp')))*dt*1.3);walkCamera(dt)}else if(state==='walk'||state==='race'){
     // Smaller collision steps keep turning and movement usable even at 6–12 fps.
     let span=state==='walk'?Math.min(.166,Math.max(dt,real)):dt;
     let pieces=Math.max(1,Math.ceil(span/.045));
     for(let i=0;i<pieces;i++)stroll(span/pieces);
     if(Sprint.active)Sprint.update(dt,player.x,player.y);else hud();
   }else if(state==='hoop')Hoops.update(Math.min(.16,real));
   else if(state==='juggle')Juggle.update(Math.min(.1,real));
   else if(state==='kick')Kick.update(Math.min(.16,real));
   else{requestAnimationFrame(loop);return}
   if(state!=='home')S.update(dt,player.x,player.y,rig.airborne?0:player.speed);
   if(state==='room'){room.scene.userData.teacher?.userData.update?.(time);if(room.scene.userData.breath)room.scene.userData.breath.value=time;app.compose(room.scene)}else app.draw(time,dt,state==='fly'?'live':'');
   requestAnimationFrame(loop)
 }
 await plan.decode();cover();report(100,'校园准备完毕');
 show('#loading',false);show('#begin',true);show('#skipIntro',true);mode('home');
 requestAnimationFrame(ms=>{last=ms;loop(ms)});
})().catch(e=>{console.error(e);let warning=document.getElementById('failure');warning.hidden=false;warning.textContent='载入校园时遇到问题：'+e.message+'。请用开启硬件加速的最新版 Chrome 或 Edge 打开。'});

