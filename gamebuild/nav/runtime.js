/* Pingdu campus walk | Blender X east, Y north, Z up. Static capsule height + connected floor.
   12.5 cm collision grid, 2 cm heights; data encoded below for a local offline launch. */
(function(){
'use strict';
const S=8,W=448*S,H=520*S,X=226*S,Y=126*S;
let surface;
const ready=(async ()=>{
 const raw=atob('@DATA@'), src=new Uint8Array(raw.length);
 for(let i=0;i<raw.length;i++)src[i]=raw.charCodeAt(i);
 const stream=new Blob([src]).stream().pipeThrough(new DecompressionStream('gzip'));
 surface=new Uint8Array(await new Response(stream).arrayBuffer());
 if(surface.length!==W*H)throw Error('导航地面数据不完整');
})();
function val(u,v){
 return surface&&u>=0&&u<W&&v>=0&&v<H ? surface[v*W+u] : 0;
}
function free(x,y){
 return !!val(Math.floor(x*S)+X,Math.floor(y*S)+Y);
}
function floor(x,y){
 // Gentle continuous eye-line over curbs and stair treads. Ignore walls, water and abrupt drops.
 const u=x*S+X-.5,v=y*S+Y-.5,ix=Math.round(u),iy=Math.round(v);
 const center=val(ix,iy);
 let sum=0,w=0;
 for(let b=iy-2;b<=iy+2;b++)for(let a=ix-2;a<=ix+2;a++){
  const h=val(a,b);
  if(!h||(center&&Math.abs(center-h)>14))continue;
  const q=6.25-(u-a)**2-(v-b)**2;
  if(q<=0)continue;
  sum+=h*q;w+=q;
 }
 return w?(sum/w-126)*.02:.085;
}
function nearest(x,y){
 if(free(x,y))return [x,y];
 if(!surface||!Number.isFinite(x+y))return [12.8,-115.5];
 const i=Math.max(0,Math.min(W-1,Math.floor(x*S)+X)),j=Math.max(0,Math.min(H-1,Math.floor(y*S)+Y));
 let dist=Infinity,bx=12.8,by=-115.5;
 function tryPoint(a,b){
  if(!val(a,b))return;
  const xx=(a-X+.5)/S,yy=(b-Y+.5)/S,d=(xx-x)**2+(yy-y)**2;
  if(d<dist){bx=xx;by=yy;dist=d}
 }
 for(let d=0;d<Math.max(W,H);d++){
  for(let k=-d;k<=d;k++){
   tryPoint(i+k,j-d);tryPoint(i+k,j+d);
   if(Math.abs(k)<d){tryPoint(i-d,j+k);tryPoint(i+d,j+k)}
  }
  if(d*d>dist*S*S)break;
  if(dist<Infinity&&d>Math.min(W,H)/4)break;
 }
 return [bx,by];
}
function move(x,y,dx,dy){
 if(!free(x,y))return nearest(x,y);
 if(!Number.isFinite(dx+dy))return [x,y];
 // Displacements are consumed at fine steps so even a stalled frame cannot tunnel through a railing.
 const n=Math.ceil(Math.max(Math.abs(dx),Math.abs(dy))*S*2);
 if(!n||n>16384)return [x,y];
 dx/=n;dy/=n;
 for(let k=0;k<n;k++){
  const xx=x+dx,yy=y+dy, fx=free(xx,y),fy=free(x,yy);
  if(free(xx,yy)&&(fx||fy)){x=xx;y=yy;continue;}
  // Estimate a local contact normal by moments of the surrounding capsule cells,
  // then remove the velocity component entering the obstacle.
  const ix=Math.floor(xx*S)+X,iy=Math.floor(yy*S)+Y;
  let nx=0,ny=0;
  for(let b=-3;b<=3;b++)for(let a=-3;a<=3;a++){
   let weight=11-a*a-b*b;
   if(weight>0&&val(ix+a,iy+b)){nx+=a*weight;ny+=b*weight}
  }
  const norm=nx*nx+ny*ny, dot=nx*dx+ny*dy;
  if(norm>0&&dot<0){
   const sx=dx-nx*dot/norm,sy=dy-ny*dot/norm;
   const tx=x+sx,ty=y+sy;
   if(free(tx,ty)&&(free(tx,y)||free(x,ty))){x=tx;y=ty;continue;}
   const bias=.025/Math.sqrt(norm);
   if(free(tx+nx*bias,ty+ny*bias)){x=tx+nx*bias;y=ty+ny*bias;continue;}
  }
  if(fx&&(!fy||Math.abs(dx)>=Math.abs(dy)))x=xx;
  else if(fy)y=yy;
  else break;
 }
 return [x,y];
}
window.WalkNav={ready,floor,free,nearest,move};
})();
