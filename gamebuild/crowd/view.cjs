const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');
process.chdir(__dirname);
fs.writeFileSync('check.html','<!DOCTYPE html><html><meta charset="utf-8"><body style="margin:0"><script src="../grove/test3.js"></script><script src="../../Walk/campus.js"></script><script src="../../Walk/people.js"></script></body></html>');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{
 const page=await b.newPage({viewport:{width:880,height:500}});
 page.on('pageerror',e=>console.log(e.toString()));page.on('console',m=>console.log(m.text().slice(0,120)));
 await page.goto('file:///'+path.resolve('check.html').replace(/\\/g,'/'));
 await page.evaluate(async()=>{
 const T=THREE,s=new T.Scene(),cam=new T.PerspectiveCamera(41,880/500,.08,380),r=new T.WebGLRenderer({preserveDrawingBuffer:true,antialias:true});
 r.setSize(880,500);document.body.appendChild(r.domElement);
 s.background=new T.Color(0xcbe3fa);let d=new T.DirectionalLight(0xfff8f4,2.42);
 d.position.set(-18,24,12);s.add(d,new T.HemisphereLight(0xf8fbff,0xd7c9b7,1.8));
 let ground=new T.Mesh(new T.PlaneGeometry(1300,1300),new T.MeshBasicMaterial({color:0xc1bba7}));ground.rotation.x=-Math.PI/2;ground.position.y=.111;s.add(ground);
 let ms=[];
 let bytes=Uint8Array.from(atob(SITE_PACK),c=>c.charCodeAt(0)),buf=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),off=0;
 for(let [name,grp,count,size] of SITE_META){
  if(grp!=='60'){off+=16*count+4*size;continue;}
  let raw=new Int32Array(buf,off,count*3);off+=12*count;
  let points=new Float32Array(count*3);
  for(let k=0;k<3;k++){let q=0;for(let j=0;j<count;j++)points[3*j+k]=(q+=raw[k*count+j])*.00025;}
  let colorRaw=new Uint8Array(buf,off,4*count);off+=4*count;
  let colors=new Float32Array(3*count);
  for(let j=0;j<count;j++)for(let k=0;k<3;k++) colors[j*3+k]=(colorRaw[j*4+k]/255)**2.2;
  let ix=new Int32Array(buf,off,size);off+=4*size;for(let j=1;j<size;j++)ix[j]+=ix[j-1];
  let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(points,3));g.setAttribute('color',new T.BufferAttribute(colors,3));g.setIndex(new T.BufferAttribute(new Uint16Array(ix),1));g.computeBoundingSphere();g.computeBoundingBox();g.computeVertexNormals();
  let ob=new T.Mesh(g,new T.MeshLambertMaterial({side:T.DoubleSide,flatShading:true,vertexColors:true}));ob.name=name;ob.userData={grp,bounds:g.boundingBox};s.add(ob);ms.push(ob);
 }
 let fn=peopleMotion(ms);console.log(await fn.ready);
 fn(0);
 window.pic=(name,t)=>{
   fn(t);
   let o=ms.find(m=>m.name.includes(name));
   let c=o.geometry.boundingSphere.center;cam.position.copy(c).add(new T.Vector3(name.includes('骑')?4:1.54,.69,name.includes('田径')?7:-4));cam.lookAt(c);
   ground.position.y=name.includes('骑')?.087:.108;
   r.render(s,cam);return r.domElement.toDataURL('image/jpeg',.9);
 };
 });
 for(let [i,args] of [['背影',5.45],['田径 · 西',34],['北环 · 骑行',8.5]].entries()){
 let data=await page.evaluate(a=>pic(...a),args);
 fs.writeFileSync('view'+i+'.jpg',Buffer.from(data.split(',')[1],'base64'));
 }
 }finally{await b.close()}
})();
