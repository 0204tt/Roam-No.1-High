const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
let tag=process.argv[2]||'new',set=process.argv[3]||'front';
const shots={
base:[['plaza',0,-54,8,0,65,9,35],['avenue',39.615,115,2,-11,136,3.4,43],['red',45,40,1.77,22,65,7,48],['bask',-151,178.08,1.72,-149,158,1.5,66],['wall',49.1,254.6,1.68,52.3,258,1.49,62]],
court:[['along',-192,177.6,1.77,-156,170,1.91,61],['south',-150.96,190,1.79,-151,168,1.45,58],['top',-134,207,25,-160,163,0,62],['fromcourt',-152,163,1.73,-150,183,1.76,60]],
north:[['angle',19,210,1.7,50,265,6,39],['green',48.35,254.6,1.68,52.3,258,1.49,59],['row',45.9,257,1.7,52.3,258,1.52,66],['detail',50.91,258,1.64,52.3,258,1.45,61],['alt',98.64,261,1.8,95.769,258.077,1.5,65]]};
shots.stills=[
['plaza',0,-45,6.73,.1,45,7.45,40],['wide',-.6,-38,5.41,0,46,6.7,44],
['tower',-79.62,222.31,1.86,-50,188,13,58],['gable',37,230,1.66,46,258,6,45],
['wside',-213,106,17,-165,129,0,66],['volley',-135,161,1.75,-114,153,1.68,66],['lowside',-94.8,321,1.77,-91,307,1.3,66],['newdoor',-97,329,1.77,-87,331,1.6,66],['northnet',-109.6,178,1.74,-113,160,1.1,66],
['overview',-10,-87,510,-10,145,0,66],['east',68,52,1.75,49,77,6.5,66],['deyuan',24.5,159.15,1.78,10,159.15,2.18,66],['street',136.55,143.5,1.83,120,148,1.75,66],['west',-22,249.42,1.75,-32,249.42,3,66],['north',-5.96,274.6,1.75,-5.96,284.59,2.94,66]];
shots.all=[...shots.base,...shots.court,...shots.north];
fs.writeFileSync('look.html','<!doctype html><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','campus','grove','people','stage'].map(n=>'<script src="../../Walk/'+n+'.js"></script>').join(''));
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1248,height:702}});p.on('console',m=>{if(m.type()==='error') console.log(m.text().slice(0,1050))});p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/look.html');await p.evaluate(async()=>{window.s=await openCampus(view,()=>{},false);s.renderer.info.autoReset=false});
for(let [name,x,y,h,a,bb,c,f]of shots[set]){
let [base,perf]=await p.evaluate(([x,y,h,a,b,c,f])=>{let q=s.camera;q.position.set(x,h,-y);q.lookAt(a,c,-b);q.fov=f;q.near=.168;q.updateProjectionMatrix();s.renderer.info.reset();s.draw(2,.01);return [view.toDataURL("image/jpeg",.93).split(',')[1],s.renderer.info.render]},[x,y,h,a,bb,c,f]);
fs.writeFileSync(tag+'_'+name+'.jpg',Buffer.from(base,'base64'));console.log(name,perf.calls,perf.triangles)
}
}finally{await b.close()}})();
