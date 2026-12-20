'use strict'
global.window=global;const assert=require('assert');
require('../../Walk/nav.js');require('../../Walk/route.js');
const nav=WalkNav,X=u=>(u-700)/2.6,Y=v=>(1635-v)/2.6;
function straight(x,y,to){
 for(let i=0;i<Math.ceil(Math.abs(to-y)/.05);i++){
   const yy=y+Math.sign(to-y)*i*.05;
   if(!nav.free(x,yy))return false;
   const p=nav.move(x,yy,0,Math.sign(to-y)*.05);
   if(Math.abs(p[0]-x)>.001||Math.abs(p[1]-yy-Math.sign(to-y)*.05)>.001)return false
 }
 return true;
}
nav.ready.then(()=>{
 let clear=0,widest=0,w=0,samples=0;
 for(let x=X(140);x<X(364);x+=.1){
   samples++;
   if(straight(x,Y(1172),Y(1201))){clear++;w++;widest=Math.max(w,widest)}
   else w=0;
 }
 console.log('Road to north edge of basketball',clear,'of',samples,'straight lanes at .10 m intervals; max width',widest/10,'m');
 const cross=straight(X(307.5),Y(1125),Y(1219));
 console.log('from track level through crossing to basketball',cross);
 for(const k of [307.5,161.6,206.8,252,297.2,342.4])console.log('lane',k,straight(X(k),Y(1172),Y(1193)));
 const rows=[[103.846,150,243.654],[52.308,95.769,258.077],[102.308,147.308,283.462],[114.231,163.462,322.5],[51.154,93.846,322.308]];
 let count=0;
 for(const [l,r,c]of rows)for(const sign of [-1,1]){
   const x=sign>0?r:l;for(let i=-3;i<=3;i++){
     const y=c+i*1.24;
     for(const dx of [.85,1.65])assert(nav.free(x+dx*sign,y),[i,x,sign,y,dx]);
     count++
   }
 }
 console.log('Reachable devices:',count);
 assert(cross && clear/samples>.73)
});
