const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
fs.writeFileSync('look.html','<!doctype html><meta charset="utf-8"><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','campus','grove','stage','play','football'].map(n=>'<script src="../../Walk/'+n+'.js"></script>').join(''));
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:970,height:550}});p.on('console',m=>console.log(m.text().slice(0,1600)));p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/look.html');await p.evaluate(async()=>window.s=await openCampus(view,(i,j)=>console.log(i,j),false));
await p.evaluate(()=>{Kick.start(s.scene,s.camera);s.draw(1,.016)});
for(let i of [0,1,2,3]){
 await p.evaluate(i=>{if(i===1)Kick.shoot(.66);for(let j=0;j<({0:0,1:20,2:21,3:95}[i]);j++)Kick.update(1/60);s.draw(i+1,.016);console.log(Kick.stats);},i);
 await p.screenshot({path:'field'+i+'.png'});
}
}finally{await b.close()}})()
