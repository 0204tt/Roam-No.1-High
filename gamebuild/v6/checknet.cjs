/* Offline QA: actual 12.5cm nav, route preview and WalkNav.move steering. */
const fs=require('fs');global.window=global;process.chdir(__dirname);
for(const n of ['nav','route'])eval(fs.readFileSync('../../Walk/'+n+'.js','utf8'));
(async()=>{
 const nav=WalkNav;await nav.ready;
 const badN=[-106.73,138],badS=[-123.15,100],east=[-93,125.76923],west=[-132,97.30769],
       court=[-150.96,178.077],volley=[-108.8,151],gate=[12.8,-115.5],track=[-150.96,204],
       north=[-109.61,177.80];
 function walk(a,b){return nav.move(...a,b[0]-a[0],b[1]-a[1])}
 function check(name,a,b){
  const path=makeRoute(...a,...b);let walked=a,total=0,err=0;
  if(!path.length)throw new Error('unreachable: '+name+' '+JSON.stringify([a,b]));
  for(const goal of path.slice(1)){
   total+=Math.hypot(goal[0]-walked[0],goal[1]-walked[1]);walked=walk(walked,goal);
   err=Math.max(err,Math.hypot(goal[0]-walked[0],goal[1]-walked[1]));
  }
  console.log(name,total.toFixed(1)+' m, walk deviation',err.toFixed(3), total<96?JSON.stringify(path.map(q=>q.map(s=>+s.toFixed(2)))):'');
  if(err>.1)process.exitCode=1;
 }
 function direct(name,a,b){
  const p=walk(a,b),err=Math.hypot(b[0]-p[0],b[1]-p[1]);
  console.log(name,'straight',err<.02?'clear':'BLOCKED at '+JSON.stringify(p.map(q=>+q.toFixed(2))));
  if(err>.02)process.exitCode=1;
 }
 direct('Badminton east gate',east,[-106,east[1]]);
 direct('Badminton upper west gate',[-132,113.846],[-120,113.846]);
 direct('Badminton lower west gate',west,[-124,97.30769]);
 direct('Basketball northern edge',court,[-150.96,158]);
 check('East gate to upper court south',east,[-106,125.76923]);
 check('East gate to upper court north',east,badN);
 check('Upper to lower court',badN,badS);
 check('West gate to lower court',west,badS);
 check('North walk to upper court',court,badN);
 check('Map to upper court',gate,badN);
 check('Map to lower court',gate,badS);
 check('Basketball to volleyball',court,volley);
 check('North gate to volleyball',north,volley);
 check('Volleyball to upper court',volley,badN);
 check('Athletics to basketball',track,[-150.96,158]);
})();
