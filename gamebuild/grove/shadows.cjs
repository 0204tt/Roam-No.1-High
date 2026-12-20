const {chromium}=require('playwright-core'), fs=require('fs'), path=require('path');
const {buildSync}=require('esbuild');process.chdir(__dirname);
buildSync({absWorkingDir:__dirname,entryPoints:['../node_modules/three/build/three.module.js'],bundle:true,format:'iife',globalName:'THREE',outfile:'test3.js'});
fs.writeFileSync('test.html','<!DOCTYPE html><html><body style="margin:0"><script src="test3.js"></script><script src="../../Walk/grove.js"></script></body></html>');
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try{
let p=await b.newPage({viewport:{width:916,height:516}});p.on('console',m=>console.log(m.text().slice(0,960)));p.on('pageerror',e=>console.log(String(e)));
await p.goto('file:///'+path.resolve('test.html').replace(/\\/g,'/'));
await p.evaluate(async()=>{
let T=THREE,s=new T.Scene(),cam=new T.PerspectiveCamera(66,916/516,.08,750),rr=new T.WebGLRenderer({preserveDrawingBuffer:true,antialias:true});
rr.setSize(916,516);document.body.appendChild(rr.domElement);
s.background=new T.Color(0xcee1f7);s.fog=new T.FogExp2(0xdce3ec,.0043);
let d=new T.DirectionalLight(0xfff2d8,2.25);rr.shadowMap.enabled=true;d.castShadow=true;d.shadow.mapSize.set(1536,1536);Object.assign(d.shadow.camera,{left:-38,right:38,top:38,bottom:-38,near:.1,far:135});d.shadow.camera.updateProjectionMatrix();d.shadow.bias=-.00038;s.add(d.target);d.position.set(-34,50,25);
s.add(d,new T.HemisphereLight(0xfffaff,0xb1aaa3,1.7));
let p=new T.Mesh(new T.PlaneGeometry(1800,1800),new T.MeshLambertMaterial({color:0xa9a38e}));
p.rotation.x=-Math.PI/2;s.add(p);p.receiveShadow=true;
const u=await window.makeGrove(s);
window.shot=(x,y,z,a,b,c)=>{
 d.position.set(x-34,50,-y+25);d.target.position.set(x,0,-y);cam.position.set(x,z,-y);cam.lookAt(a,c,-b);u(cam,0,.016);rr.render(s,cam);console.log(JSON.stringify(rr.info.render));
 return rr.domElement.toDataURL('image/jpeg',.94);
};
});
for(let [i,args] of [[155,0,1.72,155,35,7],[151.9,-12,1.67,150,-6,4],[-127,-19,1.65,-108,12,7],[0,-120,106,0,45,0]].entries()){
let image=await p.evaluate(v=>window.shot(...v),args);
fs.writeFileSync('shadow'+i+'.jpg',Buffer.from(image.split(',')[1],'base64'));
}
}finally{await b.close()}
})();
