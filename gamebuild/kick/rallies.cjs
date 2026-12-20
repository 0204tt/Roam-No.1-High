const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
fs.writeFileSync('rallies.html','<!doctype html><meta charset="utf-8"><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','campus','grove','people','stage','play','sport'].map(n=>'<script src="../../Walk/'+n+'.js"></script>').join(''));
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:970,height:550}});p.on('console',m=>console.log(m.text().slice(0,1600)));p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/rallies.html');await p.evaluate(async()=>window.s=await openCampus(view,(i,j)=>console.log(i,j),false));
for(const flag of [true,false]){
await p.evaluate(sh=>{Juggle.start(s.scene,s.camera,sh,null,v=>console.log('SCORE',v));s.draw(1,.016);},flag);
for(let i of [0,1,2]){
 await p.evaluate(i=>{if(i===1){Juggle.tap();Juggle.update(.13);Juggle.update(.13);Juggle.update(.06);}if(i===2){while(!Juggle.canHit)Juggle.update(.033);Juggle.update(.1);}s.draw(i+1,.016);console.log(Juggle.stats);},i);
 await p.screenshot({path:'rally'+flag+i+'.png'});
}
await p.evaluate(()=>{Juggle.tap();for(let i=0;i<350;i++){Juggle.update(1/30);if(Juggle.canHit)Juggle.tap();}console.log(Juggle.stats);Juggle.exit()});
}
}finally{await b.close()}})()
