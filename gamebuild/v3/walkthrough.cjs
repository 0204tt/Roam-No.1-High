// Follow a computed walking route with actual sliding collision rather than only querying the mask.
const fs=require("fs");global.window=global;process.chdir(__dirname);
const html=fs.readFileSync('../../漫游一中.html','utf8');
const scripts=[...html.matchAll(/<script>\s*([\s\S]*?)<\/script>/ig)].map(m=>m[1]);
let find=t=>scripts.find(s=>s.includes(t));
eval(find('window.WalkNav={'));eval(find('window.makeRoute='));eval(find('window.otherStops='));
(async()=>{
await WalkNav.ready;
const nav=WalkNav, rad=Math.PI/180, Hoops={spot:{x:(342.4-700)/2.6,y:(1635-1397)/2.6-8.2}}, Sprint={spot:{x:-190.71,y:740/2.6+Math.PI*18.4}};
const src=find('const places=['),places=eval(src.slice(src.indexOf('const places=['),src.indexOf(' let glassShot=')).replace('await nav.ready;','')+'\nplaces');
let pass=0;
for(const k of [25,26,50,27,51,8,14,32,22,5,20,21,18,16,9,10,11,6,7]){
 let p=places[k], [x,y]=[places[0].x,places[0].y], coords=makeRoute(x,y,p.x,p.y);
 let dist=0, err=0;
 for(const [a,b] of coords.slice(1)){
    const len=Math.hypot(a-x,b-y), n=Math.ceil(len/.054),dx=(a-x)/n,dy=(b-y)/n;
    dist+=len;
    for(let j=0;j<n;j++) [x,y]=nav.move(x,y,dx,dy);
    err=Math.max(err,Math.hypot(x-a,y-b))
 }
 const result=err<.01&&Math.hypot(p.x-x,p.y-y)<.01; pass+=Number(result);
 console.log(result?'OK':'CHECK',k+1,p.n,dist.toFixed(1)+' m, max deviation '+err.toFixed(3)+' m')
}
console.log(pass,'walks passed');
})()
