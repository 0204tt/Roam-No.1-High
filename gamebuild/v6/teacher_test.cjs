const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try{
let p=await b.newPage({viewport:{width:1120,height:810}});
await p.addScriptTag({path:'../../Walk/engine.js'});
await p.addScriptTag({path:'../../Walk/teacher.js'});
for(let i=0;i<2;i++) {
console.log(await p.evaluate((i)=>{
const T=THREE,s=new T.Scene(),r=new T.WebGLRenderer({antialias:true});
document.body.innerHTML='';document.body.style.margin='0';r.setSize(1120,810);document.body.appendChild(r.domElement);s.background=new T.Color(0xdddddd);
const camera=new T.OrthographicCamera(-1.382,1.382,1,-1,.01,9);camera.position.set(0,.9,4);
s.add(new T.HemisphereLight(0xeef7ff,0xcbb8a2,2.18)); let light=new T.DirectionalLight(0xffefd2,1.12);light.position.set(-7,8,-2);s.add(light);
let obj=makeTeacher(T);obj.position.x=-.78; obj.rotation.y=i*1.54;s.add(obj);
let head=makeTeacher(T);head.scale.setScalar(4.5);head.position.set(.74,-5.82,0);head.rotation.y=i*.92;s.add(head);r.render(s,camera);return {tr: r.info.render.triangles/2, bounds:new T.Box3().setFromObject(obj).getSize(new T.Vector3())};
},i));await p.screenshot({path:'teacher_review'+i+'.jpg',quality:96});}
}finally{await b.close()}})();
