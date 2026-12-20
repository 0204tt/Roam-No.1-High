'use strict';
// Read-only validation against the distributable. P uses src/core.py's plan coordinates.
global.window=global;
require('../../Walk/nav.js');
require('../../Walk/route.js');
const nav=WalkNav, P=(u,v)=>[(u-700)/2.6,(1635-v)/2.6];
const spot=[12.8,-115.5],rad=-6*Math.PI/180;
let failed=0,notes=0;
const fmt=p=>p.map(x=>x.toFixed(3)).join(',');
function requireTest(ok,text){
    console.log(ok?'OK  ':'FAIL',text);if(!ok)failed++;
}
function walk(a,b){
    const dx=b[0]-a[0],dy=b[1]-a[1],steps=Math.ceil(Math.hypot(dx,dy)/.05);
    let p=a,z=nav.floor(...a),jump=0;
    for(let i=0;i<=steps;i++){
        const q=[a[0]+dx*i/steps,a[1]+dy*i/steps];
        if(!nav.free(...q))return {ok:false,at:q};
        if(i)p=nav.move(...p,dx/steps,dy/steps);
        if(Math.hypot(p[0]-q[0],p[1]-q[1])>1e-6)return {ok:false,at:q};
        const h=nav.floor(...p);
        jump=Math.max(jump,Math.abs(h-z));z=h;
    }
    return {ok:true,at:p,jump};
}
function through(name,a,b){
    const fwd=walk(a,b),rev=walk(b,a);
    const path=makeRoute(...a,...b);
    const ok=fwd.ok&&rev.ok&&path.length===2;
    requireTest(ok,name+' '+fmt(a)+' -> '+fmt(b)+'; '+(ok?'max step '+fwd.jump.toFixed(3):'at '+fmt(!fwd.ok?fwd.at:rev.at)+'; route '+path.length));
}
function coverage(name,lines){
    let total=0,holes=[];
    for(const seq of lines){
        for(let i=1;i<seq.length;i++){
            const [u,v]=seq[i-1],[x,y]=seq[i],n=Math.ceil(Math.hypot(x-u,y-v)/.13);
            for(let k=0;k<=n;k++){
                const p=P(u+(x-u)*k/n,v+(y-v)*k/n);total++;
                if(nav.free(...p))holes.push(p);
            }
        }
    }
    requireTest(!holes.length,name+': '+(total-holes.length)+'/'+total+' blocked'+(holes.length?' first leak at '+fmt(holes[0]):''));
}
function opening(name,u,v,vertical,reach=1.6){
    const a=P(u,v),b=a.slice(),axis=vertical?0:1;
    a[axis]-=reach;b[axis]+=reach;
    through(name,a,b);
}
function apron(name,u,v,vertical,reach){
    // A gap in a perimeter wall is not necessarily an exit through the landscaping.
    // Test the gap itself, then report how far the centreline extends beyond it.
    opening(name,u,v,vertical,reach);
    const p=P(u,v),axis=vertical?0:1;
    let extent=0;
    for(;extent<10;extent+=.0625){
        const q=p.slice();q[axis]+=extent;
        if(!nav.free(...q))break;
    }
    if(extent<5){notes++;console.log('NOTE',name,'landscaping limits the straight outward line after',extent.toFixed(2),'m');}
}
function edge(name,u,v,vertical,length){
    let open=0,total=0,run=0,maxRun=0;
    for(let t=0;t<length;t+=.26){
        const a=P(u+(vertical?0:t),v+(vertical?t:0)),b=a.slice(),axis=vertical?0:1;
        a[axis]-=.8;b[axis]+=.8;total++;
        if(walk(a,b).ok){open++;run++;maxRun=Math.max(maxRun,run)}else run=0;
    }
    requireTest(open/total>.75,name+': '+(100*open/total).toFixed(1)+'% of edge clear; longest continuous gap '+(maxRun*.1).toFixed(1)+' m');
}
nav.ready.then(()=>{
    through('South gate -6 deg, 27m',spot,[spot[0]+27*Math.sin(rad),spot[1]+27*Math.cos(rad)]);
    through('Deyuan W/E',[2,159.94],[20,159.94]);
    edge('Basketball W',139,1193,true,247);
    edge('Basketball S',139,1440,false,216);
    edge('Basketball N',139,1192,false,225);
    edge('Basketball SE / badminton',365,1336,true,72);
    coverage('Volleyball fences',[
      [[365,1194],[365,1250]],[[365,1258],[365,1326]],[[365,1191],[410,1191]],
      [[420,1191],[470,1191],[470,1257],[412,1257]],[[405,1257],[405,1332],[365,1332]],
      [[365,1257],[390,1257]],[[397,1257],[405,1257]]
    ]);
    opening('Volleyball W1',365,1254,true,10);
    opening('Volleyball W2',365,1329,true,10);
    apron('Volleyball N',415,1191,false,.9);
    opening('Volleyball interior',393.5,1257,false);
    opening('Volleyball SE',408.5,1257,false,10);
    for(const [u,v] of [[384.2,1226],[417.2,1226],[450.2,1226],[388.6,1298]])
        requireTest(!nav.free(...P(u,v)),'Volleyball net '+fmt(P(u,v)));
    coverage('Track parapets',[
      [[174,667],[174,650],[206,650]],[[220,650],[296,650]],[[334,650],[423,650]],
      [[435,650],[465,650],[465,766]],[[465,784],[465,916]],[[465,951],[465,1074]],
      [[465,1098],[465,1125],[456,1135],[325,1135]],[[290,1135],[164,1135],[164,1106]],[[164,684],[164,668]]
    ]);
    apron('Track NE',465,775,true,.55);
    for(const v of [933.5,1086])opening('Track east '+v,465,v,true,10);
    for(const u of [213,315,429]){
        // The northern boundary is underneath the existing concrete bleachers,
        // not a pedestrian gate. A walk should reach the stands, not pass through.
        const [x,y]=P(u,650);
        through('North bleacher frontage '+u,[x,370],[x,375.5]);
        requireTest(!nav.free(x,y),'Solid bleachers '+u);
    }
    opening('Track south',307.5,1135,false,10);
    through('100m sprint',[-190.71,342.420689],[-190.71,242.420689]);
    for(const p of [[-137.53846,83.33846],[-191,118],[-108.8,151],[-190.71,342.420689],[-147.5,243.115]]){
        const route=makeRoute(...spot,...p);
        const ok=route.length>1&&route.slice(1).every((q,i)=>walk(route[i],q).ok);
        requireTest(ok,'access from gate to '+fmt(p)+' via '+(route.length-1)+' legs');
    }
    console.log('Failed checks:',failed,'limited aprons:',notes);if(failed)process.exitCode=1;
});
