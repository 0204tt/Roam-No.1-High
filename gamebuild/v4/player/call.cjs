const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1440,height:560}});p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,730))});p.on('pageerror',e=>console.error(e));
await p.setContent('<body style="margin:0;background:#b7af9b">');for(const n of ['engine','student'])await p.addScriptTag({path:path.resolve('../../../Walk/'+n+'.js')});
await p.evaluate(()=>{let T=THREE,g=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}),s=new T.Scene(),c=new T.OrthographicCamera(-2.4,2.4,.934,-.934,.01,60);g.setSize(1440,560);g.setClearColor(0xc7c6bf);document.body.append(g.domElement);let sun=new T.DirectionalLight(0xffefd7,2.38),sky=new T.HemisphereLight(0xfffaff,0x9799aa,1.81);sun.position.set(-.68,1,.5);s.add(sun,sky);c.position.set(0,.89,8);
for(let i=0;i<7;i++){let a=makeStudent();a.root.position.x=(i-3)*.65;a.root.rotation.y=[Math.PI,1.57,0,-2,.72,-1.57,-2.2][i];s.add(a.root);for(let k=0;k<128;k++)a.update(.016,i===4?3.2:0,i===6?3:0,i===6,i===3||i===5)}
g.render(s,c)});
await p.screenshot({path:'latest.jpg',quality:97});
}finally{await b.close()}})();
