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
const go=async(i,door=false)=>{await key('m');await mode("map");await click('#places [data-pt="'+i+'"]');if(i===50)await view('map');await click(door?'#entryDoor':'#travel');await p.waitForTimeout(460);await step();console.log(i,...await p.evaluate(()=>[document.body.dataset.mode,document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};
await step();await click('#skipIntro');await step();await mode("walk");await shot('gate');
await key('h');await key('Minus');console.log('minus',await p.locator('#sensVal').textContent());await key('Equal');await p.evaluate(()=>{const s=document.querySelector('#sens');s.value=185;s.dispatchEvent(new Event('input'))});console.log('slider',await p.locator('#sensVal').textContent());await view('settings');await key('Escape');
await key('c');await p.waitForTimeout(520);await mode('room');await shot('class');await key('x');await shot('desk');await key('x');await key('b');await key('e');await key('q');await step();await mode('walk');await key('e');await step();await mode('room');await key('q');console.log('C,Q,E passed');
for(let i of [25,26,50,14,32]){
await go(i,true);await mode('walk');await shot('door'+i);await key('e');await step();await mode('room');await shot('inside'+i);await key('q');await mode('walk');}
for(let i of [50,14,32,31,38,40,44,45]){await go(i);await mode('room');await key('q');await mode('walk');}
for(let i of [8,9,10,11,27,51,20,5,22,21,49,48,7]){await go(i);await mode('walk');await shot('site'+i);}
console.log('COMPLETE',await p.evaluate(()=>[document.body.dataset.mode,document.querySelector('#failure').textContent]));
}finally{await b.close()}})();
