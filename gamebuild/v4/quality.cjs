const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1248,height:702}});
p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,950))});p.on('pageerror',e=>console.log('ERROR',String(e)));
await p.addInitScript(()=>{window.ops=[];window.requestAnimationFrame=fn=>ops.push(fn);window.t=0;window.step=(n=1,d=.06)=>{for(let i=0;i<n;i++){t+=d*1e3;ops.splice(0).forEach(f=>f(t))}};});
await p.goto('file:///'+path.resolve(process.argv[2]||'../../漫游一中.html').replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:120,timeout:40000});
const view=(n)=>p.screenshot({path:'shiphud_'+n+'.jpg',quality:88});
const step=()=>p.evaluate(()=>step());

const click=async sel=>p.evaluate(s=>document.querySelector(s).click(),sel);
const key=async k=>p.keyboard.press(k);
const shot=async n=>{let data=await p.evaluate(()=>{step();return document.querySelector('#view').toDataURL('image/jpeg',.95).split(',')[1]});fs.writeFileSync('ship_'+n+'.jpg',Buffer.from(data,'base64'))};
const mode=async m=>{let q=await p.evaluate(()=>document.body.dataset.mode);if(q!==m)throw Error('EXPECTED '+m+' GOT '+q)};
const go=async(i,door=false)=>{await key('m');await mode("map");await click('#places [data-pt="'+i+'"]');await click(door?'#entryDoor':'#travel');await p.waitForTimeout(460);await step();console.log(i,...await p.evaluate(()=>[document.body.dataset.mode,document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};
const frames=async(n,d)=>p.evaluate(([n,d])=>step(n,d),[n,d]);
await step();await click('#begin');await mode('fly');await frames(9,.92);await mode("walk");await shot('gate');await view('start');console.log('landed');
await click('#perspective');await shot('third');await view('third');await key('Space');await frames(2,.101);await shot('jump');await frames(4,.114);await shot('down');
await go(53);await shot('court');await p.keyboard.down('w');await frames(4,.11);await shot('walk');await p.keyboard.up('w');await go(52);await shot('row');await key('e');await frames(4,.083);await shot('take');await view('take');await key('e');
await go(14);await shot('dining');await key('q');await key('g');await go(32);await shot('north');await key('q');
for(let i of [54,48,49,9,10,11,7,20,27,8]){await go(i);await shot('site'+i)}
await key('c');await p.waitForTimeout(405);await mode('room');await shot('room');await key('q');await key('r');await key('m');await click('#places [data-pt="52"]');await view('map');await key('Escape');await step();
console.log('RESULT',await p.evaluate(()=>[document.body.dataset.mode,document.body.dataset.view,document.querySelector('#failure').textContent]));
}finally{await b.close()}})();
