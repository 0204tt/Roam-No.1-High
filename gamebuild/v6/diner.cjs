const {chromium}=require('playwright-core'),fs=require('fs');process.chdir(__dirname);
fs.writeFileSync("dining.html",'<meta charset="utf-8"><body>'+['engine','maps','album','peers','cafeteria','dining'].map(t=>'<script src="../../Walk/'+t+'.js"></script>').join(''));
(async()=>{
let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try{
let p=await b.newPage();
p.on('console',m=>console.log(m.text().slice(0,940)));p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/dining.html');
await p.evaluate(()=>{window.r=new THREE.WebGLRenderer({antialias:true});r.setSize(1000,563);window.c=new THREE.PerspectiveCamera(68,1000/563,.06,85)});
for(let west of [true,false]){
await p.evaluate(w=>{
 const ts=performance.now();window.a=makeDining(w?'西餐厅':'北餐厅');console.log('building time',Math.round(performance.now()-ts)+'ms');
 const path=[[11.2,-11.9],[8.9,-11.9],[1.81,-11.9],[1.81,11.8],[-4.8,11.8],[-4.8,15],[1.81,15],[1.81,11.8],[1.81,15],[14.99,15],[14.99,16.45],[14.99,14.15]];
 if(!w)path.reverse();let x=a.x,y=a.y;
 if(!a.free(x,y)||a.exitAt(x,y)||a.wingAt(x,y)!==(w?'food':'dining')||a.free(-1.48,13.5))throw Error('spawn, wing or screen error '+[x,y]);
 for(let [u,v] of path){[x,y]=a.move(x,y,u-x,v-y);if(Math.hypot(x-u,y-v)>.02)throw Error('blocked '+[u,v]+' actual '+[x,y]);}
 if(a.exitAt(x,y)!==(w?'dining':'food'))throw Error('door! '+[x,y]);
 console.log('PASS',w?'West -> North':'North -> West',a.exitAt(x,y));
},west);
for(let [tag,x,y,yaw,ang] of west?[['west',8.9,-11.9,-1.18,0],['junction',1.81,8,-.47,-.02],['side',1.81,15.1,1.21,0],['door',8.72,-11.9,1.57,-.02]]:[['north',14.99,16.45,-.27,0],['reverse',1.81,19,-2.75,0],['exit',14.99,17,3.14,0]]){
let data=await p.evaluate(([x,y,yaw,ang])=>{c.position.set(x,1.65,-y);c.rotation.set(ang,-yaw,0,'YXZ');r.render(a.scene,c);console.log('calls/triangles',r.info.render.calls,r.info.render.triangles);return r.domElement.toDataURL("image/jpeg",.91).split(',')[1]},[x,y,yaw,ang]);fs.writeFileSync('dine_'+tag+'.jpg',Buffer.from(data,'base64'))}
await p.evaluate(()=>a.close())}
}finally{await b.close()}
})()
