const T=global.THREE=require('three'),fs=require('fs'),zlib=require('zlib');
global.window=global;
require('../../Walk/people.js');
require('../../Walk/campus.js');
let blob=zlib.gunzipSync(Buffer.from(SITE_PACK,'base64')),buf=blob.buffer;
let off=blob.byteOffset,i=0;
let sceneMeshes=[];
for(let [name,grp,count,size] of SITE_META){
  if(grp!=='60'){off+=16*count+4*size;continue;}
  let raw=new Int32Array(buf,off,count*3);off+=12*count;
  let points=new Float32Array(count*3);
  for(let k=0;k<3;k++){
    let q=0;for(let j=0;j<count;j++)points[3*j+k]=(q+=raw[k*count+j])*.00025;
  }
  off+=4*count+4*size;
  let g=new T.BufferGeometry();
  g.setAttribute('position',new T.BufferAttribute(points,3));
  g.computeBoundingSphere();g.computeBoundingBox();
  let ob=new T.Mesh(g);ob.name=name;ob.userData={grp,bounds:g.boundingBox};
  sceneMeshes.push(ob);
}
async function run(){
  let start=performance.now();
  const fn=peopleMotion(sceneMeshes), tasks=await fn.ready;
  console.log('Init',tasks,'groups/',sceneMeshes.length,'objects',performance.now()-start,'ms');
  let initial=sceneMeshes.map(o=>o.geometry.attributes.position.array.slice());
  fn(0); console.log('origin difference',Math.max(...sceneMeshes.map((o,i)=>o.geometry.attributes.position.array.reduce((s,x,k)=>Math.max(s,Math.abs(x-initial[i][k])),0))));
  for(let t of [0,1,5,12,16.45,25,33.5,45,85,139]) {
    fn(t);
    console.log('frame',t,...[0,1,6,19].map(i=>[sceneMeshes[i].name,...sceneMeshes[i].geometry.boundingSphere.center.toArray().map(q=>q.toFixed(2))]));
  }
  for(let where of [null,[2,0,-40],[120,0,-22],[-118,0,-233]]){
    let pos=where?new T.Vector3(...where):null;
    let samples=[];
    for(let i=0;i<500;i++){
      let t=i/60;
      for(let o of sceneMeshes)o.visible=!pos||o.geometry.boundingBox.distanceToPoint(pos)<160;
      let a=performance.now();fn(t);samples.push(performance.now()-a);
    }
    samples.sort((a,b)=>a-b);
    console.log(where,sceneMeshes.filter(o=>o.visible).length,samples[250].toFixed(3),samples[475].toFixed(3));
  }
}
run()
