const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1248,height:702}});
p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,950))});p.on('pageerror',e=>console.log('ERROR',String(e)));
await p.addInitScript(()=>{window.ops=[];window.requestAnimationFrame=fn=>ops.push(fn);window.t=0;window.step=(n=1,d=.06)=>{for(let i=0;i<n;i++){t+=d*1e3;ops.splice(0).forEach(f=>f(t))}};});
await p.goto('file:///'+path.resolve(process.argv[2]||'../../漫游一中.html').replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:120,timeout:40000});
const view=(n)=>p.screenshot({path:'checkview_'+n+'.jpg',quality:88});
const step=()=>p.evaluate(()=>step());

const click=async sel=>p.evaluate(s=>document.querySelector(s).click(),sel);
const key=async k=>p.keyboard.press(k);
const shot=async n=>{let data=await p.evaluate(()=>{step();return document.querySelector('#view').toDataURL('image/jpeg',.95).split(',')[1]});fs.writeFileSync('check_'+n+'.jpg',Buffer.from(data,'base64'))};
const mode=async m=>{let q=await p.evaluate(()=>document.body.dataset.mode);if(q!==m)throw Error('EXPECTED '+m+' GOT '+q)};
const go=async(i,door=false)=>{await key('m');await mode("map");await click('#places [data-pt="'+i+'"]');if(i===52)await view('map');await click(door?'#entryDoor':'#travel');await p.waitForTimeout(460);await step();console.log(i,...await p.evaluate(()=>[document.body.dataset.mode,document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};
let showMode=()=>p.evaluate(()=>[document.body.dataset.mode,document.body.dataset.view,document.querySelector('#action').textContent]);
let advance=(n,d=.033)=>p.evaluate(([n,d])=>step(n,d),[n,d]);
await step();await click('#skipIntro');await step();await mode('walk');await view('entrance');
await key('g');await shot('third');await view('hud');console.log('intro',await showMode());
await key('Space');await advance(2,.083);await shot('jump');console.log('jump',await showMode());
await go(52);await shot('phone');await key('e');await advance(3,.084);await shot('pickup');await view('call');console.log('calling',await showMode());
await key('e');await step();await key('g');await shot('phoneFirst');

await p.keyboard.down('ArrowDown');await advance(6,.11);await p.keyboard.up('ArrowDown');await shot('body');
await key('g');await go(14);await shot('dinner');await key('q');await key('c');await p.waitForTimeout(350);await shot('study');await key('q');
await go(53);await p.keyboard.down('w');await advance(4,.084);await shot('run');await p.keyboard.up('w');
await go(5);await key('e');await step();await mode("hoop");await key('e');await step();await mode('walk');
await go(22);await key('e');await step();await mode('juggle');await key('e');await step();await mode('walk');
console.log('RESULT',await showMode(),await p.locator('#failure').textContent());
}finally{await b.close()}})();
