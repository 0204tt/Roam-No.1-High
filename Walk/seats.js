/* Actual bleacher rows from src/sports.py::_grandstands.
 * World metres (east, north, up), seated eye height included; angles in radians.
 * 0 = centre, 1 = left, 2 = right, 3 = front row. Indices wrap for repeated visits.
 */
(function(){
 const centreX=-147.5, centreY=740/2.6;
 const west=[[13,3.45,centreX,centreY],[9,39.4,-151,centreY+10],[8,-34.5,-153,centreY-12],[2,10.5,-178,centreY+1]];
 const back=[[7,0,-147.5,centreY],[6,33.33,-146,centreY+12],[5,-33.33,-159,centreY+18],[1,5.8,-149,centreY+34]];
 function stands(north,index=0){
  const rows=north?back:west;
  const [j,d,tx,ty]=rows[((Math.trunc(index)||0)%rows.length+rows.length)%rows.length];
  const x=north?(314-700)/2.6+d:(181-700)/2.6-2.54-(j+.5)*.88;
  const y=north?(1635-656)/2.6+j*.899:centreY+d;
  const z=.93+(north?.83+j*.35+.054:3.47+(j+1)*.36+.051);
  const yaw=Math.atan2(tx-x,ty-y),pitch=-Math.atan2(z-.3,Math.hypot(tx-x,ty-y))-(north?.135:.094);
  return {x,y,z,yaw,pitch};
 }
 stands.count=4;
 window.stands=stands;
})();
