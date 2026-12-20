const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1056,height:622}});
p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,950))});p.on('pageerror',e=>console.log('ERROR',String(e)));
await p.addInitScript(()=>{window.ops=[];window.requestAnimationFrame=fn=>ops.push(fn);window.t=0;window.step=(n=1,d=.06)=>{for(let i=0;i<n;i++){t+=d*1e3;ops.splice(0).forEach(f=>f(t))}};});
await p.goto('file:///'+path.resolve(process.argv[2]||'../Walk/index.html').replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:120,timeout:40000});
const view=(n)=>p.screenshot({path:'view_'+n+'.jpg',quality:88});
const step=()=>p.evaluate(()=>step());
await step();await view('start');await p.click('#skipIntro',{force:true});await step();
const click=async sel=>p.evaluate(s=>document.querySelector(s).click(),sel);
const key=async k=>p.keyboard.press(k);
const go=async i=>{await key('m');await click('#places [data-pt="'+i+'"]');if(i===25)await view('map');await click('#travel');await p.waitForTimeout(560);await step();console.log(i,...await p.evaluate(()=>[document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};
for(let i of [25,31,32,40,44,38,18,5,16,22,23,15,41,12,20]){
await go(i);if(i===12||i===41)await view('site'+i);await key('e');await step();
const state=await p.evaluate(()=>document.body.dataset.mode);console.log('MODE',state);
if(['seat','room'].includes(state)){
 await view(i);await key('e');if(await p.evaluate(()=>document.body.dataset.mode==='panel'))await key('Escape');await key('q');
}else if(['kick','hoop'].includes(state)){
 console.log('SCORE',await p.evaluate(()=>{const A=Kick.active?Kick:Hoops;A.aim(0);A.shoot(.66);for(let j=0;j<135;j++)A.update(.01);return A.stats}));await key('e')
}else if(state==='juggle'){console.log('HITS',await p.evaluate(()=>{Juggle.tap();for(let j=0;j<210&&!Juggle.canHit;j++)Juggle.update(.01);Juggle.tap();return Juggle.stats}));await key('e')}
else if(state==='panel'||state==='photo')await key('Escape')
}
console.log('complete',await p.evaluate(()=>[document.body.dataset.mode,localStorage.getItem('pdyz.walk.stamps'),document.querySelector('#failure').textContent]));
}finally{await b.close()}})();
