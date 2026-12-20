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
shots.new=[
['de',20.31,159.91,2.21,10.49,159.53,2.018,62],['de2',9.55,159.73,2.25,19.66,159.75,2.21,64],['cafe',15.82,160.42,2.27,12.95,158,2.021,62],['facade',32.73,161.92,1.79,22.7,159.75,2.52,53],
['south',-11.63,130.01,1.76,-10.1,142.3,2.96,46],['in',-50.77,64.23,2.23,-60,64.23,2.01,66],['in2',3.654,76.538,2.23,-6,76.54,2.21,63],
['bad',-122.08,96.35,1.76,-123.54,112,1.56,65],['bad2',-97.91,126.31,1.76,-115.51,138.45,1.51,64],
['shop',-29.38,210.8,1.8,-32.485,201.03,2.87,42],['guard',19,-105.8,1.6,27,-96,2,43],['guard2',-19,-105.8,1.6,-27,-96,2,43],
['gate',12.8,-115.5,1.74,0,-65,5.6,50],['flag',1,-59,17.9,1.2,-47.45,18.5,15]];
shots.detail=[
['hall',17.18,159.37,2.28,9.47,159.97,1.66,71],['wide',18.01,160.27,2.36,10.83,159.65,1.85,68],['post',16.11,159.19,2.22,14.39,162.45,1.82,55],
['west',-48.85,64.01,2.28,-56.07,64.14,1.86,66],['north',25.015,160.21,1.99,14.12,159.5,2.16,69],
['bad',-131.83,96.53,2.34,-119.63,102.55,1.28,62],['net',-89.23,122.29,2.12,-113.02,136.52,1.07,45],['badtop',-88.26,86.71,20.76,-122.90,108.31,1.03,45],
['shop',-33.935,212.86,2.17,-32.56,201.252,3.05,36],['booth',14.17,-108.03,1.68,29.42,-96.43,2.23,31],
['gate',-7.1,-121.43,2.97,-5,-93.67,3.268,46],['flag',4,-74.61,9.63,1.25,-47.45,18.59,8],
['east',34.51,159.87,1.77,22.08,159.725,2.82,38],['close',28.88,158.29,1.77,22.08,159.725,2.46,60]];
shots.done=[
 ['hall',17.55,159.94,2.28,9.22,159.62,1.75,67],['cafe',16.31,160.95,2.22,12.759,158.31,1.923,54],['first',-49.28,64.09,2.26,-56.07,64.18,1.89,67],
 ['second',5.166,76.42,2.311,-3,76.5,1.781,66],['door',26.4,159.51,1.86,14.07,159.712,2.154,62],
 ['before',3.35,-117.17,2.474,0,-62.71,5.78,40],['flag0',5.8,-66.4,5.57,1.4,-47.33,18.51,11],['flag1',5.8,-66.4,5.57,1.4,-47.33,18.51,11],
 ['flag2',5.8,-66.4,5.57,1.4,-47.33,18.51,11],['net',-131,96.13,2.11,-121.07,101.02,1.597,56],['side',16.9,-105.33,1.698,26.92,-96,2,38],
 ['exterior',32.77,161.78,1.655,22.84,159.84,2.955,49],['south',-11.03,128.54,1.81,-9.74,142.42,3.34,48],
 ['shop',-34.471,211.863,2.09,-32.4,201.19,2.84,38]];
shots.all=[...shots.base,...shots.court,...shots.north];
fs.writeFileSync('look.html','<!doctype html><meta charset="utf-8"><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','campus','grove','people','stage'].map(n=>'<script src="../../Walk/'+n+'.js"></script>').join(''));
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1248,height:702}});p.on('console',m=>{if(m.type()==='error') console.log(m.text().slice(0,1050))});p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/look.html');await p.evaluate(async()=>{window.s=await openCampus(view,()=>{},false);s.renderer.info.autoReset=false});
for(let [name,x,y,h,a,bb,c,f]of shots[set]){
let [base,perf]=await p.evaluate(([x,y,h,a,b,c,f,n])=>{let q=s.camera;q.position.set(x,h,-y);q.lookAt(a,c,-b);q.fov=f;q.near=.168;q.updateProjectionMatrix();s.renderer.info.reset();s.draw(n==='flag0'?0:n==='flag1'?.77:n==='flag2'?1.6:2,.01);
const flag=s.scene.getObjectByName('升旗台 · 旗面');if(!flag)throw Error('no flag '+JSON.stringify(s.scene.children.filter(t=>t.userData.sizes?.[0]===13824).map(t=>t.name)));if(flag.geometry.drawRange.count!==13824)throw Error('flag LOD fault '+flag.geometry.drawRange.count);
return [view.toDataURL("image/jpeg",.93).split(',')[1],s.renderer.info.render]},[x,y,h,a,bb,c,f,name]);
fs.writeFileSync(tag+'_'+name+'.jpg',Buffer.from(base,'base64'));console.log(name,perf.calls,perf.triangles)
}
}finally{await b.close()}})();
