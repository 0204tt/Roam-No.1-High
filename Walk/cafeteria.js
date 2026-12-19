// Long communal dining rows, square tiled supports and a continuous pass on the right.
window.fitCafeteria=function({s,box:place,contact:shade,canvasMat,round,obs,roomFinish,H,d,offset}){
 const T=THREE,pi=Math.PI;
 let seed=683;
 const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const steel=roomFinish(new T.MeshLambertMaterial({color:0xb9c0c2})), shine=steel.onBeforeCompile;
 steel.onBeforeCompile=g=>{
   shine(g);
   g.fragmentShader=g.fragmentShader.replace('outgoingLight*=shade;',[
    'vec3 eye=normalize(vViewPosition);vec3 refl=reflect(-eye,normal);',
    'float strip=pow(max(0.,cos(refl.x*10.+refl.y*5.)),10.);',
    'outgoingLight=outgoingLight*(.62+.39*step(.18,refl.y)+.27*strip)+.062*pow(1.-abs(dot(normal,eye)),3.)+.058*fleck(face*vec2(8.,940.));',
    'outgoingLight*=shade;'].join('\n'))
 };steel.customProgramCacheKey=()=>'brushed-steel-1';
 const milk=0xeeeef0,white=0xf1ede4,shadow=0x393738,charcoal=0x26292a,frame=0x6b7171;
 const tube=new T.MeshBasicMaterial({color:0xfffffc});

 // Derive individual dining poses from the same original student mesh family used in class.
 // Trim the model to one pupil per prototype and instance them, sharing one breathing clock.
 const donor=new T.Group();window.classmates({s:donor,title:'',roomFinish});
 const model=donor.userData.classGroup, template=model.geometry,attr=template.attributes;
 s.userData.breath=donor.userData.breath;
 const ranges=[];
 for(let i=0;i<attr.position.count;i++)if(!i||attr.motion.getX(i)!==attr.motion.getX(i-1))ranges.push(i);
 ranges.push(attr.position.count);
 const poses=[];
 for(let h=0;h<18;h++){
   const start=ranges[h],end=ranges[h+1],g=new T.BufferGeometry(),faces=[];
   for(const [k,v] of Object.entries(attr))g.setAttribute(k,new T.BufferAttribute(v.array.slice(3*start,3*end),3));
   const {position:p,motion:q,color:c}=g.attributes;
   let cx=0,cz=0;
   for(let i=0;i<16;i++){cx+=p.getX(i)/16;cz+=p.getZ(i)/16}
   const standing=h>=14, long=h%3===0;
   const tone=new T.Color([0xd8a180,0xdcae90,0xc28e71][h%3]);
   for(let i=0;i<p.count;i++){
     let a=p.getX(i)-cx,b=p.getY(i),z=p.getZ(i)-cz;
     const elbow=b>.735&&b<.911&&z<-.207&&!q.getZ(i);

     if(standing){b+=.411;if(elbow)z+=.036}
     else{
        const lean=q.getY(i)*(.101+(h%5)*.016);
        if(q.getZ(i)){z-=lean;b-=.052+.019*(h%3)}
        else{z-=lean*.52;b-=.016}
     }
     p.setXYZ(i,a,b,z);
   }
   for(let i=0;i<template.index.count;i+=3){
     const v=template.index.array[i]-start;
     if(v<0||v>=p.count)continue;
     const v2=template.index.array[i+1]-start,v3=template.index.array[i+2]-start;
     if(standing&&Math.max(p.getY(v),p.getY(v2),p.getY(v3))<1.01&&Math.min(p.getZ(v),p.getZ(v2),p.getZ(v3))<-.22)continue;
     faces.push(v,v2,v3)
   }
   // Recolour complete, connected forearm sections, never an arbitrary patch of a sleeve.
   if(!long){
     const root=new Int32Array(p.count); for(let i=0;i<p.count;i++)root[i]=i;
     const find=x=>root[x]===x?x:(root[x]=find(root[x]));
     for(let i=0;i<faces.length;i+=3){
       const k=find(faces[i]);root[find(faces[i+1])]=k;root[find(faces[i+2])]=k
     }
     const sleeve=new Map;
     for(let i=0;i<p.count;i++){
       const j=find(i), v=sleeve.get(j)||[0,0,0,0,0];
       v[0]++;v[1]+=p.getY(i);v[2]+=p.getZ(i);v[3]+=c.getX(i);v[4]+=c.getY(i);sleeve.set(j,v)
     }
     for(let [j,[n,y,z,r,q]] of sleeve){
       const ht=y/n-(standing?.411:0);
       sleeve.set(j,ht<.885&&ht>.762&&z/n<-.213&&r/n>.51&&q/n>.43);
     }
     for(let i=0;i<p.count;i++)if(sleeve.get(find(i)))c.setXYZ(i,tone.r,tone.g,tone.b);
   }
   g.setIndex(faces);g.computeVertexNormals();
   poses.push({g,batch:[]});
 }
 const delta=new T.Object3D(),shoe=new T.SphereGeometry(1,7,4);
 const red=new T.MeshBasicMaterial({color:0xb0392c});
 const badges=new Map();
 // Same furniture system, no duplicate student geometry or separate clocks.
 for(const west of [true,false]){
   const ox=west?0:offset, oy=west?0:2*d;
   const box=(a,b,...args)=>place(a+ox,b+oy,...args);
   const contact=(a,b,w,l)=>shade(a+ox,b+oy,w,l);
   const accent=west?'#813525':'#1f534a';
   seed=west?683:3781;
   const poster=canvasMat(288,614,(g,w,h)=>{
     g.fillStyle='#fcf5e7';g.fillRect(0,0,w,h);
     g.lineWidth=5;g.strokeStyle='#d9b680';g.strokeRect(6,6,w-12,h-12);
     g.fillStyle=accent;g.fillRect(9,10,w-18,103);g.textAlign='center';g.fillStyle='#fff7da';g.font='bold 42px SimSun';g.fillText('文明用餐',144,74);
     g.font='bold 45px KaiTi,SimSun';g.fillStyle='#65312b';
     ['珍惜粮食','光盘行动'].forEach((str,i)=>[...str].forEach((a,j)=>g.fillText(a,196-101*i,211+j*69)));
     g.fillStyle='#c89955';for(let i=0;i<10;i++){g.beginPath();g.ellipse(73+i*16,576-i*5,7,19,.7,0,pi*2);g.fill()}
   });
   // Columns stand clear of the traversable centre aisle.
   for(let y of [-9.24,-3.08,3.08,9.24]){
     box(-ox/2,y,H-.313,23.9+ox,.52,.472,white);
     for(let a of west?[-4.8,8.35]:[-4.8-offset,-4.8,8.35]){
       box(a,y,2.28,.593,.59,4.55,white,true);
       box(a,y,4.042,.766,.746,.157,white);
       box(a,y,.57,.607,.606,1.14,0xe5e0dd);box(a,y,.092,.64,.634,.184,0x646263);
       box(a,y,1.162,.617,.616,.049,frame);
       for(let sign of [-1,1])box(a,y+sign*.307,2.13,.39,.027,.88,poster,false,sign<0?0:pi);
       box(a-.306,y,2.13,.39,.027,.88,poster,false,-pi/2);
       box(a,y-.34,1.407,.22,.11,.222,0xdddce2);
       box(a,y-.4,1.434,.164,.022,.062,0x516775);contact(a,y,2,1.5);
     }
   }
   for(let a of [...(west?[]:[-10.5-offset,-7.78-offset,-4.8-offset,-1.48-offset]),-10.5,-7.78,-4.8,-1.48,1.81,5.11,8.35,10.55]){
      box(a,0,H-.19,.282,26.85,.24,white);
      for(let y=-12.32;y<=12.33;y+=3.08)if(Math.abs(Math.round(y/3.08)%2)!==1){
        box(a,y,H-.378,.243,1.558,.13,0xd4d6d5);
        for(let k of [-1,1])box(a+k*.064,y,H-.45,.087,1.49,.036,tube);
      }
   }
   if(!west){
   const backGlow=canvasMat(512,512,(g,w,h)=>{
     let grad=g.createLinearGradient(0,0,0,h);
     grad.addColorStop(0,'#e6f6ff'); grad.addColorStop(.62,'#fdfcfa');grad.addColorStop(1,'#c8d3c6');
     g.fillStyle=grad;g.fillRect(0,0,w,h);
   });
   for(let i=-7;i<=2;i++){
     const a=i*3.25+.53;
     box(a,d-.175,2.06,3.07,.09,2.25,backGlow);
     for(let k=-2;k<=2;k++)box(a+k*.768,d-.239,2.06,.054,.053,2.3,0xd2d3d2);
     for(let h of [.967,2.57,3.184])box(a,d-.239,h,3.115,.055,.061,0xd2d3d2);
     box(a,d-.161,3.39,3.18,.16,.35,0xdecdb8);
   }
   const clock=canvasMat(300,300,(g,w,h)=>{
     g.fillStyle='#383736';g.fillRect(0,0,w,h);g.fillStyle='#f9f5ed';g.fillRect(16,16,w-32,h-32);
     g.translate(150,150);g.fillStyle='#2e3033';
     for(let i=0;i<12;i++){g.fillRect(-4,99,8,19);g.rotate(pi/6)}
     g.fillRect(-6,-68,12,72);g.rotate(1.03);g.fillRect(-3,-99,6,108);
   });
   box(-1.48,d-.3,3.824,.462,.089,.462,clock);
   }
   // Numbered windows: dark lintel, diffused upper glass, ticket badges and a continuous black sill.
   const glass=canvasMat(768,304,(g,w,h)=>{
     let grad=g.createLinearGradient(0,0,0,h);grad.addColorStop(0,'#9faeb4');grad.addColorStop(.9,'#edeceb');grad.addColorStop(1,'#b8b8bd');
     g.fillStyle=grad;g.fillRect(0,0,w,h);
     for(let i=0;i<8;i++){g.fillStyle=i%2?'#effaff45':'#4044440d';g.fillRect(rand()*w,0,rand()*123,h)}
     g.fillStyle='#ffffff94';g.fillRect(142,55,315,9);g.fillRect(202,75,323,6)
   });

   for(let row of [6.32,-6.32]){
     // At the inward corner of the L the east-facing west door needs a full
     // opening; shorten the counter by one bay instead of putting a door in it.
     const cut=west&&row<0?2.47:0, yy=row+cut*.5;
     box(10.92,yy,.473,1.936,12.46-cut,.937,0xd6d7d5,true);
     box(10.919,yy,.957,2.097,12.53-cut,.106,charcoal);
     box(10.128,yy,3.049,.284,12.48-cut,.34,shadow);
     box(10.95,yy,3.794,1.955,12.55-cut,1.13,white);
     box(10.08,yy,2.453,12.433-cut,.076,.812,glass,false,-pi/2);
     box(10.089,yy,1.922,.188,12.432-cut,.251,steel);
     box(10.072,yy,1.772,.206,12.43-cut,.036,0x414749);
     box(11.24,yy,1.71,.34,12.469-cut,.056,steel);
     box(11.24,yy,1.662,.271,12.43-cut,.029,tube);
     box(11.793,yy,1.891,.097,12.51-cut,1.91,0x899291);
     box(10.827,yy,2.839,1.449,12.49-cut,.072,tube);
     for(let k=cut?-1:-2;k<=2;k++){
       let y=row+k*2.47,id=(row>0?8:3)+k-(west?1:0);
       box(10.113,y-1.23,1.984,.178,.076,1.977,steel);
       box(10.029,y,1.06,.053,2.382,.11,steel);
       for(let i of [-1,1]){
          box(11.188,y+i*.859,1.263,.19,.19,.368,steel,false,0,round);
          box(11.188,y+i*.859,1.455,.221,.221,.03,0xaeb4b7,false,0,round);
          box(11.188,y+i*.859,1.499,.065,.065,.043,charcoal,false,0,round)
       }
       for(let k of [-1,1]){
         box(10.145,y+k*.496,1.489,.053,.013,.827,frame);
         box(10.023,y+k*.496,.586,.04,.032,.688,frame)
       }
       box(9.943,y,.851,.025,2.456,.036,frame);
       box(9.935,y,.123,.035,2.47,.192,steel);
       box(9.931,y,2.097,.196,.196,.036,red,false,0,round).rotation.z=pi/2;
       if(!badges.has(id))badges.set(id,canvasMat(128,128,g=>{g.fillStyle='#ae342e';g.fillRect(0,0,128,128);g.textAlign='center';g.fillStyle='#fff';g.font='bold 55px Arial';g.fillText(String(id).padStart(2,'0'),64,83)}));
       box(9.908,y,2.097,.225,.017,.221,badges.get(id),false,-pi/2);
       for(let j=-2;j<=2;j++){
         box(10.53,y+j*.456,1.066,.533,.428,.149,steel);
         box(10.53,y+j*.456,1.155,.473,.365,.039,[0xa5572a,0xad7224,0xcb9937,0x729348,0xf4deaa][j+2]);
       }
       box(10.044,y-.86,1.268,.115,.297,.348,frame);
       box(9.971,y-.86,1.293,.033,.218,.109,0x295a53);
       contact(10.04,y,1.39,4.02);
     }
   }
   for(let y of [-5.94,5.94]){
      box(8.88,y,.614,1.139,.519,1.213,steel,true);
      box(8.91,y,1.717,.992,.493,1.062,steel);
      box(8.322,y,.624,.038,.453,.369,frame);
      box(8.285,y,.865,.09,.161,.087,0xa24028);
   }


   function person(a,b,rot,up=false){
     const item=poses[up?14+Math.floor(rand()*4):Math.floor(rand()*14)];
     delta.position.set(a+ox,0,-b-oy);delta.rotation.y=rot;delta.scale.set(1,.985+rand()*.036,1);delta.updateMatrix();
     item.batch.push(delta.matrix.clone());
     if(up){
       for(let j of [-1,1]){
         const ax=a+j*.099*Math.cos(rot),by=b+j*.099*Math.sin(rot);
         box(ax,by,.512,.086,.092,.892,0x1e302b,false,rot,round);
         box(ax+j*.081*Math.cos(rot),by+j*.081*Math.sin(rot),.476,.018,.036,.794,0xf4f2de,false,rot);
         box(ax-.038*Math.sin(rot),by+.038*Math.cos(rot),.078,.071,.141,.076,0x242321,false,rot,shoe);
       }
       const cx=a-.518*Math.sin(rot),cy=b+.518*Math.cos(rot);
       box(cx,cy,1.191,.441,.302,.039,steel,false,rot);
       for(let k of [-1,1]){
         box(cx+k*.083*Math.cos(rot),cy+k*.083*Math.sin(rot),1.222,.073,.036,.051,k===1?0xe9d9ac:0xa05322,false,rot,shoe);
       }
       obs.push([a+ox,b+oy,.515,.472]);
     }
     contact(a,b,1.12,1.46)
   }
   const foods=[0xd39b39,0x8d4327,0xb75233,0x5c8737,0xecb653,0x91ac4d];
   const porridge=0xece3c8;
   function portion(a,b,level,k,r){
     box(a,b,level,.413,.276,.023,steel,false,r);
     for(let i of [-1,1])box(a,b+i*.131,level+.019,.406,.013,.026,steel);
     for(let i of [-1,1])box(a+i*.2,b,level+.019,.013,.267,.026,steel);
     box(a-.092*k,b,level+.024,.092,.103,.04,porridge,false,0,shoe);
     for(let i=0;i<2;i++){
       const col=foods[~~(rand()*foods.length)];
       box(a+.094*k,b+i*.127-.065,level+.02,.083,.054,.029,col,false,0,shoe);
       for(let t=-1;t<2;t++)box(a+(.091+.039*t)*k,b+i*.127-.072+rand()*.038,level+.048,.04,.037,.019,t===0?0x779044:col,false,rand(),shoe);
     }
     for(let i=0;i<2;i++){
        const stick=box(a+(.063+i*.014)*k,b-.039*k,level+.108,.0057,.274,.0061,0x703f1d,false,.39+i*.052);
        stick.rotation.order='YXZ';stick.rotation.x=.61*k
     }
   }
   // Each run consists of paired six-seat, two-sided tables with low metal stools.
   for(let a of west?[-8.1,-1.48,5.11]:[-8.1-offset,-1.48-offset,-8.1,-1.48,5.11])for(let n=-3;n<=(west?4:3);n++){
      // Continue the two outer table rows through the junction. The centre
      // position is occupied by the white divider and its short return feet.
      if(n===4&&a===-1.48)continue;
      const b=n===4?d:3.08*n;
      contact(a,b,6.65,3.08);
      obs.push([a+ox,b+oy,2.637,1.193]);
      for(let split of [-1,1]){
        let tx=a+split*1.178;
        box(tx,b,.739,2.347,.847,.048,shadow);
        box(tx,b,.766,2.333,.834,.026,milk);
        box(tx,b,.692,2.304,.711,.06,steel);
        for(let j of [-1,1])for(let q of [-1,1]){
           box(tx+j*1.019,b+q*.301,.336,.047,.055,.655,steel);
           box(tx+j*1.019,b+q*.301,.026,.061,.067,.049,charcoal);
        }
      }
      for(let j=-3;j<=3;j++)for(let k of [-1,1]){
         const xx=a+j*.666,yy=b-.687*k;
         box(xx,yy,.439,.398,.343,.047,k===1?shadow:charcoal);
         box(xx,yy,.395,.388,.297,.052,steel);
         for(let e of [-1,1]){
            box(xx+e*.147,yy,.207,.028,.288,.029,frame);
            for(let f of [-1,1])box(xx+e*.147,yy+f*.122,.187,.024,.026,.37,steel);
         }
         const occ=rand()<(a< -3?.395:.54);
         if(!occ)continue;
         person(xx,yy,(k===1?0:pi)+(rand()-.5)*.225);
         portion(xx,b-.189*k,.798,k,0);
         if(rand()<.24){
            box(xx+.264*k,b-.157*k,.867,.035,.035,.173,rand()<.5?0x9ea3a1:0xe8dcc3,false,0,round);
            box(xx+.264*k,b-.157*k,.963,.032,.032,.021,shadow,false,0,round)
         }
      }
   }
   // Queues face the kitchen; other students wait in transverse aisles.
   for(let b of [-10.83,-7.38,-4.85,-2.23,.97,4,7.52,10.22]){
     if(west&&b<-9.45)continue;
     person(9.245,b,-pi/2,true);
     if(rand()<.58)person(8.38,b+.19,-pi/2+.098,true);
   }
   for(let k of [-1,1]){
     person(4.858,k*4.456,k<0?pi:0,true);person(-2.221,k*7.688,.024,true);
     person(-4.8,k*5.17,pi*.42,true);
   }
 }
 // Cluster the fine hair/garment surfaces once for background rows. Keep
 // material boundaries and motion weights so a pose does not jump at LOD.
 function distant(g){
   const pos=g.attributes.position,col=g.attributes.color;
   const bins=new Map(),ids=new Uint16Array(pos.count),tri=[];
   for(let i=0;i<ids.length;i++){
     const color=(col.getX(i)>.44?1:0)+(col.getY(i)>.25?2:0)+(col.getZ(i)>.2?4:0);
     const hash=Math.round(pos.getX(i)*23)+64*Math.round(pos.getZ(i)*23)
       +4096*Math.round(pos.getY(i)*23)+262144*color;
     if(!bins.has(hash))bins.set(hash,i);
     ids[i]=bins.get(hash)
   }
   const idx=g.index.array;
   for(let i=0;i<idx.length;i+=3){
     const a=ids[idx[i]],b=ids[idx[i+1]],c=ids[idx[i+2]];
     if(a!==b&&b!==c&&a!==c)tri.push(a,b,c)
   }
   const out=new T.BufferGeometry();
   for(const [k,attr] of Object.entries(g.attributes))out.setAttribute(k,attr);
   out.setIndex(tri);return out
 }
 model.material.customProgramCacheKey=()=> 'dining-student-v6';
 const frustum=new T.Frustum(),pv=new T.Matrix4(),bound=new T.Sphere();
 for(let pose of poses){
    const {g,batch}=pose;
    if(!batch.length){g.dispose();continue}
    g.computeBoundingSphere();
    pose.levels=[g,distant(g)].map(shape=>{
      const m=new T.InstancedMesh(shape,model.material,batch.length);
      m.frustumCulled=false;m.instanceMatrix.setUsage(T.DynamicDrawUsage);
      m.userData.unique=true;m.name='午间 · 用餐同学';s.add(m);return m
    })
 }
 // Do not render several hundred full-resolution pupils behind the camera.
 s.onBeforeRender=(_,scene,camera)=>{
    frustum.setFromProjectionMatrix(pv.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
    for(const {levels,batch,g} of poses){
      if(!levels)continue;
      levels[0].count=levels[1].count=0;
      for(const matrix of batch){
        bound.copy(g.boundingSphere).applyMatrix4(matrix);
        if(!frustum.intersectsSphere(bound))continue;
        const m=levels[camera.position.distanceToSquared(bound.center)<104?0:1];
        m.setMatrixAt(m.count++,matrix)
      }
      for(const m of levels){m.visible=m.count>0;if(m.visible)m.instanceMatrix.needsUpdate=true}
    }
 };
 template.dispose();
};


