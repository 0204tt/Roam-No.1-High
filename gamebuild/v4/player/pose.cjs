const fs=require('fs');process.chdir(__dirname);
global.window=global;global.THREE=eval(fs.readFileSync('../../../Walk/engine.js','utf8')+';THREE');
eval(fs.readFileSync('../../../Walk/student.js','utf8'));const a=makeStudent(),v=new THREE.Vector3;
console.log(a.root.children[0].geometry.index.count/3);
for(let phone of [false,true]){
 for(let i=0;i<140;i++)a.update(.016,0,0,false,phone);
 a.root.updateMatrixWorld(true);
 for(let o of a.root.children[0].skeleton.bones)console.log(o.name,o.getWorldPosition(v).toArray().map(x=>x.toFixed(3)).join(' '));
 let m=a.root.getObjectByName('腕1');console.log('palm',m.localToWorld(v.set(0,-.067,0)).toArray())
}
