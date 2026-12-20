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
await step();await shot('00-全景');console.log('preview ok');
}finally{await b.close()}})();
