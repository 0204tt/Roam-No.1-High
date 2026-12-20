const fs=require('fs'),e=require("esbuild"),{chromium}=require('playwright-core');
(async()=>{
const src=e.buildSync({stdin:{contents:"window.THREE=require('three')",resolveDir:__dirname},bundle:true,write:false,format:'iife',minify:true});
fs.writeFileSync(__dirname+'/three.js',src.outputFiles[0].text);
fs.writeFileSync(__dirname+'/play.html',`<!doctype html><meta charset='utf-8'><style>body{margin:0;background:skyblue}canvas{display:block}</style><script src=three.js></script><script src=../../Walk/football.js></script><body><script>
const T=THREE,scene=new T.Scene(),camera=new T.PerspectiveCamera(75,innerWidth/innerHeight,.1,1000),renderer=new T.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth,innerHeight);document.body.appendChild(renderer.domElement);
scene.background=new T.Color(0x93bcd1);
let hemi=new T.HemisphereLight(0xfffaff,0xb1aaa3,1.7);
let light=new T.DirectionalLight(0xffffff,2.25);light.position.set(-.68,1,.5);
scene.add(hemi);scene.add(light);
function object(mesh,color,x,y,z,a=0){
 const obj=new T.Mesh(mesh,new T.MeshStandardMaterial({color}));obj.position.set(x+Kick.spot.x,y+.136,z-Kick.spot.y);obj.rotation.x=a;scene.add(obj);
}
object(new T.PlaneGeometry(100,100),0x479881,0,.015,0,-Math.PI/2);
object(new T.BoxGeometry(7.32,.12,.12),0xfefefe,0,2.47,11);
for(const x of [-3.66,3.66])object(new T.BoxGeometry(.12,2.44,.12),0xfefefe,x,1.25,11);
Kick.start(scene,camera,console.log,console.log);
function paint(){renderer.render(scene,camera);}
paint();
</script>`);
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking']});
try{
for(const isMobile of [false,true]){
 const context=await browser.newContext({viewport:isMobile?{width:390,height:730}:{width:1120,height:630},hasTouch:isMobile});
 const page=await context.newPage();
 page.on('pageerror',err=>console.error(err));page.on('console',msg=>console.log(msg.text()));
 await page.goto("file:///"+__dirname.replaceAll('\\','/')+'/play.html');
 await page.waitForFunction('window.Kick&&Kick.active');
 if(!isMobile)await page.keyboard.down('Space');
 else{const loc=await page.locator('.throw').boundingBox();await page.mouse.move(loc.x+35,loc.y+14);await page.mouse.down();}
 await page.evaluate(()=>{for(let i=0;i<46;i++)Kick.update(1/60);paint()});
 await page.screenshot({path:__dirname+'/proof'+Number(isMobile)+'.png'});
 if(!isMobile)await page.keyboard.up('Space');else await page.mouse.up();
 console.log(await page.evaluate(()=>{for(let i=0;i<135;i++)Kick.update(1/60);paint();return Kick.stats}));
 await page.keyboard.press('KeyE');
 console.log('exit',await page.evaluate(()=>!Kick.active));
 await page.close();
}
}finally{await browser.close()}
})()
