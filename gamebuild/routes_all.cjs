const fs=require('fs');global.window=global;process.chdir(__dirname);
const pkg=fs.readFileSync('../漫游一中.html','utf8');
const scripts=[...pkg.matchAll(/<script>\s*([\s\S]*?)<\/script>/ig)].map(m=>m[1]);
let find=t=>scripts.find(s=>s.includes(t));
eval(find('window.WalkNav={'));eval(find('window.makeRoute='));eval(find('window.otherStops='));
(async()=>{
await WalkNav.ready;
let Hoops={spot:{x:(342.4-700)/2.6,y:(1635-1397)/2.6-8.2}},Sprint={spot:{x:-190.71,y:740/2.6+Math.PI*18.4}},rad=Math.PI/180,nav=WalkNav;
const src=find('const places=['),places=eval(src.slice(src.indexOf('const places=['),src.indexOf(' let glassShot=')).replace('await nav.ready;','')+'\nplaces');
let ok=0,samples=0;
for(const p of places){
 let path=makeRoute(places[0].x,places[0].y,p.x,p.y),errors=0,steps=0;
 for(let i=1;i<path.length;i++){
   let [x,y]=path[i-1],[a,b]=path[i],n=Math.max(1,Math.ceil(Math.hypot(a-x,b-y)/.05));
   for(let k=0;k<=n;k++){
     if(!nav.free(x+(a-x)*k/n,y+(b-y)*k/n)){console.log('blocked segment',p.n,i,x,y,a,b,k,n,x+(a-x)*k/n,y+(b-y)*k/n);errors++}
     samples++;
   } steps+=n;
 }
 const valid=path.length>0&&errors===0&&nav.free(p.x,p.y);if(valid)ok++;
 console.log(p.i+1,p.id,valid?'ok':'ERROR','samples',steps,'blocked',errors)
}
console.log(ok+'/'+places.length,'tested points:',samples,'route samples')
if(ok!==places.length)process.exitCode=1;
})();
