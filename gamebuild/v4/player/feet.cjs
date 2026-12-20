const fs=require('fs');process.chdir(__dirname);
global.window=global;global.THREE=eval(fs.readFileSync('../../../Walk/engine.js','utf8')+';THREE');
eval(fs.readFileSync('../../../Walk/student.js','utf8'));const a=makeStudent(),v=new THREE.Vector3;
for(let speed of [0,1.8,3.55,8.15]){
 let floors=[];
 for(let i=0;i<180;i++){
 a.update(.015,speed,0,false,false);
 a.root.updateMatrixWorld(true);
 const feet=a.root.children[0].skeleton.bones.filter(o=>o.name[0]==='踝');
 const h=feet.map(o=>Math.min(...[.070,-.17].map(z=>o.localToWorld(v.set(0,-.094,z)).y))).map(f=>Math.round(f*100));
 if(i>=95)floors.push(Math.min(...h));
 }
 console.log(speed,floors.slice(0,46).join(','));
}
