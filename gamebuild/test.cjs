const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
const v=process.argv[2]||'main',file=process.argv[3]||'../Walk/index.html';
let p=await b.newPage({viewport:v==='mobile'?{width:420,height:850}:{width:1220,height:702},hasTouch:v==='mobile'});p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,860))});p.on('pageerror',e=>console.log('ERROR',String(e)));
p.setDefaultTimeout(45000);await p.goto('file:///'+path.resolve(file).replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home');
let shot=async(n)=>{await p.waitForTimeout(250);await p.screenshot({path:v+'_'+n+'.jpg',quality:88,timeout:45000});console.log('done',n,await p.locator('body').getAttribute('data-mode'))};
let key=async(k)=>{await p.keyboard.press(k);await p.waitForTimeout(500)}, click=async(sel)=>{await p.evaluate(q=>document.querySelector(q).click(),sel);await p.waitForTimeout(450)};
const skip=async i=>{await key('m');await click('#places [data-pt="'+i+'"]');await click('#travel');await p.waitForTimeout(600)};
if(v==='main'||v==='mobile'){
await shot('title');await click('#begin');await p.waitForTimeout(1100);await shot('flight');await key('Space');await shot('gate');
await key('e');await shot('book');await key('Escape');
await key('m');await shot('map');await click('#places [data-pt="7"]');await click('#travel');await p.waitForTimeout(700);await shot('hall');
await key('e');await shot('quiz');await click('#modal .main');await key('p');await shot('photo');await key('Escape');
await key('h');await shot('keys');await key('Escape');
}else if(v==='game'){
await click('#skipIntro');
for(let i of [5,6,9,10,11,2,15]){
await skip(i);await key('e');await p.waitForTimeout(400);await shot('point'+i);
if(i===5){console.log('shoot',await p.evaluate(()=>Hoops.shoot(.66)));await p.waitForTimeout(3900);console.log('score',await p.evaluate(()=>Hoops.stats));await key('e')}
if(i===6){await key('e')}if(i===15){await key('1');await key('Escape')}
}
}else{
await shot('entry');await p.click('#begin');await p.waitForFunction(()=>document.body.dataset.mode==='walk',null,{timeout:90000});await shot('end');await p.keyboard.down('w');await p.keyboard.down('Shift');await p.waitForTimeout(3800);await p.keyboard.up('w');await p.keyboard.up('Shift');await shot('run');await key('m');await shot('map');await key('Escape')
}
console.log('complete',await p.evaluate(()=>({mode:document.body.dataset.mode,done:localStorage.getItem('pdyz.walk.stamps'),fail:document.querySelector('#failure').textContent})))
}finally{await b.close()}})();
