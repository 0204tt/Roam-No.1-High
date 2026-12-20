global.innerHeight=720;global.window=global;window.THREE=require("three");
global.events={};window.addEventListener=(name,f)=>events[name]=f;
window.removeEventListener=name=>delete events[name];
const node={attachShadow:()=>node,remove(){},querySelector:()=>({...node}),classList:{add(){},toggle(){}},style:{}};
global.matchMedia=()=>({matches:false});
global.document={createElement:()=>node,body:{appendChild(){}}};
require("../../Walk/football.js");
const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(74,1.333,.17,850);
camera.position.set(3,1.5,-4);
const H=window.Kick;
for (let fps of [144,60,30,8]){
  let made=0;
  H.start(scene,camera,onEnd=>console.log('exit:',onEnd),()=>made++);
  let arr=[];
  for (let p of [.04,.4,.54,.55,.56,.57,.58,.63,.66,.7,.74,.75,.76,.77,.85,.98]){
    let m=made; let ok=H.shoot(p);
    for (let i=0;i<fps*4;i++)H.update(1/fps);
    arr.push(p+":"+(ok?(made>m?'make':'miss'):'NOT TAKEN'));
  }
  console.log(fps,arr.join(' '),H.stats);
  H.exit();if(scene.children.length!==0||Object.keys(events).length||camera.near!==.17||camera.position.x!==3)throw Error("state not restored");
}
H.start(scene,camera);events.keydown({code:'Space',preventDefault(){},stopImmediatePropagation(){}});
for(let i=0;i<46;i++)H.update(1/60);
events.keyup({code:'Space',preventDefault(){},stopImmediatePropagation(){}});
for(let i=0;i<180;i++)H.update(1/60);
console.log('space',H.stats);
H.exit();
