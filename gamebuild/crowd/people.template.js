/* Shape key animation from Pingdu_Walk.blend. Millimetre deltas; the rest mesh remains in campus.js. */
(function(){
'use strict';
const META=@meta@, DATA='@data@';
const PI=Math.PI, CX=(316.5-700)/2.6,CZ=(895-1635)/2.6, HALF=(400-2*PI*36.8)*.25;
function smooth(v){v=Math.min(1,Math.max(0,v));return v*v*(3-2*v);}
function path(p,t,vx,vz,len){
  let [end,x,z,floor,mode]=p;
  if(mode==='run'){
    // The original track action runs on the straights; continue each runner in their actual lane.
    const e=x>CX?1:-1,r=Math.abs(x-CX),curve=PI*r,L=2*HALF;
    let d=(HALF-e*(z-CZ)+Math.abs(vz)*t)%(2*(L+curve));
    if(d<L)return [x,CZ+e*(HALF-d),0];
    d-=L;
    if(d<curve){let a=d/r;return [CX+e*r*Math.cos(a),CZ-e*(HALF+r*Math.sin(a)),-a];}
    d-=curve;
    if(d<L)return [CX-e*r,CZ+e*(d-HALF),-PI];
    let a=(d-L)/r;
    return [CX-e*r*Math.cos(a),CZ+e*(HALF+r*Math.sin(a)),-PI-a];
  }
  if(vx||vz){
    const turn=mode==='ride'?1.72:.78,cycle=len+turn,u=t%(2*cycle);
    const f=u<cycle?u:u-cycle,back=u>=cycle;
    const travel=Math.min(len,f),k=back?len-travel:travel;
    const theta=PI*(smooth((f-len)/turn)+(back?1:0));
    return [x+k*vx,z+k*vz,theta];
  }
  return [x,z,0];
}
async function inflate(){
  let src=atob(DATA),bytes=new Uint8Array(src.length);
  for(let i=0;i<src.length;i++)bytes[i]=src.charCodeAt(i);
  let stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Int16Array(await new Response(stream).arrayBuffer());
}
window.peopleMotion=function(sceneMeshes){
  let jobs=[],ready=false,start;
  const T=window.THREE,world=sceneMeshes.find(o=>o.parent&&o.userData.grp==='60')?.parent;
  // The campus uses cached sun shadows. A moving foot should not leave its silhouette behind.
  const k=48,texels=new Uint8Array(k*k*4);
  for(let j=0;j<k*k;j++){
    const x=(j%k+.5)*2/k-1,y=((j/k|0)+.5)*2/k-1;
    texels[j*4]=texels[j*4+1]=texels[j*4+2]=255;
    texels[j*4+3]=Math.round(255*Math.max(0,1-x*x-y*y)**2.3);
  }
  const tex=new T.DataTexture(texels,k,k);
  tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearFilter;tex.needsUpdate=true;
  const ao=new T.InstancedMesh(new T.PlaneGeometry(1.34,.947).rotateX(-PI/2),
    new T.MeshBasicMaterial({color:0x221911,map:tex,transparent:true,opacity:.47,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-3}),100);
  ao.name='脚步 · 随行软影';ao.frustumCulled=false;ao.count=0;
  ao.instanceMatrix.setUsage(T.DynamicDrawUsage);world?.add(ao);
  const foot=new T.Matrix4();let shadowCount=0;
  const dynamicNames=new Set(META.filter(m=>m[2]||m[3]).map(m=>m[0]));
  for(let ob of sceneMeshes)if(dynamicNames.has(ob.name))ob.castShadow=false;
  const init=inflate().then(all=>{
    let off=0;
    for(let [name,count,vx,vz,period,parts] of META){
      const ob=sceneMeshes.find(m=>m.name===name),moving=!!(vx||vz);
      let stride=count*3;
      let pose=moving?all.subarray(off,off+7*stride):null;
      if(moving)off+=stride*7;
      if(!ob||ob.geometry.attributes.position.count!==count)continue;
      const g=ob.geometry,att=g.attributes.position,base=att.array.slice(),dst=att.array;
      att.setUsage(THREE.DynamicDrawUsage);
      // Each student's own centre is used to rotate at the end of a route.
      const len=15.958;
      const clips=[new Int16Array(stride)];
      if(moving)for(let k=0;k<7;k++)clips.push(pose.subarray(k*stride,(k+1)*stride));
      jobs.push(function(t){
        const ft=moving?(t*24*8/period)%8:0, u=Math.floor(ft),f=ft-u;
        const A=clips[u],B=clips[(u+1)%clips.length],wa=.001*(1-f),wb=.001*f;
        let ox=1e6,oz=1e6,mx=-1e6,mz=-1e6,i=0;
        for(let p of parts){
          const [end,x,z,y,mode]=p,[a,b,theta]=path(p,t,vx,vz,len);
          ox=Math.min(ox,a);oz=Math.min(oz,b);mx=Math.max(mx,a);mz=Math.max(mz,b);
          if(!ob.visible)continue;
          if(moving){
            foot.makeTranslation(a,y+.017,b);
            if(mode==='ride'){foot.elements[0]=1.67;foot.elements[10]=.94;}
            ao.setMatrixAt(shadowCount++,foot);
          }
          const C=Math.cos(theta),S=Math.sin(theta);
          if(moving){
            for(;i<3*end;i+=3){
              const dx=base[i]-x+A[i]*wa+B[i]*wb,dz=base[i+2]-z+A[i+2]*wa+B[i+2]*wb;
              dst[i]=a+C*dx-S*dz;dst[i+1]=base[i+1]+A[i+1]*wa+B[i+1]*wb;dst[i+2]=b+S*dx+C*dz;
            }
          } else {
            const chat=mode==='talk'||mode==='listen';
            const phase=t*(chat?2.94:4.52)+x*2.3+z*.79;
            const lean=Math.sin(.57*phase)*(chat?.023:.038),bend=Math.sin(phase)*(chat?.008:.018), sway=Math.cos(phase*.83)*.022;
            for(;i<3*end;i+=3){
              const h=Math.min(1,Math.max(0,base[i+1]-y-.12));
              dst[i]=base[i]+lean*h;dst[i+1]=base[i+1]+bend*h;dst[i+2]=base[i+2]+sway*h;
            }
          }
        }
        const box=g.boundingBox;
        box.min.x=ox-1.1;box.min.z=oz-1.1;box.max.x=mx+1.1;box.max.z=mz+1.1;
        box.getBoundingSphere(g.boundingSphere);
        if(ob.visible)att.needsUpdate=true;
      });
    }
    ready=true;
    return jobs.length;
  });
  const tick=t=>{
    if(!ready||!Number.isFinite(t))return;
    if(start===undefined||start>t)start=t;
    shadowCount=0;
    for(let fn of jobs)fn(t-start);
    ao.count=shadowCount;ao.instanceMatrix.needsUpdate=true;
  };
  tick.ready=init;
  return tick;
};
})();
