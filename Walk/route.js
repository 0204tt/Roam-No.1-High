/* WalkNav route: half-metre cached traversability, continuous visibility pruning. */
(function(){
'use strict';
let solve,cache;
function sight(a,b){
 const [x,y]=a,dx=b[0]-x,dy=b[1]-y;
 // Grid DDA: visit every touched 12.5 cm cell, not just samples near the line.
 let ix=Math.floor(x*8),iy=Math.floor(y*8);
 const tx=Math.floor(b[0]*8),ty=Math.floor(b[1]*8),sx=Math.sign(dx),sy=Math.sign(dy);
 const rx=dx?1/Math.abs(dx*8):Infinity,ry=dy?1/Math.abs(dy*8):Infinity;
 let ax=dx?(sx>0?ix+1-x*8:x*8-ix)*rx:Infinity;
 let ay=dy?(sy>0?iy+1-y*8:y*8-iy)*ry:Infinity;
 while(ix!==tx||iy!==ty){
  if(iy===ty||(ix!==tx&&ax<ay-1e-12)){ix+=sx;ax+=rx;}
  else if(ix===tx||ay<ax-1e-12){iy+=sy;ay+=ry;}
  else{
   // A centreline hitting a cell corner must clear both adjacent cells too.
   if(!WalkNav.free((ix+sx+.5)/8,(iy+.5)/8)||!WalkNav.free((ix+.5)/8,(iy+sy+.5)/8))return false;
   ix+=sx;iy+=sy;ax+=rx;ay+=ry;
  }
  if(!WalkNav.free((ix+.5)/8,(iy+.5)/8))return false;
 }
 return true;
}
function planner(){
 const W=896,H=1040,L=W*H,free=WalkNav.free;
 const status=new Uint8Array(L),opened=new Uint16Array(L),closed=new Uint16Array(L),prev=new Int32Array(L),cost=new Float32Array(L),ids=[],values=[];
 const X=i=>(i%W)*.5-225.9375,Y=i=>Math.floor(i/W)*.5-125.9375;
 const ok=i=>status[i]||(status[i]=free(X(i),Y(i))?1:2);
 const steps=[1,-1,W,-W,1+W,1-W,-1+W,-1-W];
 let end=0,stamp=0;
 function push(id,v){
  let i=end++;
  while(i){let j=(i-1)>>1;if(v>=values[j])break;
   ids[i]=ids[j];values[i]=values[j];i=j}
  ids[i]=id;values[i]=v;
 }
 function pop(){
  const id=ids[0],last=ids[--end],v=values[end];
  let i=0;
  while(2*i+1<end){
   let j=2*i+1;if(j+1<end&&values[j+1]<values[j])j++;
   if(v<=values[j])break;
   ids[i]=ids[j];values[i]=values[j];i=j;
  }
  ids[i]=last;values[i]=v;return id;
 }
 return (a,b)=>{
  if(++stamp>65534){opened.fill(0);closed.fill(0);stamp=1}
  end=0;
  const u=Math.round((a[0]+225.9375)*2),v=Math.round((a[1]+125.9375)*2);
  const goalX=(b[0]+225.9375)*2,goalY=(b[1]+125.9375)*2;
  for(let r=-2;r<=2;r++)for(let s=-2;s<=2;s++){
   const i=u+r+(v+s)*W;
   if(ok(i)!==1||!sight(a,[X(i),Y(i)]))continue;
   prev[i]=-1;opened[i]=stamp;cost[i]=Math.hypot(a[0]-X(i),a[1]-Y(i))*2;
   push(i,cost[i]);
  }
  let count=0;
  while(end&&count<450000){
   let i=pop();if(closed[i]===stamp)continue;
   closed[i]=stamp;count++;
   const x=X(i),y=Y(i);
   if(Math.abs(x-b[0])<1.2&&Math.abs(y-b[1])<1.2&&sight([x,y],b)){
    const path=[b];
    for(;i>=0;i=prev[i])path.push([X(i),Y(i)]);
    path.push(a);path.reverse();
    const out=[a];
    for(let k=0;k<path.length-1;){
     let low=k+1,high=path.length;
     while(low+1<high){
      const mid=(low+high)>>1;
      if(sight(path[k],path[mid]))low=mid;else high=mid;
     }
     out.push(path[low]);k=low;
    }
    return out;
   }
   for(let t=0;t<8;t++){
    let j=i+steps[t];
    if(closed[j]===stamp||ok(j)!==1)continue;
    let g=cost[i]+(t<4?1:1.4143);
    if(opened[j]===stamp&&cost[j]<=g+.0001)continue;
    const dx=(X(j)-x)/4,dy=(Y(j)-y)/4;
    if(!free(x+dx,y+dy)||!free(x+2*dx,y+2*dy)||!free(x+3*dx,y+3*dy))continue;
    if(t>=4){
     let clear=true;
     for(let h=0;h<4;h++)if(!free(x+h*dx,y+(h+1)*dy)||!free(x+(h+1)*dx,y+h*dy)){clear=false;break}
     if(!clear)continue;
    }
    prev[j]=i;opened[j]=stamp;cost[j]=g;
    const p=Math.abs(j%W-goalX),q=Math.abs(Math.floor(j/W)-goalY);
    push(j,g+1.19*(Math.max(p,q)+.4142*Math.min(p,q)));
   }
  }
  return [];
 };
}
window.makeRoute=(x,y,gx,gy)=>{
 if(!WalkNav.free(x,y)||!WalkNav.free(gx,gy))return [];
 const a=[x,y],b=[gx,gy];
 if(sight(a,b))return [a,b];
 if(cache&&cache.gx===gx&&cache.gy===gy&&Math.hypot(cache.x-x,cache.y-y)<7){
  for(let j=Math.min(5,cache.path.length-1);j>0;j--){
   if(sight(a,cache.path[j]))return [a,...cache.path.slice(j).map(p=>p.slice())];
  }
 }
 solve=solve||planner();const backward=gx < -128&&gy>75&&gy<171;
 const path=backward?solve(b,a).reverse():solve(a,b);
 cache={x,y,gx,gy,path:path.map(p=>p.slice())};
 return path;
};
})();
