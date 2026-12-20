const fs=require("fs"),path=require('path'),{chromium}=require('playwright-core');
process.chdir(__dirname);
const [tag="try",base="../../Walk",type="summary",len="17",sz="1280"]=process.argv.slice(2);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--ignore-gpu-blocklist']});
 try{
 let p=await b.newPage({viewport:{width:+sz,height:Math.round(+sz*9/16)}});
 p.on('console',m=>{if(['error','log'].includes(m.type()))console.log(m.text().slice(0,230))});p.on('pageerror',e=>console.log('ERROR '+String(e).slice(0,400)));
 fs.writeFileSync('stage.html','<!doctype html><meta charset="utf-8"><style>body{margin:0}canvas{width:100vw;height:100vh}</style><canvas id="view"></canvas>'+['engine','maps','nav','campus','grove','people','stage'].map(n=>'<script src="'+base+'/'+n+'.js"></script>').join(''));
 await p.goto('file:///'+path.resolve('stage.html').replaceAll('\\','/'));
 await p.evaluate(async type=>{
   window.a=await openCampus(view,()=>{},type.includes('eco'));window.c=a.camera;window.r=a.renderer; window.sc=a.scene;r.info.autoReset=false;
   let gl=r.getContext(),ex=gl.getExtension('WEBGL_debug_renderer_info');console.log(ex?gl.getParameter(ex.UNMASKED_RENDERER_WEBGL):'unk',THREE.REVISION);
   let forms=new Map();window.dets=new Map();
   sc.traverse(o=>{if(!o.geometry)return;
     const old=o.onBeforeRender;
     o.onBeforeRender=function(...args){
       let i=o.geometry.index,n=Math.min(o.geometry.drawRange.count,i?.count||o.geometry.attributes.position.count)/3*(o.count??1);
       let k=o.userData.grp||o.name.slice(0,7)||o.type;
       const record=dets.get(o)||[o.name,k,0,0,o.userData.sizes?.map(n=>n/3),o.userData.bounds?.getSize(new THREE.Vector3()).toArray().map(Math.round)];
       record[2]+=Math.round(n);record[3]++;dets.set(o,record);return old.apply(o,args)
     }
   })
   if(type.includes('lite'))a.density(.7)
   if(type.includes('notrees'))sc.getObjectByName('林木 · 秋色').visible=false
   if(type.includes('nocards')){sc.getObjectByName('林木 · 秋色').traverse(o=>{if(o.name.includes("远景"))o.layers.disable(0)})}
   if(type.includes('nonear')){sc.getObjectByName('林木 · 秋色').traverse(o=>{if(o.name.includes("实景"))o.layers.disable(0)})}
   if(type.includes('nodist')){for(let o of sc.children)if(o.userData.sizes&&['70','30','20'].includes(o.userData.grp))o.layers.disable(0)}
   if(type.includes('nocampus')){for(let o of sc.children)if(o.userData.sizes)o.layers.disable(0)}
 },type);
 const views=[['gate',12.8,-115.5,1.73,-.12],['garden',-42,44,1.75,.76],['pool',0,-26,1.72,0],['dorm',34.3,233,1.88,.97],['track',-129,202,1.73,-.31]];
 let dict={};
 for(let t of views){
  if(type.includes('short')&&!['gate','garden'].includes(t[0]))continue;
  const out=await p.evaluate(async ([q,n,type])=>{
    c.position.set(q[1],q[3],-q[2]);c.fov=68;c.near=.157;c.far=2650;c.updateProjectionMatrix();
    let d=[];
    const draw=(i)=>{
     c.rotation.set(.044,-q[4]-.37*Math.sin(i*.079),0,'YXZ');c.updateMatrixWorld();r.info.reset();dets.clear();a.draw(1+i/40,.025);
    };
    draw(0);
    const total=r.info.render.triangles;
    let data=Array.from(dets.values()).sort((a,b)=>b[2]-a[2]);
    let gps={};for(const v of data)gps[v[1]]=(gps[v[1]]||0)+v[2];
    let groups=Object.entries(gps).sort((a,b)=>b[1]-a[1]).slice(0,10).map(([k,v])=>k+':'+Math.round(v/1000)).join(' ')
    let last=0,marks=[],per=[];
    const raf=()=>new Promise(f=>requestAnimationFrame(f));
    for(let i=-6;i<n;i++){
       await raf();let start=performance.now();draw(i);
       if(i>=0){d.push(start-last);marks.push(performance.now()-start);per.push(r.info.render.triangles)}
       last=start;
    }
    let avg=x=>Math.round(x.reduce((a,b)=>a+b)/x.length*10)/10;
    return {info:[q[0],total,r.info.render.calls,avg(per),avg(d),avg(marks),groups],data,d};
  },[t,+len,type]);
  console.log(out.info.join(' '));dict[t[0]]=out;
  if(!type.includes('ns'))await p.screenshot({path:tag+'_'+t[0]+'.jpg',quality:92});
  fs.writeFileSync(tag+'_detail.json',JSON.stringify(dict))
 }
 }finally{await b.close()}
})()
