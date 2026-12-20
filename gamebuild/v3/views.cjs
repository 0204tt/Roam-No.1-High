const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
let tag=process.argv[2]||'new',set=process.argv[3]||'front';
const shots={
sports:[['baskets',-213,102,1.73,-174,129,1.74],['wside',-213,106,17,-165,129,0],['southwall',-132,185,1.75,-155,213,.62],['volley',-135,161,1.75,-114,153,1.68],['track',-80,267,1.74,-119,274,1.8],['above',-92,186,24,-144,204,0]],
front:[['far',1,-20,1.72,30,73,6.8],['front',28,36,1.75,31,71,7.3],['east',68,52,1.75,49,77,6.5],['end',76,77,1.75,52,81,6.2],['door',52,53,1.75,53,72,4],['eastside',90,59,1.72,40,76,5.7],['endnorth',55,106,1.8,39,84,5]],
places:[['gate',12.8,-115.5,1.76,10.2,-91,2.2],['street',136.55,143.5,1.83,120,148,1.75],['gate2',12.8,-104,1.75,12,-22,3],['luo',39.37,211.08,1.75,47.45,211,1.61],['liu',149.45,187.8,1.75,136.4,186.24,1.6],['road',132,145.6,1.77,122,149,1.73],['west',-22,249.42,1.75,-32,249.42,3],['north',-5.96,274.6,1.75,-5.96,284.59,2.94]],
inside:[['south',-50.77,54,1.75,-50.77,66,3.3],['ins',-50.77,64.23,2.25,-62,64.23,1.96],['in2',3.65,76.54,2.25,7,75,2],['deyuan',24.5,159.15,1.78,10,159.15,2.18],['deyin',13.82,159.15,2.25,-7,159.15,2],['deyout',1.5,159.15,1.75,15,159.15,2]],
};
shots.show=Object.values(shots).flat().filter(([n])=>['street','wside','above','track','volley','baskets','deyuan','deyout','front','door','endnorth','east'].includes(n));
shots.show.push(['lowfront',-95.8,300,1.75,-89,310,1.1],['lowside',-94.8,321,1.77,-91,307,1.3],
['lowend',-122,196,1.79,-132,190,.94],['newdoor',-97,329,1.77,-87,331,1.6],['northnet',-109.6,178,1.74,-113,160,1.1],
['through',-91,232,1.8,-93,254,1.25],['stand',-86.3,263,2.2,-110,279,1.25],['overview',-10,-87,510,-10,145,0]);
fs.writeFileSync('look.html','<!doctype html><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','campus','grove','people','stage'].map(n=>'<script src="../../Walk/'+n+'.js"></script>').join(''));
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1248,height:702}});p.on('console',m=>{if(m.type()==='error') console.log(m.text().slice(0,1050))});p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/look.html');await p.evaluate(async()=>{window.s=await openCampus(view,()=>{},false);s.renderer.info.autoReset=false});
for(let [name,x,y,h,a,bb,c]of shots[set]){
let [base,perf]=await p.evaluate(([x,y,h,a,b,c])=>{let q=s.camera;q.position.set(x,h,-y);q.lookAt(a,c,-b);q.fov=66;q.near=.168;q.updateProjectionMatrix();s.renderer.info.reset();s.draw(2,.01);return [view.toDataURL("image/jpeg",.93).split(',')[1],s.renderer.info.render]},[x,y,h,a,bb,c]);
fs.writeFileSync(tag+'_'+name+'.jpg',Buffer.from(base,'base64'));console.log(name,perf.calls,perf.triangles)
}
}finally{await b.close()}})();
