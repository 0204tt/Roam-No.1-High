const {chromium}=require('playwright-core'),fs=require('fs');process.chdir(__dirname);
fs.writeFileSync("test.html",'<meta charset="utf-8"><body>'+['engine','maps','album','rooms','peers','cafeteria'].map(t=>'<script src="../../../Walk/'+t+'.js"></script>').join(''));
(async()=>{
let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try{
let p=await b.newPage();
p.on('console',m=>console.log(m.text().slice(0,420)));p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+__dirname.replaceAll('\\','/')+'/test.html');
await p.evaluate(()=>{window.r=new THREE.WebGLRenderer({antialias:true});r.setSize(1000,563);window.c=new THREE.PerspectiveCamera(68,1000/563,.06,54)});
for(let west of [true,false]){
await p.evaluate(w=>{window.a=makeInterior('cafe',w?'西餐厅':'北餐厅');console.log('can walk',a.move(a.x,a.y,0,24).join(','))},west);
for(let [tag,x,y,yaw,ang] of [['main',1.81,-12.46,.39,0],['mid',1.81,-2.2,.8,-.23],['counter',7.94,4.8,1.13,0],['seats',2.45,-1.54,1.14,-.22]]){
let r=await p.evaluate(([x,y,yaw,ang])=>{c.position.set(x,1.65,-y);c.rotation.set(ang,-yaw,0,'YXZ');r.render(a.scene,c);console.log('calls/triangles',r.info.render.calls,r.info.render.triangles);return r.domElement.toDataURL("image/jpeg",.91).split(',')[1]},[x,y,yaw,ang]);fs.writeFileSync((west?'west':'north')+tag+'.jpg',Buffer.from(r,'base64'))}
await p.evaluate(()=>a.close())}
}finally{await b.close()}
})()
