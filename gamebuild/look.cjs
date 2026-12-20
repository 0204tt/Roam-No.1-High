const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
fs.writeFileSync('look.html','<!doctype html><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','campus','grove','stage'].map(n=>'<script src="../Walk/'+n+'.js"></script>').join(''));
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:970,height:550}});p.on('console',m=>console.log(m.text().slice(0,1600)));p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/look.html');await p.evaluate(async()=>window.s=await openCampus(view,(i,j)=>console.log(i,j),false));
for(let [name,x,y,h,a,bb,c]of [['top',-40,-144,516,-60,141,0],['gate',13,-90,1.75,-2,69,7],['pool',1,-19,1.75,1,0,2],['hall',-9,170,1.87,-24,166,5.3],['lake',155,-47,1.8,184,20,3],['stone',133,145,1.9,127,153,1.83]]){
let base=await p.evaluate(([x,y,h,a,b,c])=>{let q=s.camera;q.position.set(x,h,-y);q.lookAt(a,c,-b);s.draw(2,.01);console.log(JSON.stringify(s.renderer.info.render));return view.toDataURL("image/jpeg",.92).split(',')[1]},[x,y,h,a,bb,c]);
fs.writeFileSync('check_'+name+'.jpg',Buffer.from(base,'base64'));console.log(name)
}
}finally{await b.close()}})();
