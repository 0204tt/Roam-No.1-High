'use strict';
const {chromium}=require('playwright-core'),fs=require('fs');process.chdir(__dirname);
const shots=[{"id":5,"x":-79.61538461538461,"y":222.3076923076923,"z":1.95,"X":-45.38461538461538,"Y":181.53846153846152,"Z":16.2,"lens":18.35,"shift":0.054,"yaw":2.44315411676027,"pitch":0.2615531221957343,"fov":57.77729057981208,"approxPitch":0.3670994922064158},{"id":13,"x":39.61538461538461,"y":115,"z":2.05,"X":-38.07692307692307,"Y":148.07692307692307,"Z":4.4,"lens":29,"shift":0.08,"yaw":-1.1682968804433917,"pitch":0.02782310564468297,"fov":38.492063602975115,"approxPitch":0.12680888471016807}];
fs.writeFileSync('matched.html','<!doctype html><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','route','campus','grove','people','stage'].map(n=>'<script src="../../Walk/'+n+'.js"></script>').join(''));
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{
 const p=await browser.newPage({viewport:{width:1056,height:594}});
 const trial=process.argv.includes('--trial');
 if(trial){
  const js=fs.readFileSync('../../Walk/stage.js','utf8')
    .replace(/'if\(p\.y>\.45&&p\.z< -178[^']*'/,"''")
    .replace('site.material.color.set(s[8])','site.material.color.set(s[8]).multiplyScalar(1.17)')
    .replace('outgoingLight+=bounce;', 'if(id==1){float lit=smoothstep(.1,.28,outgoingLight.r);float shine=lit*pow(max(0.,dot(normal,normalize(normalize(vViewPosition)+directionalLights[0].direction))),10.);shine*=.37+.37*smoothstep(.59,.73,dot(normal,normalize(vViewPosition)));outgoingLight*=vec3(.71,.93,1.1);outgoingLight+=vec3(.205,.3,.325)*shine;}if(id==6)outgoingLight*=vec3(1.24,1.21,1.36);if(id==5)outgoingLight*=.62;outgoingLight+=bounce;');
  await p.route('**/stage.js',r=>r.fulfill({status:200,contentType:'text/javascript',body:js}));
 }
 p.on('console',m=>console.log(m.text().slice(0,800)));
 p.on('pageerror',e=>console.log(String(e)));
 await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/matched.html');
 await p.evaluate(async()=>{window.s=await openCampus(view,(i,j)=>{},false)});
 for(let i=0;i<shots.length;i++){
 const shot=shots[i];
 const status=await p.evaluate(([{x,y,z},ref])=>{
 const nav=WalkNav,path=makeRoute(12.8,-90.8,x,y);
 let length=0,mismatch=0,hmax=0;
 for(let i=1;i<path.length;i++){
 const [x0,y0]=path[i-1],[x1,y1]=path[i],n=Math.ceil(Math.hypot(x1-x0,y1-y0)/.06);
 length+=Math.hypot(x1-x0,y1-y0);
 for(let j=0;j<n;j++){
 let x=x0+(x1-x0)*(j/n),y=y0+(y1-y0)*(j/n);
 if(!nav.free(x,y))mismatch++;
 hmax=Math.max(hmax,Math.abs(nav.floor(x,y)-nav.floor(x+(x1-x0)/n,y+(y1-y0)/n)));
 }
 }
 let radius=50;
 for(let a=-48;a<=48;a++)for(let b=-48;b<=48;b++)if(!nav.free(x+a/8,y+b/8))radius=Math.min(radius,Math.hypot(a,b)/8);
 return {x,y,z,floor:nav.floor(x,y),free:nav.free(x,y),radius,nearest:nav.nearest(x,y),route:length,legs:path.length-1,mismatch,hmax,cross:makeRoute(ref.x,ref.y,x,y).length};
 },[shot,shots[1-i]]);console.log(status);
 for(const hour of (process.argv.includes('--all')?[0,1,2]:[0])){
 const base=await p.evaluate(([{id,x,y,z,X,Y,Z,shift,fov},hour])=>{
 const q=s.camera;
 q.position.set(x,z,-y);q.lookAt(X,Z,-Y);q.fov=fov;
 q.setViewOffset(innerWidth,innerHeight,0,-shift*innerWidth,innerWidth,innerHeight);
 q.updateProjectionMatrix();s.hour(hour,id===5?'spire':'island');s.draw(2,.01);
 return view.toDataURL('image/jpeg',.96).split(',')[1]
 },[shot,hour]);
 fs.writeFileSync((trial?'trial_':'matched_')+shot.id+'_'+hour+'.jpg',Buffer.from(base,'base64'));console.log('saved',shot.id,hour)
 }
 }
 }finally{await browser.close()}
})();
