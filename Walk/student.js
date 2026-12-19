// One continuous, colour-batched, skinned avatar. Bind space: metres, Y up, facing -Z.
window.makeStudent=function(){
 'use strict';
 const T=THREE,V=T.Vector3,pi=Math.PI,{sin,cos,min,max,abs}=Math,clamp=n=>max(0,min(1,n)),mix=(a,b,t)=>a+(b-a)*t;
 const root=new T.Group(),bones=[],xyz=[],rgb=[],id=[],weights=[],ix=[],palette=new Map();
 const cloth=0x22312f,seam=0x172323,rib=0x192629,pant=0x20292a,paper=0xe8e8e7,gold=0xedc32d,skin=0xc78e6f,warm=0xb4755a,hair=0x211d20;
 function bone(name,x,y,z,parent){
   let b=new T.Bone();b.name=name;b.at=new V(x,y,z);b.i=bones.length;bones.push(b);b.position.copy(b.at);
   if(parent){b.position.sub(parent.at);parent.add(b)}
   return b
 }
 const hips=bone('重心',0,.894,0),trunk=bone('腰',0,1.015,0,hips),spine=bone('肩',0,1.219,0,trunk),neck=bone('头',0,1.494,-.015,spine);
 const link=(a,b,t)=>[a,b,clamp(t)];
 let current=hips;
 function vertex(x,y,z,c,fac=1){
    const a=xyz.length/3;xyz.push(x,y,z);
    if(!palette.has(c))palette.set(c,new T.Color(c));
    const C=palette.get(c);rgb.push(C.r*fac,C.g*fac,C.b*fac);
    const o=typeof current==='function'?current(y):current;
    if(Array.isArray(o)){id.push(o[0].i,o[1].i,0,0);weights.push(1-o[2],o[2],0,0)}
    else{id.push(o.i,0,0,0);weights.push(1,0,0,0)}
    return a
 }
 function sew(i,n){
   for(let j=0;j<n;j++){let a=i+j,b=i+(j+1)%n;ix.push(a,a+n,b,b,a+n,b+n)}
 }
 // Garment section: height, width and depth radii, centre x/z, amount of creasing, ambient occlusion.
 function rings(rows,c,n=24,stripes=null){
   function point(row,t,i,pad=0){
     let [y,w,d,x=0,z=0,f=0,v=1]=row;
     let fold=f*(.6*cos(7*t+.58*i+.8*x)+.4*cos(4*t-1.2*i+8*x)+.3*cos(12*t-.2*i));
     return [x+cos(t)*(w+fold+pad),y+f*.83*sin(2*t+1.92*i),z+sin(t)*(d+fold+pad),v*(1+fold*8)]
   }
   rows.forEach((row,i)=>{
     const start=xyz.length/3;
     for(let j=0;j<n;j++){let [x,y,z,k]=point(row,j*2*pi/n,i);vertex(x,y,z,c,k)}
     if(i)sew(start-n,n);
   });
   if(stripes)stripes.forEach(([angle,w,ink,pad=.0017])=>{
      const start=xyz.length/3;
      rows.forEach((r,k)=>{
        const h=min(.47,w/(2*r[2]));
        for(let j=-1;j<=1;j++){
          let [x,y,z,v]=point(r,angle+j*h,k,pad);
          vertex(x,y,z,ink,v)
        }
        if(k>0){for(let j=0;j<2;j++){let a=start+3*(k-1)+j;ix.push(a,a+3,a+1,a+1,a+3,a+4)}}
      })
   })
 }
 function oval(x,y,z,w,h,d,col,n=12,m=7){
   let rows=[];for(let j=0;j<=m;j++){let a=pi*(j/m-.5);rows.push([y+h*sin(a),max(.00001,w*cos(a)),max(.00001,d*cos(a)),x,z,0,.94+.1*j/m])}
   rings(rows,col,n)
 }
 function tube(points,r,c,n=6){
    const arr=points.map(p=>new V(...p)),u=new V(),v=new V(),a=new V();
    arr.forEach((p,i)=>{
      const e=a.subVectors(arr[min(i+1,arr.length-1)],arr[max(i-1,0)]).normalize();
      if(!i)u.set(0,abs(e.y)<.92?1:0,abs(e.y)<.92?0:1);
      u.addScaledVector(e,-e.dot(u)).normalize();v.crossVectors(u,e);
      let base=xyz.length/3,f=Array.isArray(r)?r[i]:r;
      for(let j=0;j<n;j++){
        const t=2*pi*j/n,x=cos(t)*f,z=sin(t)*f;
        vertex(p.x+x*u.x+z*v.x,p.y+x*u.y+z*v.y,p.z+x*u.z+z*v.z,c)
      }
      if(i)sew(base-n,n)
    })
 }
 // Overlapping jacket, knitted waistband, shoulder seam and covered zip.
 oval(0,.884,.009,.175,.111,.129,pant,24);
 current=y=>y<1.07?link(hips,trunk,(y-.89)/.16):link(trunk,spine,(y-1.07)/.22);
 rings([[.836,.159,.121,0,.007],[.847,.18,.138,0,.006],[.882,.183,.14,0,.006,.002],[.89,.178,.134]],rib,36);
 const top=[[.879,.179,.137,0,.006,.003,.76],[.89,.192,.147,0,.005,.005],[.921,.2,.146,0,.004,.007],[.953,.193,.137,0,0,.006],[.974,.194,.14,0,0,.005],[1.031,.18,.126,0,0,.003],[1.104,.178,.123,0,0,.004],[1.175,.185,.127,0,-.003,.003],[1.241,.192,.131,0,-.004,.003],[1.295,.202,.132,0,-.005,.002],[1.333,.211,.119,0,-.004,.002],[1.378,.211,.105,0,-.003],[1.403,.178,.091,0,-.004],[1.43,.094,.081,0,-.007],[1.443,.07,.068,0,-.012]];
 rings(top,cloth,40);
 tube(top.map(([y,w,d,x,z])=>[0,y,z-d-.0048]),.004,seam);
 tube(top.slice(2).map(([y,w,d,x,z])=>[.004,y,z-d-.005]),.0012,0x5c655f);
 for(let s of [-1,1]){
    let a=[[s*.158,.943,-.09],[s*.154,.995,-.087],[s*.136,1.073,-.084]];
    tube(a,.012,seam);tube(a.map(([x,y,z])=>[x,y,z-.008]),.0067,gold)
 }
 current=spine;
 for(let i=-1.5;i<=1.5;i++)tube([[.017*i-.01,1.322,.125],[.017*i+.009,1.348,.116]],.0041,0xbcc5c4);
 oval(-.096,1.311,-.116,.026,.026,.004,0xe5dbc7,20);
 oval(-.096,1.311,-.12,.022,.022,.003,0x913734,18);
 oval(-.096,1.311,-.123,.017,.017,.002,0x2b7794,16);
 tube([[-.105,1.298,-.126],[-.094,1.319,-.126],[-.085,1.322,-.126]],.0024,gold);
 rings([[1.423,.06,.065,0,-.011],[1.482,.056,.061,0,-.017],[1.569,.064,.068,0,-.025]],skin,20);
 rings([[1.406,.092,.087,0,-.01],[1.417,.104,.096,0,-.008],[1.452,.091,.09,0,-.012],[1.47,.087,.086,0,-.012],[1.475,.065,.068,0,-.012]],rib,30);
 rings([[1.462,.089,.09,0,-.012],[1.465,.089,.09,0,-.012]],0xc2ae5c,30);
 const limbs=[];
 for(const s of [-1,1]){
    const hip=bone('大腿'+s,s*.1,.893,0,hips),knee=bone('膝'+s,s*.103,.489,-.015,hip),foot=bone('踝'+s,s*.102,.096,.013,knee);
    const arm=bone('上臂'+s,s*.208,1.359,-.003,spine),elbow=bone('肘'+s,s*.253,1.087,0,arm),hand=bone('腕'+s,s*.254,.836,-.008,elbow);
    const grip=bone('指节'+s,s*.251,.766,-.008,hand);
    limbs.push({s,hip,knee,foot,arm,elbow,hand,grip});
    const x=s*.103,t=s===1?0:pi;
    current=y=>link(knee,hip,(y-.426)/.131);
    rings([[.064,.068,.075,x,.018,.002,.74],[.09,.074,.078,x,.02,.006],[.117,.068,.073,x,.019,.006],[.146,.075,.077,x,.016,.007],[.191,.065,.068,x,.014,.003],[.282,.073,.079,x,.009,.003],[.374,.08,.084,x,.006,.003],[.433,.081,.083,x,-.008,.007],[.457,.082,.088,x,-.009,.005],[.478,.08,.081,x,-.012,.004],[.511,.082,.084,x,-.016,.004],[.532,.079,.086,x,-.013,.006],[.561,.08,.093,x,-.012,.004],[.637,.09,.093,x,-.008,.004],[.726,.096,.099,x,-.004,.005],[.801,.097,.12,s*.09,.003,.006],[.875,.095,.115,s*.085,.005],[.91,.089,.108,s*.084]],pant,28,[[t,.048,paper,.002],[t,.024,gold,.0034],[t,.0037,0x947223,.0043]]);
    current=foot;
    rings([[.002,.045,.129,x,-.055],[.01,.051,.142,x,-.058],[.031,.054,.144,x,-.058],[.035,.053,.144,x,-.058]],0x292928,24);
    rings([[.031,.052,.144,x,-.058],[.048,.054,.143,x,-.058],[.062,.052,.134,x,-.052],[.07,.048,.124,x,-.045],[.076,.046,.105,x,-.033],[.092,.046,.081,x,-.012],[.112,.041,.064,x,.01],[.12,.03,.045,x,.01]],0x191b1c,24);
    for(let j=0;j<5;j++)tube([[x-.019,.076+j*.005,-.118+.013*j],[x,.083+j*.006,-.118+.013*j],[x+.019,.076+j*.005,-.118+.013*j]],.002,0x36393b);
    current=y=>link(elbow,arm,(y-1.016)/.14);
    const sleeve=[[.836,.046,.045,s*.254,-.008,.001,.74],[.849,.054,.057,s*.254,-.007,.003],[.872,.069,.068,s*.255,-.006,.004],[.89,.064,.066,s*.255,-.005,.005],[.916,.068,.067,s*.254,-.006,.004],[.967,.069,.072,s*.253,-.006,.002],[1.039,.075,.074,s*.252,-.004,.003],[1.061,.072,.073,s*.253,-.004,.004],[1.093,.077,.079,s*.253,0,.004],[1.123,.075,.078,s*.249,.001,.007],[1.153,.077,.081,s*.242,.002,.004],[1.234,.076,.084,s*.23,.001,.002],[1.309,.077,.086,s*.216,-.003,.002],[1.359,.076,.083,s*.202,-.003],[1.392,.063,.063,s*.192,-.004],[1.408,.037,.042,s*.184,-.006],[1.417,.017,.022,s*.163,-.007]];
    rings(sleeve,paper,28,[[t,.039,0xd0cdba,.0017],[t,.031,gold,.0029],[t,.0035,0xcf9920,.0038]]);
    current=elbow;
    rings([[.815,.043,.041,s*.254,-.008],[.84,.047,.046,s*.254,-.008],[.854,.05,.048,s*.254,-.008]],rib,24);
    current=hand;
    const hx=s*.251;
    oval(hx,.786,-.008,.028,.058,.043,skin,14);
    current=grip;
    for(let j=0;j<4;j++){
       const z=.019-j*.018,off=.006*abs(j-2);
       tube([[hx,.766,z],[hx+s*.003,.741,z-.001],[hx-s*.003,.713+off,z-.002],[hx-s*.015,.693+off,z-.006],[hx-s*.019,.695+off,z-.006]],[.011,.01,.009,.008,.001],skin,8)
    }
    current=hand;
    tube([[hx-s*.009,.802,-.027],[hx-s*.013,.778,-.046],[hx-s*.023,.76,-.053],[hx-s*.031,.752,-.049]],[.016,.015,.013,.004],skin,9);
 }

 current=neck;
 rings([[1.496,.019,.028,0,-.068],[1.504,.041,.046,0,-.059],[1.523,.065,.071,0,-.04],[1.552,.078,.087,0,-.026],[1.584,.086,.097,0,-.022],[1.607,.084,.096,0,-.02],[1.633,.087,.097,0,-.018],[1.676,.079,.084,0,-.013],[1.702,.061,.069,0,-.016],[1.714,.003,.003,0,-.015]],skin,36);
 rings([[1.548,.007,.006,0,-.112],[1.556,.013,.014,0,-.118],[1.564,.012,.012,0,-.118],[1.59,.008,.007,0,-.115],[1.602,.006,.004,0,-.113]],skin,12);
 tube([[-.019,1.537,-.112],[0,1.536,-.116],[.019,1.537,-.112]],.0019,0x935950);
 for(const s of [-1,1]){
    oval(.084*s,1.568,-.008,.014,.029,.017,skin,12);
    oval(.094*s,1.568,-.012,.006,.016,.009,warm,10);
    tube([[.017*s,1.587,-.118],[.032*s,1.589,-.113],[.048*s,1.59,-.103]],.002,0x412f26);
    oval(.031*s,1.585,-.113,.005,.004,.002,0x281f1f);
    tube([[.014*s,1.601,-.117],[.036*s,1.607,-.11],[.056*s,1.603,-.096]],[.002,.004,.001],0x392a25)
 }
 // Layered cut with short tapered locks along forehead, nape and crown.
 rings([[1.515,.055,.037,0,.022],[1.556,.081,.067,0,.016],[1.603,.094,.096,0,-.006],[1.625,.106,.121,0,-.016,.003],[1.667,.108,.123,0,-.019,.004],[1.701,.09,.094,0,-.017,.003],[1.729,.049,.055,0,-.015,.004],[1.736,.002,.001,0,-.02]],hair,40);
 for(let j=0;j<56;j++){
    let a=j*pi/28,k=sin(a),h=1.568-.049*k-.014*sin(5.1*j);
    let pts=[[.027*cos(a-.44),1.72,-.015+.033*sin(a-.44)],[.089*cos(a-.22),1.687,-.019+.102*sin(a-.22)],[.102*cos(a-.09),1.646,-.021+.12*sin(a-.09)],[.096*cos(a),h*.56+1.628*.44,-.019+.112*k],[.083*cos(a+.04),h,-.018+.109*k]];
    tube(pts,[.011,.019,.016,.011,.0003],[0x211e1e,0x252123,0x1b191b,0x242024][j%4],7)
 }
 const receiver=bone('听筒',-.124,1.553,-.069,neck);
 current=receiver;
 const handsetStart=xyz.length;
 tube([[.116,1.575,-.007],[.139,1.581,-.028],[.139,1.555,-.087],[.131,1.524,-.142],[.094,1.508,-.16]],[.015,.02,.014,.017,.023],0x17191b,14);
 oval(.115,1.576,-.01,.021,.03,.026,0x1d2021);
 oval(.095,1.508,-.155,.027,.022,.023,0x1a1d1e);
 for(let j=handsetStart;j<xyz.length;j+=3)xyz[j]*=-1;
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
 geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
 geo.setAttribute('skinIndex',new T.Uint16BufferAttribute(id,4));
 geo.setAttribute('skinWeight',new T.Float32BufferAttribute(weights,4));
 geo.setIndex(ix);geo.computeVertexNormals();
 const mat=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
 // Ambient fabric bounce on the dark jacket; avoid crushing the ribbing after the film curve.
 mat.onBeforeCompile=g=>{g.fragmentShader=g.fragmentShader.replace('#include <opaque_fragment>',[
   'float edge=1.-abs(dot(normal,normalize(vViewPosition)));',
   'outgoingLight+=vec3(.008,.009,.011)+.026*edge*edge*vec3(.81,.92,1.);',
   'outgoingLight+=.15*min(diffuseColor.rgb,vec3(.11));',
   '#include <opaque_fragment>'
 ].join('\n'))};
 const skinMesh=new T.SkinnedMesh(geo,mat);
 skinMesh.name='校服 · 学生';root.name='漫游者';root.add(skinMesh);skinMesh.add(hips);
 skinMesh.bind(new T.Skeleton(bones));skinMesh.receiveShadow=true;skinMesh.frustumCulled=false;
 let t=0,phase=0,walk=0,run=0,jump=0,call=0;
 function firstPerson(on){neck.scale.setScalar(on?.00001:1)}
 function update(dt,speed=0,vertical=0,air=false,phone=false){
   dt=max(0,min(.15,dt));t+=dt;
   const approach=(v,end,k=13)=>mix(v,end,1-Math.exp(-dt*k));
   run=approach(run,clamp((speed-3.35)/3));
   walk=approach(walk,phone?0:clamp(speed/1.8));
   call=approach(call,phone?1:0,16);
   jump=approach(jump,air?1:0,21);
   phase+=dt*(5.9+min(speed,8)*.62)*max(.15,walk);
   const swing=sin(phase),cycle=cos(phase),bounce=cos(2*phase),relax=sin(t*2.05);
   const stride=walk*(1-jump),ascent=clamp(.5+.1*vertical);
   hips.position.y=.894+.0009*relax+stride*(.018*bounce-.021)+jump*.017;
   hips.position.x=.016*swing*stride;
   hips.rotation.y=-.081*swing*stride;
   trunk.rotation.set(-.016-.16*run*stride-.095*jump,.14*swing*stride,-.02*swing*stride);
   spine.rotation.set(.012+.011*relax-.048*jump,.087*swing*stride+.023*call,0);
   neck.rotation.set(-.034+.117*run*stride+.02*relax,-.08*swing*stride+.055*sin(t*.85),+.055*call);
   receiver.scale.setScalar(call>.68?1:.00001);
   for(const {s,hip,knee,foot,arm,elbow,hand,grip} of limbs){
     let sw=s*swing,lift=max(0,s*cycle),a=call*(s<0?1:0);
     let bend=(.067+lift*lift*(.61+run*.8))*stride;
     hip.rotation.set(.024+stride*(sw*(.418+run*.25))+.46*bend+jump*(.62+s*.42+ascent*.15),0,.013*s);
     knee.rotation.x=-.053-bend-jump*(.86-.19*s);
     foot.rotation.set(.029+.41*bend-.18*stride*sw-jump*.24,-s*.07,0);
     arm.rotation.set(mix(-.106-stride*sw*(.47+.26*run)-.43*stride*run+jump*(.06-s*.63),1.38,a),.018*s-.215*a,s*(.005+.024*relax+.052*stride+.22*jump)+.085*a);
     elbow.rotation.set(mix(.23+stride*(.17+run*.84-.14*sw)+jump*.67,2.43,a),0,-s*.055+.116*a);
     hand.rotation.x=-.08-.26*a;grip.rotation.z=-s*(.08+run*.42*stride+1.05*a);
   }
 }
 update(0);
 return {root,update,firstPerson,bones,limbs}
};

