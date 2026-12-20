const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{spawn}=require('child_process'),{once}=require('events');
process.chdir(__dirname);
fs.writeFileSync('aerial.html','<!doctype html><meta charset="utf-8"><body style="margin:0"><canvas id="view" style="width:100vw;height:100vh;"></canvas>'+['engine','maps','nav','campus','grove','people','stage','flight'].map(n=>'<script src="../../Walk/'+n+'.js"></script>').join(''));
const bake=process.argv[2]==='bake', width=bake?1600:960,height=width*9/16;
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--ignore-gpu-blocklist']});
 let ff;
 try{
  const p=await b.newPage({viewport:{width,height}});let bad=false;
  p.on('console',m=>{if(m.type()==='error'){bad=true;console.log(m.text().slice(0,440))}});
  p.on('pageerror',e=>{bad=true;console.log('error',String(e))});
  await p.goto('file:///'+path.resolve('aerial.html').replaceAll('\\','/'));
  const count=await p.evaluate(async()=>{
    window.s=await openCampus(view,()=>{},false);return Math.round(60*entryFlight.seconds);
  });
  if(bake){
   ff=spawn(process.argv[3],['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate','60','-i','-','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','17','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','flight.mp4'],{stdio:['pipe','ignore','inherit'],windowsHide:true});
  }
  const samples=[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1],frames=bake?count:samples.length;
  const start=Date.now();
  for(let i=0;i<frames;i++){
   const u=bake?i/(count-1):samples[i];
   const jpeg=await p.evaluate(u=>{
     const c=s.camera;entryFlight.pose(c,u);s.draw(u*entryFlight.seconds,1/60,'record');
     return view.toDataURL('image/jpeg',.972).split(',')[1]
   },u);
   if(bad)throw Error('See WebGL error');
   const bytes=Buffer.from(jpeg,'base64');
   if(!bake||!(i%60)||i===frames-1){fs.writeFileSync((bake?'frame_':'test_')+i+'.jpg',bytes);console.log(i,frames,Date.now()-start)}
   if(bake&&!ff.stdin.write(bytes))await once(ff.stdin,'drain');
  }
  if(bake){ff.stdin.end();const [status]=await once(ff,'close');if(status!==0)throw Error('encode failed '+status);ff=null}
 }finally{if(ff)ff.stdin.end();await b.close()}
})()
