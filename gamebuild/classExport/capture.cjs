const fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright-core');
process.chdir(__dirname);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
 try{
  const p=await b.newPage(); p.on('pageerror',e=>console.log(e.message));
  for(let f of ['engine','maps','album','peers','desks','rooms'])await p.addScriptTag({path:path.resolve('../../Walk',f+'.js')});
  await p.evaluate(async()=>{
   const room=makeInterior('class','西教学楼');
   await new Promise(resolve=>setTimeout(resolve,580));
   const items=[],texs=[],geos=[],binary=[];
   function raw(array){
     let src=new Uint8Array(array.buffer,array.byteOffset,array.byteLength);
     let s='';
     for(let k=0;k<src.length;k+=8192)s+=String.fromCharCode(...src.subarray(k,k+8192));
     return btoa(s);
   }
   const scene=room.scene;
   scene.updateMatrixWorld(true);
   scene.traverseVisible(o=>{
     if(!o.isMesh)return;
     const g=o.geometry,mat=o.material;
     if(!geos.includes(g))geos.push(g);
     if(mat.map&&!texs.includes(mat.map))texs.push(mat.map);
     let a=new THREE.Matrix4(),m=[];
     for(let i=0;i<(o.isInstancedMesh?o.count:1);i++){
       if(o.isInstancedMesh)o.getMatrixAt(i,a);else a.identity();
       a.premultiply(o.matrixWorld);m.push(a.toArray());
     }
     items.push({name:o.name,geo:geos.indexOf(g),kind:g.type,m,mat:mat.type,col:mat.color.toArray(),hex:mat.color.getHexString(),tex:texs.indexOf(mat.map), transparent:mat.transparent,opacity:mat.opacity, dyn:!!mat.vertexColors});
   });
   const textures=texs.map(t=>{
      let cv=t.image;if(!cv.toDataURL){
        let c=document.createElement('canvas');c.width=cv.width;c.height=cv.height;c.getContext('2d').drawImage(cv,0,0);cv=c;
      }
      let url=cv.toDataURL('image/png').split(',')[1];
      return {w:cv.width,h:cv.height,repeat:t.repeat.toArray(),id:binary.push(url)-1}
   });
   const geometry=geos.map(g=>{
     let get=(att,int=false)=>att?binary.push(raw(int?Uint32Array.from(att.array):Float32Array.from(att.array)))-1:null;
     return {pos:get(g.attributes.position),tri:get(g.index,true),rgb:get(g.attributes.color),uv:get(g.attributes.uv),motion:get(g.attributes.motion),type:g.type}
   });
   window.data={items,textures,geometry,binary};
  });
  const model=await p.evaluate(()=>{let {items,textures,geometry,binary}=data;return {items,textures,geometry,n:binary.length}});
  fs.writeFileSync('model.json',JSON.stringify(model));
  const png=new Set(model.textures.map(t=>t.id));
  for(let i=0;i<model.n;i++){
    let b64=await p.evaluate(i=>data.binary[i],i);fs.writeFileSync('a'+i+(png.has(i)?'.png':'.bin'),Buffer.from(b64,'base64'));
  }
  console.log(model.items.length,model.geometry.length,model.textures.length);
  model.textures.forEach((tx,i)=>console.log(i,tx.w,tx.h,tx.repeat,model.items.filter(o=>o.tex===i).map(o=>[o.kind,o.name,o.m.length,o.m[0].slice(12,15)])));
 }finally{await b.close()}
})()
