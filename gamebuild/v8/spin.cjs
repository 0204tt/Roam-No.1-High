const fs=require('fs'),path=require("path"),{chromium}=require('playwright-core');
process.chdir(__dirname);
const [tag="run",file="../../漫游一中.html",w="1280",mode="def",tasks='turn,third,move,pool,room',secs="4"]=process.argv.slice(2);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--ignore-gpu-blocklist']});
 try{
 const p=await b.newPage({viewport:{width:+w,height:Math.round(+w*9/16)}}),errors=[];
 p.on('console',m=>{if(m.type()==="error"){console.log(m.text().slice(0,180));errors.push(m.text().slice(0,180))}});p.on('pageerror',e=>errors.push(String(e).slice(0,320)));
 await p.addInitScript(eco=>{localStorage.clear();if(eco)localStorage.setItem("pdyz.walk.eco","true")},mode==="eco");
 await p.goto('file:///'+path.resolve(file).replaceAll('\\','/'));const wait=s=>p.waitForFunction(st=>document.body.dataset.mode===st,s,{timeout:35000});await wait("home");
 await p.evaluate(()=>document.querySelector('#skipIntro').click());await wait('walk');await p.waitForTimeout(560);
 console.log("home",await p.evaluate(()=>[view.width,view.height,document.body.dataset.view]));
 if(mode.includes('noshade'))await p.evaluate(()=>{const proto=CanvasRenderingContext2D.prototype;const fill=proto.stroke;proto.stroke=function(...a){if(this.canvas.width!==256)return fill.apply(this,a)}});
 if(mode.includes('noDOM'))await p.addStyleTag({content:'body *:not(#view) {visibility:hidden!important}'});
 const reports={};
 for(let task of tasks.split(',')){
   if(task==='third'||task==='move')await p.keyboard.press('g');
   if(task==='room'){await p.keyboard.press('c');await wait('room')}
   if(!['room','third','turn','move'].includes(task)){
     await p.keyboard.press('m');await wait('map');await p.evaluate(k=>{document.querySelector('#places [data-pt="'+(k==='pool'?2:k)+'"]').click();document.getElementById('travel').click()},task);await wait('walk')
   }
   await p.waitForTimeout(550);
   let data=await p.evaluate(([task,sec])=>new Promise(done=>{
     let frames=[],begin=performance.now(),last=begin;
     const key=task==='move'?'KeyW':'ArrowRight';
     if(task==='move')window.dispatchEvent(new KeyboardEvent("keydown",{code:"KeyR"}));
     window.dispatchEvent(new KeyboardEvent("keydown",{code:key}));
     const tick=ms=>{
       const now=performance.now(),ts=now-begin;
       frames.push([Math.round(ts),Math.round((now-last)*10)/10,view.width,Math.round(ms),...(window.obs||[])]);
       last=now;
       if(ts<1000*sec)requestAnimationFrame(tick);
       else {window.dispatchEvent(new KeyboardEvent("keyup",{code:key}));done({frames,mode:document.body.dataset.mode,where:document.getElementById("location").textContent,third:document.body.dataset.view});}
     };requestAnimationFrame(tick)
   }),[task,+secs]);
   const f=data.frames,ints=f.map(v=>v[1]).sort((a,b)=>a-b),fps=1000*f.length/f.at(-1)[0];
   console.log(task,data.mode,data.where,data.third,'fps',fps.toFixed(1),'ms50',ints[Math.floor(ints.length*.5)],'ms95',ints[Math.floor(ints.length*.95)],'max',ints.at(-1),'long>50',ints.filter(t=>t>50).length,'width',[...new Set(f.map(v=>v[2]))].join(','));
   reports[task]=data;
   fs.writeFileSync(tag+'_frames.json',JSON.stringify(reports));
   await p.screenshot({path:tag+'_play_'+task+'.jpg',quality:91});
 }
 if(errors.length)throw Error(errors.join(';').slice(0,300));
 }finally{await b.close()}
})()
