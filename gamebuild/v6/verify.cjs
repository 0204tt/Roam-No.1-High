// V6: exercise the packaged game data, not an approximation to the road layout.
const fs=require('fs'),assert=require('assert/strict');global.window=global;process.chdir(__dirname);
const html=fs.readFileSync('../../漫游一中.html','utf8'),scripts=[...html.matchAll(/<script>\s*([\s\S]*?)<\/script>/ig)].map(m=>m[1]);
for(const k of ['window.WalkNav={','window.makeRoute=','window.otherStops='])eval(scripts.find(s=>s.includes(k)));
(async()=>{
 const n=WalkNav;await n.ready;
 function pass(label,a,b){
  const [x,y]=n.move(...a,b[0]-a[0],b[1]-a[1]),err=Math.hypot(x-b[0],y-b[1]);
  assert(err<.06,label+' drift '+err);
  console.log('PASS',label,Math.hypot(a[0]-b[0],a[1]-b[1]).toFixed(2)+'m');
 }
 pass('South gate right lane',[12.8,-115.5],[10,-90]);
 pass('Deyuan both doors',[32.9,159.75],[4.8,159.75]);pass('Deyuan reverse',[4.8,159.75],[32.9,159.75]);
 pass('West 101',[ -50.77,64.23 ],[-57.1,64.5]);pass('Middle 101',[3.654,76.538],[-2.1,76.8]);pass('East 101',[3.654,76.538],[7,76.8]);
 pass('West entrance',[-50.77,60],[-50.77,68]);pass('East entrance',[3.654,72],[3.654,81]);
 pass('Bookstore',[-32.485,207.16],[-32.485,201.94]);
 for(let x=-14.925;x<=-5.43;x+=.075){assert(!n.free(x,144.5),'opening at '+x)}
 console.log('PASS ground floor solid along former opening');
 assert(!roomType.eastwing);pass('Dormitory access',[34,241.92],[92,241.92]);pass('Dormitory second crossing',[34,279.61],[91,279.61]);
 const path=makeRoute(-13,133,20.31,159.91);assert(path.some(([x])=>x>23));console.log('PASS goes around south wing to east door');
 assert.equal(Object.keys(roomType).length,10);assert.equal(new Set(Object.values(roomType)).size,7)
})()
