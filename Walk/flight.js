// One C2 camera track for WebGL playback and the offline 60 Hz take.
// Uniform cubic B-spline. The three coincident knots at each end give
// zero velocity and acceleration at the hand-off to first-person walking.
window.entryFlight=(()=>{
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
 let aspect=0,points;
 function setup(wide){
   aspect=wide;
   const zoom=Math.max(1,.99/wide);
   const [x,y]=WalkNav.nearest(12.8,-115.5);
   // X east, Y north, eye altitude, pitch, yaw, vertical FOV and framing offset
   const start=[-28,-139,510*zoom,-60,-4.7,61,1];
   const stop=[x,y,WalkNav.floor(x,y)+1.65,1,6,68,0];
   points=[
      start,start,start,
      [-34,-205,370*zoom,-48,-4.4,61,.84],
      [-36,-251,241*zoom,-35,-3.2,61,.57],
      [-23,-244,151*Math.pow(zoom,.7),-28,-1.55,60,.26],
      [-8,-211,83*Math.sqrt(zoom),-23,-.4,60,.065],
      [-3,-181,43*Math.pow(zoom,.25),-19,0,60,0],
      [1.2,-155,20,-15,.45,60,0],
      [4.6,-136.5,9.28,-10.7,1.55,62,0],
      [8.88,-125,4.82,-5.9,3.92,65.2,0],
      [11.8,-118.48,2.53,-1.44,5.61,67.42,0],
      stop,stop,stop
   ];
 }
 function pose(camera,t,w=innerWidth,h=innerHeight){
   if(aspect!==w/h)setup(w/h);
   const n=points.length-3,at=clamp(t,0,1)*n,i=Math.min(n-1,Math.floor(at)),u=at-i;
   const a=(1-u)**3,b=4-6*u*u+3*u*u*u,c=1+3*u+3*u*u-3*u*u*u,d=u*u*u;
   const value=k=>(points[i][k]*a+points[i+1][k]*b+points[i+2][k]*c+points[i+3][k]*d)/6;
   const z=value(2),f=value(6),portrait=aspect<.88;
   camera.position.set(value(0),z,-value(1));
   camera.rotation.set(value(3)*Math.PI/180,value(4)*Math.PI/180,0,'YXZ');
   camera.near=clamp((z-5)*.085,.168,34);camera.far=2650;camera.fov=value(5);
   camera.setViewOffset(w,h,portrait?0:-Math.min(.145,(aspect-.85)*.24)*w*f,portrait?.363*h*f:0,w,h);
   camera.updateMatrixWorld();
 }
 return {pose,seconds:8.5};
})();
