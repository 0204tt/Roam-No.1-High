const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1248,height:702}});
p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,950))});p.on('pageerror',e=>console.log('ERROR',String(e)));
await p.addInitScript(()=>{window.ops=[];window.requestAnimationFrame=fn=>ops.push(fn);window.t=0;window.step=(n=1,d=.06)=>{for(let i=0;i<n;i++){t+=d*1e3;ops.splice(0).forEach(f=>f(t))}};});
await p.goto('file:///'+path.resolve(process.argv[2]||'../../漫游一中.html').replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:120,timeout:40000});
const view=(n)=>p.screenshot({path:'view_'+n+'.jpg',quality:88});
const step=()=>p.evaluate(()=>step());

const click=async sel=>p.evaluate(s=>document.querySelector(s).click(),sel);
const key=async k=>p.keyboard.press(k);
const shot=async n=>{let data=await p.evaluate(()=>{step();return document.querySelector('#view').toDataURL('image/jpeg',.95).split(',')[1]});fs.writeFileSync('raw_'+n+'.jpg',Buffer.from(data,'base64'))};
const mode=async m=>{let q=await p.evaluate(()=>document.body.dataset.mode);if(q!==m)throw Error('EXPECTED '+m+' GOT '+q)};
const go=async(i,door=false)=>{await key('m');await mode("map");await click('#places [data-pt="'+i+'"]');if(i===52)await view('map');await click(door?'#entryDoor':'#travel');await p.waitForTimeout(460);await step();console.log(i,...await p.evaluate(()=>[document.body.dataset.mode,document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};

const assert=require('assert/strict');
await step();await click('#skipIntro');await step();
await key('t');await click('[data-at="1038"]');await step();
await key('ArrowRight');assert.equal(await p.locator('#clockTime').textContent(),'17:19');
await click('#sunView');await shot('sun1');await key('t');await step();await view('time');
for(const m of [1061,1084,1110,1230]){
 await p.evaluate(m=>{let e=document.querySelector('#timeSlider');e.value=m;e.dispatchEvent(new Event('input'));},m);
 await shot('s'+m)
}
await click('[data-at="900"]');await key('Escape');await step();
await go(45);await mode('walk');await shot('eastwing');await key('e');await mode('photo');await key('Escape');await step();
await go(14);await mode('room');await shot('west');await key('q');await go(32);await mode('room');await shot('north');await key('q');await step();
await key('c');await p.waitForTimeout(600);await step();await mode('room');await shot('class');
await key('x');await step();await shot('seated');await key('b');await shot('clear');
await p.evaluate(()=>{let el=document.querySelector('#view');el.dispatchEvent(new PointerEvent('pointerdown',{pointerType:'mouse',pointerId:5,clientX:600,clientY:15}));window.dispatchEvent(new PointerEvent('pointermove',{pointerType:'mouse',pointerId:5,clientX:600,clientY:315}));});
await shot('desk');console.log("All checks done");
}finally{await b.close()}})();
