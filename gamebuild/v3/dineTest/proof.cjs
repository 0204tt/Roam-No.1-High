const {chromium}=require('playwright-core'),fs=require('fs');process.chdir(__dirname);
fs.writeFileSync('frame.html','<!doctype html><meta charset=utf-8><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','campus','people','stage'].map(n=>'<script src="'+(n==='campus'?'':'../../../Walk/')+n+'.js"></script>').join(''));
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:940,height:526}});p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/frame.html');await p.evaluate(async()=>{window.makeGrove=async()=>()=>{};window.s=await openCampus(view,()=>{},false)});
for(let [name,x,y,h,a,bb,c]of [['n',-5.96,274.6,1.75,-5.96,285,3.5],['w',-22,249.42,1.75,-32,249.42,3.44],['road',136.55,143.5,1.83,120,148,1.75],['stone',131.1,146.3,1.83,127.6,153.25,1.61]]){
let base=await p.evaluate(([x,y,h,a,b,c])=>{let q=s.camera;q.position.set(x,h,-y);q.lookAt(a,c,-b);q.fov=66;q.near=.105;q.updateProjectionMatrix();s.draw(2,.01);return view.toDataURL("image/jpeg",.92).split(',')[1]},[x,y,h,a,bb,c]);
fs.writeFileSync(name+'.jpg',Buffer.from(base,'base64'));console.log(name)}
}finally{await b.close()}})();
