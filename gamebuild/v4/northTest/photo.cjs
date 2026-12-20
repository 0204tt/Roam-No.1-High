const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
let tag=process.argv[2]||'new',set=process.argv[3]||'front';
const shots={
base:[['plaza',0,-54,8,0,65,9,35],['avenue',39.615,115,2,-11,136,3.4,43],['red',45,40,1.77,22,65,7,48],['bask',-151,178.08,1.72,-149,158,1.5,66],['wall',49.1,254.6,1.68,52.3,258,1.49,62]],
court:[['along',-192,177.6,1.77,-156,170,1.91,61],['south',-150.96,190,1.79,-151,168,1.45,58],['top',-134,207,25,-160,163,0,62],['fromcourt',-152,163,1.73,-150,183,1.76,60]],
north:[['angle',19,210,1.7,50,265,6,39],['green',48.35,254.6,1.68,52.3,258,1.49,59],['row',45.9,257,1.7,52.3,258,1.52,66],['detail',50.91,258,1.64,52.3,258,1.45,61],['alt',98.64,261,1.8,95.769,258.077,1.5,65]]};
shots.check=[['a',26,211,1.68,46,261,31],['b',27,218,1.68,46,261,28],['c',31,215,1.71,45,262,36],['d',34,216,1.7,45,260,33],['e',39,232,1.66,50,258,40],['f',37,230,1.66,46,258,45]];shots.all=[...shots.base,...shots.court,...shots.north];
fs.writeFileSync('look.html','<!doctype html><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','campus','grove','people','stage'].map(n=>'<script src="../../../Walk/'+n+'.js"></script>').join(''));
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:576,height:324}});p.on('console',m=>{if(m.type()==='error') console.log(m.text().slice(0,1050))});p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/look.html');await p.evaluate(async()=>{window.s=await openCampus(view,()=>{},false);s.renderer.info.autoReset=false});
for(let [name,x,y,h,a,bb,c,f]of shots[set]){
let [base,perf]=await p.evaluate(([x,y,h,a,b,c,f])=>{let q=s.camera;q.position.set(x,h,-y);q.lookAt(a,6,-b);q.fov=c;q.near=.168;q.updateProjectionMatrix();s.renderer.info.reset();s.draw(2,.01);return [view.toDataURL("image/jpeg",.93).split(',')[1],s.renderer.info.render]},[x,y,h,a,bb,c,f]);
fs.writeFileSync(tag+'_'+name+'.jpg',Buffer.from(base,'base64'));console.log(name,perf.calls,perf.triangles)
}
}finally{await b.close()}})();
