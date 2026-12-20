const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),assert=require('assert/strict');
process.chdir(__dirname);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try {
   const p=await browser.newPage({viewport:{width:928,height:522}});
   const errors=[];
   p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
   p.on('pageerror',e=>errors.push(String(e)));
   await p.addInitScript(()=>{
     const queue=[];window.requestAnimationFrame=f=>queue.push(f);
     let ms=0;
     window.step=(n=1,t=90)=>{while(n--){ms+=t;queue.splice(0).forEach(f=>f(ms))}};
   });
   const file=path.resolve(process.argv[2]||'../../漫游一中.html');
   console.log('Testing',file,fs.statSync(file).mtime);
   await p.goto('file:///'+file.replaceAll('\\','/'));
   await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:90,timeout:60000});
   const step=(n=1)=>p.evaluate(i=>window.step(i),n);
   const press=k=>p.keyboard.press(k);
   const info=async note=>{
     const state=await p.evaluate(()=>{
       const text=id=>document.getElementById(id)?.textContent.trim().replace(/\s+/g,' ');
       return {mode:document.body.dataset.mode,perspective:document.body.dataset.view,seat:text('inSeat'),study:text('classTime'),act:text('localDo'),failure:text('failure')}
     });
     console.log(note,state);
     assert.equal(errors.length,0,errors.join(' '));
     return state;
   };
   const shot=async name=>p.screenshot({path:'qa_room_'+name+'.jpg',quality:89});
   const enter=async()=>{
     await press('c');
     await p.waitForFunction(()=>document.body.dataset.mode==='room',null,{polling:60});
     await p.waitForTimeout(360);await step();
     let state=await info('C');
     assert.equal(state.mode,'room');
     assert.equal(state.act,'E 切换课件');
   };
   const run=async(k,n)=>{
     await p.keyboard.down('Shift');await p.keyboard.down(k);await step(n);
     await p.keyboard.up(k);await p.keyboard.up('Shift');await step();
   };
   await step();await p.evaluate(()=>document.querySelector('#skipIntro').click());await step();
   assert.equal((await info('start')).mode,'walk');
   await enter();
   await press('x');await step();
   assert.equal((await info('X down')).seat,'X 起身');
   await press('e');await step();
   assert.equal((await info('E page')).seat,'X 起身');
   await press('x');await step();
   assert.equal((await info('X up')).seat,'X 入座');
   await press('g');await step();
   assert.equal((await info('G third')).perspective,'third');
   await press('g');await step();
   assert.equal((await info('G first')).perspective,'first');
   await press('b');await step();
   assert.equal((await info('B off')).study,'B 上课');
   await press('b');await step();
   assert.equal((await info('B on')).study,'B 下课');
   await run('d',6);
   await shot('rear');
   assert.equal((await info('at rear door')).act,'E 从后门出去');
   await press('e');await step();
   assert.equal((await info('E rear')).mode,'walk');
   await enter();
   await run('d',6);await run('w',13);
   await shot('front');
   assert.equal((await info('at front door')).act,'E 从前门出去');
   await press('e');await step();
   assert.equal((await info('E front')).mode,'walk');
   console.log('PASS C / X / E / G / B / Shift+D,W / E (both classroom doors)');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
