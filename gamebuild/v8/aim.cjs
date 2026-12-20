const fs=require('fs'),path=require('path'),{chromium}=require('playwright-core'),assert=require('node:assert/strict');
process.chdir(__dirname);
let walk=fs.readFileSync('../../Walk/walk.js','utf8');
let html=fs.readFileSync('../../Walk/index.html','utf8').replaceAll('<script src="','<script src="../../Walk/').replace('../../Walk/walk.js','aim-walk.js');
fs.writeFileSync('aim-walk.js',walk.replace(' function steer(dt){',' window.camQA={player,app,lock}; function steer(dt){'));
fs.writeFileSync('aim.html',html);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--ignore-gpu-blocklist']});
 try{
 const p=await browser.newPage({viewport:{width:1280,height:720}}),errors=[];
 p.on('console',m=>{if(m.type()==="error")errors.push(m.text().slice(0,190))});p.on('pageerror',e=>errors.push(String(e).slice(0,220)));
 await p.addInitScript(()=>{localStorage.clear();window.grab=HTMLCanvasElement.prototype.requestPointerLock;HTMLCanvasElement.prototype.requestPointerLock=undefined});
 await p.goto('file:///'+path.resolve('aim.html').replaceAll('\\','/'));
 const wait=s=>p.waitForFunction(st=>document.body.dataset.mode===st,s,{timeout:35000});
 const eye=async()=>{await p.waitForTimeout(370);return p.evaluate(()=>[camQA.player.yaw,camQA.player.pitch,camQA.lock(),document.body.dataset.view])};
 await wait('home');await p.evaluate(()=>document.querySelector('#skipIntro').click());await wait('walk');
 const moved=(a,b,x,y,k)=>{
  console.log([a,b].map(s=>s.map(t=>Number.isFinite(t)?t.toFixed(5):t)),x,y);
  assert.ok(Math.abs(b[0]-a[0]-x*k*1.45)<.00005);
  assert.ok(Math.abs(b[1]-a[1]+y*k*1.45)<.00005)
 };
 await p.evaluate(()=>{ const cam=camQA.app, pace=cam.pace;cam.pace=(tier,mix)=>{window.q=[tier,mix,view.width,view.height];pace(tier,mix)} });
 const getQ=()=>p.evaluate(()=>window.q);
 await p.keyboard.down('ArrowRight');await p.waitForTimeout(870);let moving=await getQ();
 await p.keyboard.up('ArrowRight');await p.waitForTimeout(900);let resting=await getQ();
 console.log('quality (tier, mix, size):',moving,resting);assert.equal(moving[1],1);assert.equal(resting[1],0);assert.deepEqual(moving.slice(2),resting.slice(2));
 for(const s of [1,14]){
  const a=await eye();
  await p.mouse.move(585,325);await p.mouse.down();await p.mouse.move(704,354,{steps:s});await p.mouse.up();
  moved(a,await eye(),119,29,.0028)
 }
 await p.keyboard.press('g');assert.equal((await eye())[3],'third');
 await p.evaluate(()=>HTMLCanvasElement.prototype.requestPointerLock=window.grab);
 await p.mouse.click(600,340);
 const origin=await eye();
 if(origin[2]){
  for(const n of [1,32]){
   const a=await eye();
   await p.evaluate(n=>{for(let i=0;i<n;i++)document.dispatchEvent(new MouseEvent('mousemove',{movementX:-128/n,movementY:-32/n}))},n);
   moved(a,await eye(),-128,-32,.0024)
  }
 }else console.log('pointer lock unavailable');
 await p.keyboard.press('m');await wait('map');const start=await eye();
 await p.mouse.move(111,243,{steps:6});await p.keyboard.press('m');await wait('walk');moved(start,await eye(),0,0,.0024);
 await p.keyboard.press('g');await p.keyboard.press('c');await wait('room');
 await p.keyboard.down('ArrowRight');const before=await eye(),after=await eye();await p.keyboard.up('ArrowRight');assert.ok(after[0]-before[0]>.3);
 console.log('input checks complete',errors);assert.equal(errors.length,0)
 }finally{await browser.close()}
})()
