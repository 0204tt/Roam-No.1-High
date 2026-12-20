const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1760,height:990}});
p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,950))});p.on('pageerror',e=>console.log('ERROR',String(e)));
await p.addInitScript(()=>{window.ops=[];window.requestAnimationFrame=fn=>ops.push(fn);window.t=0;window.step=(n=1,d=.06)=>{for(let i=0;i<n;i++){t+=d*1e3;ops.splice(0).forEach(f=>f(t))}};});
await p.goto('file:///'+path.resolve(process.argv[2]||'../Walk/index.html').replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:120,timeout:40000});
const view=(n)=>p.screenshot({path:'focus_'+n+'.jpg',quality:88});
const step=()=>p.evaluate(()=>step());
const shot=async name=>{
  let data=await p.evaluate(()=>{step();return document.querySelector('#view').toDataURL('image/jpeg',.955).split(',')[1]});
  fs.writeFileSync('../漫游一中预览/'+name+'.jpg',Buffer.from(data,'base64'));console.log('rendered',name)
};
await step();await shot('00-全景');await p.evaluate(()=>document.querySelector('#skipIntro').click());await step();
const click=async sel=>p.evaluate(s=>document.querySelector(s).click(),sel);
const key=async k=>p.keyboard.press(k);
const go=async i=>{await key('m');await click('#places [data-pt="'+i+'"]');if(i===25)await view('map');await click('#travel');await p.waitForTimeout(560);await step();console.log(i,...await p.evaluate(()=>[document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};


for(let i of [48,49,25,7,41,18,9,10,11]){
 await go(i);await p.waitForTimeout(150);
 if(i===25){
   await key('e');await step();await p.waitForTimeout(400);
   await shot('03-教室后排');await key('x');await shot('04-入座');await key('b');await shot('05-课间');await key('q');
 }else if(i===18){
    await key('e');await shot('08-操场');await key('q')
 }else await shot(({48:'01-林荫道',49:'02-白塔转角',7:'06-德源楼内院',41:'07-东湖',9:'09-罗竹风像',10:'10-刘谦初纪念广场',11:'11-永进无止'})[i]);
}
console.log('complete',await p.evaluate(()=>[document.body.dataset.mode,localStorage.getItem('pdyz.walk.stamps'),document.querySelector('#failure').textContent]));
}finally{await b.close()}})();
