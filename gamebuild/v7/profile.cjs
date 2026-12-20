const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--enable-gpu','--ignore-gpu-blocklist']});try{
let p=await b.newPage({viewport:{width:1280,height:720}});
p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,950))});p.on('pageerror',e=>console.log('ERROR',String(e)));
await p.addInitScript(()=>{window.ops=[];window.requestAnimationFrame=fn=>ops.push(fn);window.t=0;window.step=(n=1,d=.06)=>{for(let i=0;i<n;i++){t+=d*1e3;ops.splice(0).forEach(f=>f(t))}};});
await p.addInitScript(()=>{let _open;Object.defineProperty(window,'openCampus',{configurable:true,get:()=>_open,set:fn=>{_open=async(...args)=>{let a=window.app=await fn(...args);a.renderer.info.autoReset=false;return a}}})});
await p.goto('file:///'+path.resolve(process.argv[2]||'../../漫游一中.html').replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:120,timeout:40000});
const view=(n)=>p.screenshot({path:'view_'+n+'.jpg',quality:88});
const step=()=>p.evaluate(()=>step());

const click=async sel=>p.evaluate(s=>document.querySelector(s).click(),sel);
const key=async k=>p.keyboard.press(k);
const shot=async n=>{let data=await p.evaluate(()=>{step();return document.querySelector('#view').toDataURL('image/jpeg',.95).split(',')[1]});fs.writeFileSync('raw_'+n+'.jpg',Buffer.from(data,'base64'))};
const mode=async m=>{let q=await p.evaluate(()=>document.body.dataset.mode);if(q!==m)throw Error('EXPECTED '+m+' GOT '+q)};
const go=async(i,door=false)=>{await key('m');await mode("map");await click('#places [data-pt="'+i+'"]');if(i===52)await view('map');await click(door?'#entryDoor':'#travel');await p.waitForTimeout(460);await step();console.log(i,...await p.evaluate(()=>[document.body.dataset.mode,document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};

console.log(await p.evaluate(()=>{let gl=app.renderer.getContext(),e=gl.getExtension('WEBGL_debug_renderer_info');return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}));
await step();await click('#begin');
for(let i=0;i<12;i++)console.log(await p.evaluate(()=>{
 let gl=app.renderer.getContext(),px=new Uint8Array(4),r=app.renderer.info; r.reset();let a=performance.now();step(1,.68); let d=performance.now()-a;
 gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);return [Math.round(app.camera.position.y),r.render.triangles,r.render.calls,Math.round(d),Math.round(performance.now()-a),view.width,document.body.dataset.mode].join(' ')
}));
}finally{await b.close()}})();
