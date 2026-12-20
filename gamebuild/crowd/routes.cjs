global.window=global;
const fs=require('fs');
let src=fs.readFileSync(__dirname+'/../../Walk/people.js','utf8').replace("const init=inflate()", "const init=inflate()").replace('async function inflate()', 'window.route=path;window.meta=META;async function inflate()');
eval(src);
require('../../Walk/nav.js');
(async()=>{
  await WalkNav.ready;
  for(let [name,n,vx,vz,period,parts] of meta){
    let moving=vx||vz;
    let bad=[],dz=0,lowY=5,highY=-10;
    for(let p of parts){
      let max= p[4]==='run'?184:moving?16:.1;
      let fail=0;
      for(let t=0;t<max;t+=.15){
        let [x,z]=route(p,t,vx,vz,15.958);
        if(!WalkNav.free(x,-z))fail++;
        else{
          let h=WalkNav.floor(x,-z);
          lowY=Math.min(lowY,h);highY=Math.max(highY,h);dz=Math.max(Math.abs(h-p[3]),dz);
        }
      }
      if(fail)bad.push(fail);
    }
    if(true)console.log(name,parts.length,bad.map(x=>Math.round(x*.15*10)/10), lowY.toFixed(3),highY.toFixed(3),dz.toFixed(3));
  }
})();
