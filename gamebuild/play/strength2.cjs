const fs=require('fs'),vm=require('vm');
const src=fs.readFileSync(__dirname+'/../../Walk/play.js','utf8');
const test=fs.readFileSync(__dirname+'/test.cjs','utf8').split("require(\"../../Walk/play.js\")")[0];
eval(test);
const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(74,1.333,.17,850);
for(let c of [6,10,20,30,40,50,60,70,80,90,100]){
  vm.runInThisContext(src.replace('*4.4;', '*(delta<0?5.85/(1+4*delta*delta):6+'+c+'*delta*delta*5);'));
  const H=window.Hoops;let made=0;
  H.start(scene,camera,()=>{},()=>made++);
  let s='';let misses=[];
  for(let i=40;i<=100;i++){
    const m=made;
    H.shoot(i/100);
    for (let j=0;j<40;j++)H.update(.1);
    s+=made>m?(i>=57&&i<=75?'#':'+'):'-';
    if(m===made&&i>=57&&i<=75)misses.push(i);
  }
  console.log(c,s,'miss',misses);H.exit();
}
