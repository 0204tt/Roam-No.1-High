global.window=global;require('../../Walk/nav.js');const nav=WalkNav;
nav.ready.then(()=>{
 for(let p of [[12.8,-90.8],[-8,166],[45,205],[136,177],[128,147],[-10,265],[-137.53846,83.33846],[169.22,87.08],[-147.69,-17.31],[165.46,0]])if(!nav.free(...p))throw Error("Expected accessible: "+p);
 for(let p of [[0,0],[0,-95.95],[0,-62.6],[-30,62],[-37,169],[-21,151],[179,-21],[230,320],[35,410]])if(nav.free(...p))throw Error('Expected blocked: '+p);
 function walk(start,dx,dy,n){
   let [x,y]=start;
   let minz=10,maxz=-10,maxJump=0,z=nav.floor(x,y),maxVelocity=0;
   for(let k=0;k<n;k++){
     let [a,b]=nav.move(x,y,dx,dy);
     if(!nav.free(a,b))throw Error("Invalid state");
     maxVelocity=Math.max(maxVelocity,Math.hypot(a-x,b-y));
     x=a;y=b;let h=nav.floor(x,y);minz=Math.min(minz,h);maxz=Math.max(maxz,h);maxJump=Math.max(maxJump,Math.abs(z-h));z=h;
   }
   console.log('From',start, 'delta',dx,dy,'=>', [x,y], [minz,maxz,maxJump,maxVelocity].map(z=>z.toFixed(3)));
 }
 walk([12.8,-90.8],0,.07,1000);walk([0,-90],0,.07,500);
 walk([162.5,87.1],.07,0,450);
 walk([166.05,69],0,-.07,320); walk([165.9,68.5],0,-.07,320);
 walk([165.5,55],0,-.07,1900);
 walk([165.5,55],0,.07,320);
 walk([-10,270],0,.07,230);
 walk([-8,166],0,-.07,500);
 walk([-13,130],0,.07,650);
 walk([-37,177],.07,0,410);
 walk([-147.69,-22],0,.07,150);
 walk([-137.53846,83.33846],.07,0,500);
 const ti=performance.now();
 for(let i=0;i<10000;i++){const p=nav.nearest(Math.random()*100-50,Math.random()*220);if(!nav.free(...p))throw Error("nearest");}
 console.log('Nearest search 10k',Math.round(performance.now()-ti),'ms');
})
