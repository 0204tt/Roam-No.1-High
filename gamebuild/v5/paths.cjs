const fs=require('fs');global.window=global;process.chdir(__dirname);
for(const n of ['nav','route'])eval(fs.readFileSync('../../Walk/'+n+'.js','utf8'));
(async()=>{
const n=WalkNav;await n.ready;
function straight(name,x,y,a,b){
 let len=Math.hypot(a-x,b-y),j=Math.ceil(len/.05),blocks=[];
 for(let k=0;k<=j;k++){
  let u=x+(a-x)*k/j,v=y+(b-y)*k/j;
  if(!n.free(u,v))blocks.push([u,v].map(m=>+m.toFixed(2)))
 }
 console.log(name,blocks.length?['blocked',blocks[0],blocks.at(-1)]:['clear',n.floor(x,y),n.floor(a,b)]);
}
straight('Deyuan',4,159.75,32,159.75);
straight('DE',6.2,159.94,32,159.94);
straight('class W',-50.77,60,-50.77,68);
straight('class E',3.654,72,3.654,81);
straight('Class EW',7,76.538,-12,76.538);
straight('Class WW',-66,64.23,-46,64.23);
straight('store',-32.485,207.16,-32.485,201.94);
straight('hole',-10,136,-10,157);
straight('bad',-132,(1635-1339)/2.6,-120,(1635-1339)/2.6);
straight('bad2',-132,(1635-1382)/2.6,-124,(1635-1382)/2.6);
straight('bad3',-93,(1635-1308)/2.6,-106,(1635-1308)/2.6);
console.log('South route',JSON.stringify(makeRoute(-13,133,20.31,159.91)).slice(0,400));
})();
