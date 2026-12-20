const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),assert=require('assert/strict');
process.chdir(__dirname);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--ignore-gpu-blocklist']});
 try{
  const p=await b.newPage({viewport:{width:1370,height:646}}),errors=[];
  p.on('pageerror',e=>errors.push(String(e).slice(0,270)));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,210))});
  await p.goto('file:///'+path.resolve('../../漫游一中.html').replaceAll('\\','/'));
  const wait=async name=>p.waitForFunction(n=>document.body.dataset.mode===n,name,{polling:50,timeout:25000});
  const photo=name=>p.screenshot({path:'aspect_'+name+'.jpg',quality:92});
  await wait('home'); await p.waitForTimeout(240);
  await photo('wide');await p.setViewportSize({width:960,height:748});await p.waitForTimeout(330);await photo('narrow');
  await p.setViewportSize({width:1370,height:646});await p.waitForTimeout(420);
  await p.evaluate(()=>document.getElementById('begin').click());await wait('fly');
  await p.waitForFunction(()=>arrival.currentTime>.2);
  for(let i of [7.94,8.29,8.43]){
   await p.evaluate(t=>{arrival.pause();arrival.currentTime=t},i);
   await p.waitForFunction(()=>!arrival.seeking);await p.waitForTimeout(75);await photo(String(i).replace('.',''));
   console.log(i,await p.evaluate(()=>[arrival.currentTime,arrival.style.transform,view.style.transform,arrival.style.opacity]));
  }
  await p.evaluate(()=>arrival.play());await wait('walk');await photo('end');
  const replay=async()=>{await p.keyboard.press('h');await wait('panel');await p.getByText('重看航拍',{exact:true}).click();await wait('home')};
  await replay();await p.waitForTimeout(395);
  await p.evaluate(()=>{arrival.play=()=>Promise.reject(new Error('Simulate media unavailable'));document.getElementById('begin').click()});
  await wait('fly');await p.waitForTimeout(530);
  assert.deepEqual(await p.evaluate(()=>[arrival.style.opacity,view.style.transform]),['0','']);
  await p.keyboard.press('Space');await wait('walk');
  await replay();await p.setViewportSize({width:405,height:810});await p.waitForTimeout(410);await photo('phone');
  await p.evaluate(()=>document.getElementById('begin').click());await wait('fly');await p.waitForTimeout(785);
  assert.deepEqual(await p.evaluate(()=>[arrival.paused,arrival.style.opacity,view.style.transform]),[true,'0','']);
  await p.keyboard.press('Escape');await wait('walk');assert.deepEqual(errors,[]);
  console.log('PASS letterbox, narrow, gate dissolve, media fallback, portrait, Escape');
 }finally{await b.close()}
})()
