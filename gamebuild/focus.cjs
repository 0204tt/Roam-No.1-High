const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1280,height:720}});
p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,950))});p.on('pageerror',e=>console.log('ERROR',String(e)));
await p.addInitScript(()=>{window.ops=[];window.requestAnimationFrame=fn=>ops.push(fn);window.t=0;window.step=(n=1,d=.06)=>{for(let i=0;i<n;i++){t+=d*1e3;ops.splice(0).forEach(f=>f(t))}};});
await p.goto('file:///'+path.resolve(process.argv[2]||'../Walk/index.html').replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:120,timeout:40000});
const view=(n)=>p.screenshot({path:'focus_'+n+'.jpg',quality:88});
const step=()=>p.evaluate(()=>step());
await step();await view('start');await p.evaluate(()=>document.querySelector('#skipIntro').click());await step();
const click=async sel=>p.evaluate(s=>document.querySelector(s).click(),sel);
const key=async k=>p.keyboard.press(k);
const go=async i=>{await key('m');await click('#places [data-pt="'+i+'"]');if(i===25)await view('map');await click('#travel');await p.waitForTimeout(560);await step();console.log(i,...await p.evaluate(()=>[document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};

for(let i of [25,48,49,26]){
 await go(i);await step();await view('arrival'+i);await key('e');await step();await p.waitForTimeout(220);await step();
 console.log(await p.evaluate(()=>[document.body.dataset.mode,document.querySelector('#floatingBar').textContent]));
 await view(i);
 if(i===25||i===26){
    await key('x');await step();await view('desk'+i);
    await key('b');await step();await view('class'+i);
    await key('e');await step();await view('slide'+i);await key('x');await key('q')
 }else await key('Escape');
}
console.log('complete',await p.evaluate(()=>[document.body.dataset.mode,localStorage.getItem('pdyz.walk.stamps'),document.querySelector('#failure').textContent]));
}finally{await b.close()}})();
