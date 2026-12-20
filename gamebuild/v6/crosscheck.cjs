// Check v6 art coordinates against the game's actual embedded collision field.
const fs=require('node:fs'),assert=require('node:assert/strict');
process.chdir(__dirname);
global.window=global;
require('../../Walk/nav.js');
const src=fs.readFileSync('../../src/campus.py','utf8');
const zebra=[...src.match(/for u,v,t in \[(.+)\]:\s+zebra\(u,v/)[1].matchAll(/\((\d+),(\d+),(pi\/2|0)\)/g)].map(([,u,v,t])=>[+u,+v,t!=='0']);
assert.equal(zebra.length,18);
const n=WalkNav,X=u=>(u-700)/2.6,Y=v=>(1635-v)/2.6;
function test(a,b){
 const dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy),steps=Math.ceil(L/.055);
 let floor=n.floor(...a),dz=0,at;
 for(let i=0;i<=steps;i++){
   const x=a[0]+i*dx/steps,y=a[1]+i*dy/steps;
   const z=n.floor(x,y);dz=Math.max(dz,Math.abs(z-floor));floor=z;
   if(!n.free(x,y)&&!at)at=[x,y];
 }
 const [fx,fy]=n.move(...a,dx,dy),[bx,by]=n.move(...b,-dx,-dy);
 const err=Math.max(Math.hypot(fx-b[0],fy-b[1]),Math.hypot(bx-a[0],by-a[1]));
 return {pass: !at && err<.06,at,err,dz};
}
const rounded=arr=>arr.map(x=>+x.toFixed(3));
function check(label,from,to,width=12){
 const d=test(from,to);
 const acrossX=Math.abs(to[0]-from[0])>Math.abs(to[1]-from[1]);
 let lanes=[];
 for(let k=-width;k<=width;k++){
   const shift=pt=>[pt[0]+(acrossX?0:k/8),pt[1]+(acrossX?k/8:0)];
   lanes.push(test(shift(from),shift(to)).pass?'.':'X');
 }
 console.log(d.pass?'PASS':'FAIL',label,lanes.join(''),(100*d.dz).toFixed(2)+'cm',d.at?rounded(d.at)+' '+rounded([d.at[0]*2.6+700,1635-2.6*d.at[1]])+' err='+d.err.toFixed(2):'');
 return {center:d,blocked:lanes.filter(x=>x==='X').length};
}
(async()=>{
 await n.ready;
 let legs=0,landings=0,roadways=0,roadLanes=0;
 for(const [u,v,vertical] of zebra){
   const w=vertical?({1295:12.4,1085:10.25,840:7.3,740:8.5})[v]:({485:11.6,790:12.5,1104:7.8})[u];
   const pt=t=>[X(u)+(vertical?0:t),Y(v)+(vertical?t:0)];
   // Crossing paint is 3 m wide. Probe all 25 lanes up to both actual road edges.
   const h=w/2;
   const {center,blocked}=check('zebra '+u+','+v,pt(-h),pt(h));
   assert(center.pass,'unreachable curb: '+[u,v]);
   legs+=2;
   // Site plan deliberately terminates several crossings at buildings/fences.
   // Report available straight depth at each side. Test a one metre landing
   // on all width samples; a partial landing is distinct from a closed crossing.
   for(const sign of [-1,1]) {
     let len=0;
     while(len<5&&n.free(...pt(sign*(h+len))))len+=.0625;
     let cnt=0;
     for(let k=-12;k<=12;k++) {
       const shifted=t=>{const p=pt(t);p[vertical?0:1]+=k/8;return p};
       if(test(shifted(0),shifted(sign*(h+1))).pass)cnt++;
     }
     const side=(vertical?['S','N']:['W','E'])[Number(sign>0)];
     if(len<2||cnt<25)console.log('  '+side+' depth '+len.toFixed(2)+' m; 1 m landing '+cnt+'/25');
     assert(cnt>0,'landing fully obstructed: '+[u,v]+side);
     landings++;
   }
 }
 for(const [v,lo,hi] of [[1006,790,958],[908,790,954],[840,790,1140],[740,485,1144],[1085,485,790]]) {
   const {blocked}=check('way v'+v,[X(lo),Y(v)],[X(hi),Y(v)]);
   assert.equal(blocked,0,'obstructed roadway: v'+v);
   roadways++;roadLanes+=25;
 }
 console.log('PASS',legs,'curbs;',landings,'landings (at least one one-metre approach);',roadways,'roads;',roadLanes,'two-way lanes');
})().catch(e=>{console.error(e);process.exitCode=1});
