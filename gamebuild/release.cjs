const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:938,height:578}});
p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,950))});p.on('pageerror',e=>console.log('ERROR',String(e)));
await p.addInitScript(()=>{window.ops=[];window.requestAnimationFrame=fn=>ops.push(fn);window.t=0;window.step=(n=1,d=.06)=>{for(let i=0;i<n;i++){t+=d*1e3;ops.splice(0).forEach(f=>f(t))}};});
await p.goto('file:///'+path.resolve(process.argv[2]||'../Walk/index.html').replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:120,timeout:40000});
const view=(n)=>p.screenshot({path:'focus_'+n+'.jpg',quality:88});
const step=()=>p.evaluate(()=>step());
await step();await step();await p.evaluate(()=>document.querySelector('#skipIntro').click());await step();
const click=async sel=>p.evaluate(s=>document.querySelector(s).click(),sel);
const key=async k=>p.keyboard.press(k);
const go=async i=>{await key('m');await click('#places [data-pt="'+i+'"]');if(i===25)await view('map');await click('#travel');await p.waitForTimeout(560);await step();console.log(i,...await p.evaluate(()=>[document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};


await key('m');
for(let i=0;i<=7;i++){
 await click('#zones [data-z="'+i+'"]');
 const r=await p.evaluate(()=>{let q=[...document.querySelectorAll('#mapPhoto .pin:not([hidden])')].map(e=>e.getBoundingClientRect());let overlap=0;
  for(let i=0;i<q.length;i++)for(let j=i+1;j<q.length;j++)if(Math.hypot(q[i].left+q[i].width/2-q[j].left-q[j].width/2,q[i].top+q[i].height/2-q[j].top-q[j].height/2)<.5*(q[i].width+q[j].width)-.5)overlap++;
  return [q.length,overlap]});
 console.log('zone',i,'pins/overlaps',...r);
}
await click('#places [data-pt="49"]');await click('#trace');await step();
console.log('GUIDE',await p.evaluate(()=>document.querySelector('#guidePin').textContent));
await key('m');await click('#trace');await step();
await key('m');await p.evaluate(()=>{let im=document.querySelector('#mapPhoto img'),r=im.getBoundingClientRect();im.dispatchEvent(new MouseEvent('click',{clientX:r.left+r.width*.23,clientY:r.top+r.height*.2}))});
await click('#trace');await step();await key('m');
console.log('FREE',await p.evaluate(()=>[document.querySelector('#description').textContent,document.querySelector('#trace').textContent]));
await click('#travel');await p.waitForTimeout(520);await step();
await key('h');await click('#modal .main');await step();
await go(25);await key('e');await step();await key('x');await step();await key('b');await key('e');await step();await key('q');await step();
console.log('complete',await p.evaluate(()=>[document.body.dataset.mode,localStorage.getItem('pdyz.walk.stamps'),document.querySelector('#failure').textContent]));
}finally{await b.close()}})();
