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
const k=Kick;
k.start(scene,camera);
for(let x of [0,2.72,-2.55,1.67,-1.35,2.82,-2.85,3.56,-3.56,4.1,-4.1]){
 k.aim(x); k.shoot(.66); for(let i=0;i<150;i++) k.update(.025);
 console.log(x,k.stats);
}
k.exit()
