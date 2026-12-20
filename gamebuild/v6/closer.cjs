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
const go=async(i,door=false)=>{await key('m');await mode("map");await click('#places [data-pt="'+i+'"]');if(i===52)await view('map');await click(door?'#entryDoor':'#travel');await p.waitForTimeout(460);await step();console.log(i,...await p.evaluate(()=>[document.body.dataset.mode,document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};

await p.evaluate(async()=>{
 window.r=makeInterior("class","中教学楼 · 101 教室");window.gl=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
 gl.setSize(1344,756);window.q=new THREE.PerspectiveCamera(60,16/9,.066,60);
 console.log('scene',r.type,r.scene.userData.teacher.name)
});
await p.waitForTimeout(580);
for(let [name,x,y,h,X,Y,H,f] of [
 ['board',2.57,3.45,1.68,2.36,6.2,2.04,45],
 ['teacher',-1.96,2.48,1.61,-1.74,5.33,1.18,44],
 ['books',.765,-.65,1.21,.75,-.16,.742,46],
 ['front',-.35,2.63,1.52,-.15,5.92,1.834,62],
 ['paper',-.5,4.535,1.89,-.19,5.25,1.14,44],
 ['lecture',-.32,1.37,1.59,-.13,5.88,1.92,47],
 ['student',.74,-.77,1.28,.31,6.1,1.88,54]]){
 const data=await p.evaluate(([x,y,h,X,Y,H,f])=>{
   q.position.set(x,h,-y);q.lookAt(X,H,-Y);q.fov=f;q.updateProjectionMatrix();
   r.scene.userData.teacher.userData.update(2);gl.render(r.scene,q);return gl.domElement.toDataURL('image/jpeg',.96).split(',')[1]
 },[x,y,h,X,Y,H,f]);
 fs.writeFileSync('inside_'+name+'.jpg',Buffer.from(data,'base64'))
}
}finally{await b.close()}})();
