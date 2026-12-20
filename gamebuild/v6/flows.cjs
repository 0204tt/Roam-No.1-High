const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');process.chdir(__dirname);
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
let p=await b.newPage({viewport:{width:1248,height:702}});
p.on('console',m=>{if(!m.text().includes('ReadPixels'))console.log(m.type(),m.text().slice(0,950))});p.on('pageerror',e=>console.log('ERROR',String(e)));
await p.addInitScript(()=>{window.ops=[];window.requestAnimationFrame=fn=>ops.push(fn);window.t=0;window.step=(n=1,d=.06)=>{for(let i=0;i<n;i++){t+=d*1e3;ops.splice(0).forEach(f=>f(t))}};});
await p.goto('file:///'+path.resolve(process.argv[2]||'../../漫游一中.html').replaceAll('\\','/'));await p.waitForFunction(()=>document.body.dataset.mode==='home',null,{polling:120,timeout:40000});
const view=(n)=>p.screenshot({path:'view_'+n+'.jpg',quality:88});
const step=()=>p.evaluate(()=>step());

const click=async sel=>p.evaluate(s=>document.querySelector(s).click(),sel);
const key=async k=>p.keyboard.press(k);
const shot=async n=>{let data=await p.evaluate(()=>{step();return document.querySelector('#view').toDataURL('image/jpeg',.95).split(',')[1]});fs.writeFileSync('raw_'+n+'.jpg',Buffer.from(data,'base64'))};
const mode=async m=>{let q=await p.evaluate(()=>document.body.dataset.mode);if(q!==m)throw Error('EXPECTED '+m+' GOT '+q)};
const go=async(i,door=false)=>{await key('m');await mode("map");await click('#places [data-pt="'+i+'"]');if(i===52)await view('map');await click(door?'#entryDoor':'#travel');await p.waitForTimeout(460);await step();console.log(i,...await p.evaluate(()=>[document.body.dataset.mode,document.querySelector('#location').textContent,document.querySelector('#action').textContent]));};

const assert=require('assert/strict');
let errors=[];
p.on('pageerror',e=>errors.push(String(e)));p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,190))});
await step();await click('#skipIntro');await step();
// Take a small sample of the slider from a real pointer drag.
await key('t');let el=await p.locator('#timeSlider').boundingBox();
let y=el.y+el.height*.5;
await p.mouse.move(el.x+el.width*.62,y);await p.mouse.down();await p.mouse.move(el.x+el.width*.733,y,{steps:12});await p.mouse.up();await step();
let value=Number(await p.locator('#timeSlider').inputValue());assert(value>1030&&value<1115);console.log('dragged to',value);
await key('ArrowLeft');assert.equal(await p.locator('#timeSlider').inputValue(),String(value-1));
await click('#skyClose');await key('t');await click('#sunView');await step();await key('p');await mode('photo');
assert(await p.locator('#save').getAttribute('href').then(a=>a.startsWith('data:image/jpeg')));
await key('Escape');await mode('walk');
await key('m');await click('#places [data-pt="45"]');assert(await p.locator('#entryDoor').isHidden());assert.equal(await p.locator('#travel').textContent(),'前往这里');await key('Escape');
await p.evaluate(()=>{
  // Integrate a whole known route segment per step using makeDining's own collision method.
  const create=makeDining;window.makeDining=title=>{
    const r=create(title),move=r.move;
    r.move=(a,b,dx,dy)=>{
      const [x,y]=next;
      const dest=move(a,b,x-a,y-b);
      if(Math.hypot(dest[0]-x,dest[1]-y)>.01)throw Error('route blocked '+JSON.stringify(next));
      return dest
    };return r;
  };
});
for(let [id,first,dest,path] of [[14,'西','北',[[1.81,-11.9],[1.81,15.0],[14.99,15],[14.99,14.15]]],[32,'北','西',[[14.99,15],[1.81,15],[1.81,-11.9],[11.20,-11.9]]]]){
  await go(id);await mode('room');
  await key('e');await mode('panel');await key('Escape');await mode('room');
  await p.keyboard.down('w');
  for(const pair of path){await p.evaluate(a=>{window.next=a;step()},pair)}
  await p.keyboard.up('w');await step();
  assert((await p.locator('#floatingBar > div').textContent()).startsWith(dest+'餐厅'));
  assert((await p.locator('#localDo').textContent()).includes(dest+'餐厅出门'));
  await key('e');await step();await mode('walk');assert((await p.locator('#location').textContent()).startsWith(dest+'餐厅'));
  console.log('PASS '+first+' -> '+dest+' : door, lunch, passage, other exit')
}
await p.setViewportSize({width:394,height:810});await click('#light');await step();await view('mobile');
assert(await p.locator('#skyPanel').isVisible());await click('[data-at="1240"]');await step();assert.equal(await p.locator('#clockTime').textContent(),'20:40');
await click('#skyClose');assert(await p.locator('#skyPanel').isHidden());
assert.deepEqual(errors,[]);console.log('PASS drag, arrows, photo, map 46, connected dining halls, narrow screen');
}finally{await b.close()}})();
