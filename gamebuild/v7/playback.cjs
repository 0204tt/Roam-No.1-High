// Use a live clock, no fake RAF or automatic frame stepping, no capture during playback.
const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),assert=require('assert/strict');
process.chdir(__dirname);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--ignore-gpu-blocklist']});
 try{
  const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[];
  p.on('pageerror',e=>errors.push(String(e)));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,490))});
  await p.goto('file:///'+path.resolve(process.argv[2]||'../../漫游一中.html').replaceAll('\\','/'));
  const wait=async name=>p.waitForFunction(n=>document.body.dataset.mode===n,name,{polling:50,timeout:35000});
  await wait('home');console.log('ready',await p.evaluate(()=>{const v=document.querySelector('#arrival');return v?[v.duration,v.readyState,v.currentSrc.slice(0,12),v.videoWidth,v.error?.message]:null}));
  console.log(await p.evaluate(()=>new Promise((resolve,reject)=>{
    const v=document.querySelector('#arrival'),start=performance.now();let last=start,times=[],seen=0,media=0;const streak=[],bumps=[];let drop=0;
    document.getElementById('begin').click();
    function tick(){
      const t=performance.now();
      if(v){media=Math.max(media,v.currentTime);if(v.style.opacity==='1')seen++}
      if(v){const lost=v.getVideoPlaybackQuality().droppedVideoFrames;if(lost!==drop){streak.push([v.currentTime.toFixed(2),lost-drop].join(':'));drop=lost}if(t-last>37)bumps.push([v.currentTime.toFixed(2),Math.round(t-last)].join(':'))}
      times.push(t-last);last=t;
      if(t-start>24000)reject(Error('playback timeout'));
      else if(document.body.dataset.mode==='fly')requestAnimationFrame(tick);
      else{
        const q=v?.getVideoPlaybackQuality();
        times.sort((a,b)=>a-b);
        resolve({streak:streak.join(', '),bumps:bumps.join(', '),seconds:(t-start)/1000,raf:times.length,p50:times[Math.floor(times.length*.5)],p95:times[Math.floor(times.length*.95)],max:times.at(-1),seen,media,frames:q?.totalVideoFrames,dropped:q?.droppedVideoFrames,loc:document.getElementById('location').textContent,mode:document.body.dataset.mode});
      }
    }requestAnimationFrame(tick)
  })));
  await wait('walk');
  if(!process.argv[2]){
   await p.screenshot({path:'after.jpg',quality:90});
   await p.keyboard.press('h');await wait('panel');await p.getByText('重看航拍',{exact:true}).click();await wait('home');
   await p.evaluate(()=>document.getElementById('begin').click());await wait('fly');await p.waitForTimeout(1050);
   console.log('replay',await p.evaluate(()=>[arrival.currentTime,arrival.style.opacity]));
   await p.screenshot({path:'replay.jpg',quality:90});
   await p.keyboard.press('Space');await wait('walk');
   assert(await p.evaluate(()=>arrival.paused&&arrival.style.opacity==='0'));
   await p.keyboard.press('t');await p.evaluate(()=>document.querySelector('[data-at="1038"]').click());await p.keyboard.press('Escape');
   await p.keyboard.press('h');await wait('panel');await p.getByText('重看航拍',{exact:true}).click();await wait('home');
   await p.evaluate(()=>document.getElementById('begin').click());await wait('fly');await p.waitForTimeout(1610);
   console.log('live',await p.evaluate(()=>[arrival.paused,arrival.style.opacity,view.width]));
   await p.screenshot({path:'live.jpg',quality:91});
   await p.evaluate(()=>document.querySelector('#skip').click());await wait('walk');
   assert.equal(await p.locator('#clockTime').textContent(),'17:18');
   assert(await p.evaluate(()=>arrival.paused&&arrival.style.opacity==='0'));
   await p.keyboard.press('m');await wait('map');console.log('PASS replay, skip, sunset and map');
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close()}
})()
