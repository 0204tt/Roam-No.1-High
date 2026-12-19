/* 双人组的独立课桌：按校方影像表现灰色升降钢架、木纹板、搁书斗与侧边挂兜。*/
window.fitDesks=function({box,contact,canvasMat,s,round,unit,obs,solid,roomFinish,title}){

 const T=window.THREE;
 let seed=0x66121;
 function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
 const pick=ar=>ar[Math.floor(rnd()*ar.length)], wig=(range)=>range*(rnd()*2-1);
 const tau=2*Math.PI;
 const metal=0xa7a896,edge=0xd4cebb,iron=0x7a7e74,ink=0x232b30,deep=0x131e21,
       sheets=0xeee9d9,cream=0xf9f6ed,yellow=0xdca653,brass=0xa37d51,black=0x202322;
 const paper=[0xdad3c0,0xe9e0c7,0xece8d7,0xcec6b0,0xd0d0c8],
       cases=[0x23323e,0x394541,0x713438,0x3e3c40,0x8b6550];
 const wood=roomFinish(new T.MeshLambertMaterial({color:0xdfb67c}),1);
 const honey=roomFinish(new T.MeshLambertMaterial({color:0xe6c18b}),1);
 const seal=roomFinish(new T.MeshLambertMaterial({color:0xbc8750}),1);
 const fabrics=cases.map(color=>roomFinish(new T.MeshLambertMaterial({color}),3));
 // A few normalized meshes shared by all 56 seats. Round horizontal perimeters with narrow chamfers.
 function softened(rx,rz,bev,lift,steps=2){
    const points=[],indices=[],uv=[];
    for(const [sy,b] of [[-.5,1],[-.5+lift*.32,.27],[-.5+lift,0],[.5-lift,0],[.5-lift*.32,.27],[.5,1]]){
      for(let i=0;i<4;i++)for(let k=0;k<=steps;k++){
        const a=(i+k/steps)*tau/4;
        const x=(i===0||i===3?1:-1)*(.5-rx)+Math.cos(a)*(rx-bev*b);
        const z=(i<2?1:-1)*(.5-rz)+Math.sin(a)*(rz-bev*b*rz/rx);
        points.push(x,sy,z);uv.push(.5+x,.5-z);
      }
    }
    const n=(steps+1)*4;
    for(let i=0;i<n;i++){
      const j=(i+1)%n;
      for(let row=0;row<5;row++){
        const a=i+row*n,b=j+row*n;
        indices.push(a,a+n,b,b,a+n,b+n);
      }
    }
    for(let i=1;i<n-1;i++)indices.push(0,i,i+1,n*5,n*5+i+1,n*5+i);
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(points,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    geo.setIndex(indices);geo.computeVertexNormals();return geo;
 }
 const top=softened(.029,.04,.009,.23,3), seat=softened(.092,.108,.013,.20,3);
 const satchel=softened(.17,.28,.109,.145,3),pouch=softened(.16,.3,.092,.25);
 const penBody=softened(.055,.18,.04,.26);
 // Raised near the gutter like an open exercise sheet. This carries the printed spread, not the book block.
 const spread=new T.PlaneGeometry(1,1,26,2);spread.rotateX(-Math.PI/2);
 const p=spread.attributes.position;
 for(let i=0;i<p.count;i++){
    const x=Math.abs(p.getX(i))*2;
    p.setY(i,.0007+.0057*Math.sin(Math.PI*Math.pow(x,.62))*(1.14-.65*x)+.0007*p.getZ(i)*x);
 }
 spread.computeVertexNormals();
 const flat=new T.PlaneGeometry(1,1);flat.rotateX(-Math.PI/2);
 function printed(w,h,draw){
    const raw=canvasMat(w,h,draw);
    const out=roomFinish(new T.MeshLambertMaterial({map:raw.map}));
    raw.dispose();return out;
 }
 // Each photo is shared by every copy in this classroom, including those in drawers.
 // makeInterior groups identical material/geometry pairs and disposes them on exit.
 const subjects=['数学 · 必修第一册','数学 · 选择性必修第二册','物理 · 必修第三册'];
 const accent=['#156f88','#287c77','#475580'];
 const loader=new T.TextureLoader();
 const volumes=window.TEXTBOOKS.map((uri,id)=>{
    const tex=loader.load(uri);
    tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=8;
    tex.name=subjects[id];
    const print=roomFinish(new T.MeshLambertMaterial({map:tex}));
    // A homography maps a rectangular page back to the sloping edges in photo 1.
    // Its lower left corner runs out of shot; taper only the blank snowy margin.
    const face=new T.PlaneGeometry(1,1,id===0?4:1,id===0?16:1);
    const uv=face.attributes.uv;
    for(let j=0;j<uv.count;j++){
       const u=uv.getX(j),v=1-uv.getY(j);
       if(id===0){
          const f=v*752/(1262-510*v);
          const x=245-346*f+u*(752+510*f);
          uv.setXY(j,Math.max(4,x)/1440,1-(2+971*f)/1080);
       }else if(id===1){
          uv.setXY(j,(6+784*u)/795,1-(3+1060*v)/1128);
       }else{
          uv.setXY(j,(4+1198*u)/1206,1-(7+1689*v)/1814);
       }
    }
    face.rotateX(-Math.PI/2);face.translate(0,.5,0);
    // Separate coloured binding, paper grain bands and thin cover lips.
    // No top face behind the photograph: coplanar pages would flicker at a distance.
    const skin=[0x295d79,0x52a3a6,0x242439][id];
    const back=[0x338781,0x78b4ad,0x3e6870][id];
    const pos=[],col=[],ix=[];
    function quad(a,b,c,d,color){
       const n=pos.length/3, rgb=new T.Color(color);
       pos.push(...a,...b,...c,...d);ix.push(n,n+1,n+2,n,n+2,n+3);
       for(let j=0;j<4;j++)col.push(rgb.r,rgb.g,rgb.b);
    }
    function band(low,high,m){
       for(const side of [-1,1]){
          const x=.5*side;
          quad([-x,low,x],[x,low,x],[x,high,x],[-x,high,x],m);
          quad([x,low,x],[x,low,-x],[x,high,-x],[x,high,x],side===1?m:back);
       }
    }
    band(-.5,-.437,skin);band(-.437,-.15,0xd4cdbc);
    band(-.15,-.123,0xb7b09e);band(-.123,.21,0xf4f0e4);
    band(.21,.231,0xbcb6a6);band(.231,.442,0xe5e1d5);band(.442,.5,skin);
    quad([-.5,-.5,-.5],[.5,-.5,-.5],[.5,-.5,.5],[-.5,-.5,.5],skin);
    const block=new T.BufferGeometry();
    block.setAttribute('position',new T.Float32BufferAttribute(pos,3));
    block.setAttribute('color',new T.Float32BufferAttribute(col,3));
    block.setIndex(ix);block.computeVertexNormals();
    return {face,print,block,skin};
 });
 const binding=roomFinish(new T.MeshLambertMaterial({vertexColors:true}));
 const topics=['函数的概念与性质','导数与切线','静电场及其应用'];
 const chapters=[
    [
      ['函数的定义域','给定实数集合 A 和 B，对 A 中每一个数 x，','按确定的对应关系，都有唯一的数 y 与之对应。','输入值构成定义域，输出值构成值域。','f(x) = x²  −  1','画出函数在区间 [−2, 2] 上的图象。','图象的对称轴是什么？','当 x 从 −2 逐渐增大到 0 时，函数值怎样变化？','比较 f(−1) 和 f(1)，并说明理由。'],
      ['单调性与最值','设 x₁、x₂ 是区间中的任意两个数，且 x₁ < x₂。','如果总有 f(x₁) < f(x₂)，则函数在这个区间上','单调递增。试结合图象判断函数的单调区间。','f(x) = x²','在同一坐标系中画出 y = x² 和 y = x² + 1。','观察图象，说明它们之间的位置关系。','求函数在区间 [−1, 3] 上的最大值和最小值。','区间改变时，最值是否也会改变？']
    ],[
      ['平均变化率','从一个物体的运动过程出发，考虑一段时间内','位置变化量与时间变化量的比值。','图象上两点连线的斜率表示平均变化率。','k = [ f(x + Δx) − f(x) ] / Δx','设 f(x) = x²，取 x = 1，写出平均变化率。','当 Δx 分别为 0.1 和 0.01 时，计算其值。','改变 Δx 的符号，结果有什么规律？','用坐标纸作图，观察割线的变化。'],
      ['导数的几何意义','当动点沿曲线逐渐靠近定点时，割线的位置','也会发生变化。利用极限的思想研究切线。','函数在一点处的导数就是对应切线的斜率。','y − f(a) = f′(a) ( x − a )','已知曲线 y = x²，求过点 (1, 1) 的切线方程。','画出曲线和切线，检验所得结果。','是否存在与直线 y = 4x 平行的切线？','若存在，求出切点坐标。']
    ],[
      ['电场强度','为了描述电场的强弱和方向，把试探电荷受到','的电场力与它的电荷量的比值叫作电场强度。','正试探电荷的受力方向就是该点电场的方向。','E = F / q','在点电荷周围，比较不同位置的电场强度。','用箭头标出正试探电荷所受力的方向。','若将试探电荷换成带负电的小球，受力方向','如何改变？该点的电场强度改变吗？'],
      ['电场线','电场线可以形象地描述电场的分布。电场线','上某一点的切线方向，表示该处电场的方向。','线的疏密反映电场的强弱。','E = k Q / r²','图中带正电的小球近似看成点电荷。','电场强度大小与距离有什么关系？','离点电荷的距离增大为原来的两倍时，','电场强度变为原来的几分之几？']
    ]
 ];
 const pages=topics.map((topic,id)=>printed(960,666,(g,w,h)=>{
    g.fillStyle=id%2?'#f8f5eb':'#f0ede3';g.fillRect(0,0,w,h);
    const c=accent[id];
    for(let page=0;page<2;page++){
      const x=page*480+35,p=chapters[id][page];
      g.fillStyle=c;g.font='15px Microsoft YaHei';
      g.fillText(subjects[id],x,28);g.fillText(topic,x+234,28);
      g.fillRect(x,37,408,1.7);
      g.fillStyle='#3c382f';g.font='bold 24px SimSun';g.fillText(p[0],x,86);
      g.font='16px SimSun';for(let k=1;k<=3;k++)g.fillText(p[k],x,90+29*k,410);
      g.fillStyle='#e3e8e4';g.fillRect(x,195,410,41);
      g.fillStyle=c;g.font='italic 19px Georgia';g.fillText(p[4],x+60,222);
      g.save();g.translate(x+200,330);
      g.beginPath();g.strokeStyle='#5d6668';g.lineWidth=1.8;
      if(id===2){
        for(let k=0;k<12;k++){
          g.rotate(tau/12);g.moveTo(15,0);g.lineTo(74,0);
          g.moveTo(44,-4);g.lineTo(56,0);g.lineTo(44,4);
        }
        g.stroke();g.fillStyle='#b65146';g.beginPath();g.arc(0,0,13,0,tau);g.fill();
        g.fillStyle='white';g.font='bold 17px Georgia';g.fillText('+',-5,5);
      }else{
        g.moveTo(-110,25);g.lineTo(110,25);g.moveTo(0,-77);g.lineTo(0,66);g.stroke();
        g.strokeStyle=c;g.beginPath();g.moveTo(-85,-65);
        g.quadraticCurveTo(0,125,85,-65);g.stroke();
        if(id===1){
          g.strokeStyle='#b65146';g.beginPath();g.moveTo(0,51);g.lineTo(99,-52);g.stroke();
        }
      }
      g.restore();
      g.fillStyle=c;g.font='bold 18px SimSun';g.fillText('思考与练习',x,450);
      g.font='16px SimSun';g.fillStyle='#423e38';
      for(let k=5;k<9;k++)g.fillText((k%2?((k-3)/2)+'. ':'    ')+p[k],x,483+30*(k-5),411);
      g.font='13px Georgia';g.fillStyle='#635c51';g.fillText(String(26+id*8+page),x+200,646);
      if(id%2===0){
        g.strokeStyle='#b64d47';g.lineWidth=2.3;g.beginPath();g.moveTo(x+278,515);g.lineTo(x+288,526);g.lineTo(x+308,490);g.stroke();
        g.strokeStyle='#974a3a99';g.beginPath();g.ellipse(x+82,439,80,18,-.08,0,tau);g.stroke();
      }
    }
    const gutter=g.createLinearGradient(441,0,519,0);
    for(const [p,c] of [[0,'#42290800'],[.42,'#512c1127'],[.5,'#3e2e115c'],[.58,'#fff8da46'],[1,'#42290800']])gutter.addColorStop(p,c);
    g.fillStyle=gutter;g.fillRect(441,0,78,h);
 }));

 // Contact occlusion beneath loose items only; tint follows the wood rather than an opaque card.
 function shade(circle){
   const m=canvasMat(160,160,(g,w,h)=>{
     g.shadowColor='#35200699';g.shadowBlur=7;g.shadowOffsetX=2;g.shadowOffsetY=3;
     g.fillStyle='#35200699';g.beginPath();
     if(circle)g.arc(80,80,67,0,tau);else g.rect(13,13,134,134);g.fill();
   });m.transparent=true;m.depthWrite=false;m.opacity=.64;return m;
 }
 const ao=shade(false),aoCup=shade(true);
 // Use a single volumetric model on the desk, in the shelf and in the side pocket.
 function book(a,b,z,r,id,scale=1,shadow=false,pocket=0){
   const v=volumes[id],w=.19*scale,l=.266*scale,h=[.014,.016,.013][id]*scale;
   if(shadow)box(a,b,z+.0003,w*1.24,l*1.24,1,ao,false,r,flat);
   for(const [m,g] of [[binding,v.block],[v.print,v.face]]){
      const ob=box(a,b,pocket?z:z+h/2,w,l,h,m,false,r,g);
      if(pocket)ob.rotation.z=-pocket*Math.PI/2;
   }
   return z+h;
 }
 function stack(a,b,z,n,id,scale,angle=0,shadow=true){
   for(let j=0;j<n;j++){
      const c=(id+j)%3, x=a+wig(.008), y=b+wig(.012);
      z=book(x,y,z,angle+wig(.073),c,scale+wig(.026),shadow&&j===0);
   }
 }
 function desk(a,b,k,row,group,id){
   const frame=pick([metal,metal,0xb4b6ab]),surface=rnd()>.46?honey:wood;
   contact(a,b-.12,1.14,1.21);
   box(a,b,.762,.698,.50,.036,surface,true,0,top);
   box(a,b,.741,.676,.483,.008,seal,false,0,top);
   // Folded sheet-metal shelf under the top, with a front lip, flanges and rubber foot plugs.
   box(a,b+.018,.555,.624,.401,.018,iron);
   box(a,b-.18,.559,.624,.016,.024,metal);
   box(a,b+.211,.645,.628,.022,.18,frame);
   box(a,b+.198,.641,.607,.006,.16,0x5d645d);
   box(a,b+.148,.244,.554,.031,.034,frame);
   for(const side of [-1,1]){
      let x=a+side*.278;
      box(a+side*.307,b+.016,.648,.016,.396,.182,frame);
      box(x,b,.036,.051,.449,.041,frame);
      box(x,b+.026,.244,.038,.061,.401,frame);
      box(x,b+.026,.464,.046,.071,.325,frame);
      box(x+side*.022,b+.026,.324,.006,.072,.039,iron);
      for(let i=0;i<4;i++)box(x,b-.004,.135+.042*i,.009,.006,.008,ink);
      box(x,b,.726,.052,.446,.031,iron);
      for(let t of [-1,1]){
         box(x,b+t*.198,.029,.062,.075,.054,black);
         contact(x,b+t*.198,.188,.192);
      }
   }
   // Textbooks tucked into the desk, some protruding; each stack sits directly on the folded steel pan.
   for(let j of [-1,1]){
      stack(a+j*.141,b-.062,.567,5+Math.floor(rnd()*3),(id+(j>0?1:0))%3,1.035,0,false);
   }
   // A laminated seat and low back in a separate tube frame.
   const cx=a+wig(.012),cy=b-.51+wig(.012);
   contact(cx,cy,.788,.835);
   box(cx,cy,.441,.419,.397,.034,surface,true,0,seat);
   box(cx,cy,.416,.396,.359,.022,iron);
   box(cx,cy-.201,.767,.412,.036,.170,surface,false,0,seat).rotation.x=-.104;
   box(cx,cy-.204,.678,.372,.025,.026,seal);
   for(let side of [-1,1]){
     const x=cx+.164*side;
     box(x,cy,.032,.032,.426,.034,frame);
     box(x,cy-.011,.23,.029,.041,.398,frame);
     box(x,cy,.404,.03,.38,.032,frame);
     box(x,cy-.178,.607,.025,.032,.424,frame).rotation.x=-.076;
     for(let t of [-1,1]){
       box(x,cy+t*.186,.025,.041,.064,.043,black);
       box(x,cy-.22,.768+t*.045,.009,.009,.008,iron,false,0,round).rotation.x=Math.PI*.5;
     }
   }
   box(cx,cy-.052,.201,.334,.029,.028,frame);
   const out=a+k*.304;
   if(id%4!==2){
     box(out,b,.782,.021,.498,.004,black);
     box(out,b-.249,.737,.021,.005,.091,black);
     box(out,b+.249,.742,.021,.005,.081,black);
     box(out,b,.695,.021,.501,.008,black);
     box(out,b-.253,.725,.023,.006,.017,iron);
   }
   if(id%5===1){
     // Small laminated corner label.
     box(a+.226,b-.193,.783,.084,.033,.003,sheets);
     box(a+.226,b-.196,.785,.057,.003,.001,iron);
   }
   const own=row===3&&group===2&&k===-1;
   if(own){
     // The reserved seat shows all three original covers side by side from a seated eye.
     book(a-.219,b-.014,.781,.083,1,.965,true);
     book(a,b-.073,.781,-.024,0,1.04,true);
     book(a+.223,b+.014,.781,-.091,2,.95,true);
     box(a+.177,b-.173,.787,.147,.009,.009,ink,false,.062);
     box(a+.126,b-.176,.787,.042,.011,.011,0x486994,false,.062);
     box(a-.017,b+.159,.803,.186,.057,.039,0x394541,false,-.037,penBody);
     box(a-.017,b+.159,.823,.162,.006,.0025,iron,false,-.037);
   } else {
     const theme=(row+group+(id%3===0?1:0))%3;
     const opened=id%7===3||id%11===6;
     const bx=a+(opened?k*.071:wig(.012)),by=b-.061+wig(.012),yaw=wig(.078);
     if(opened){
       const w=.352+wig(.01),l=w*.693;
       box(bx,by,.7807,w*1.20,l*1.20,1,ao,false,yaw,flat);
       box(bx,by,.782,w+.008,l+.009,.002,volumes[theme].skin,false,yaw);
       box(bx,by,.786,w,l,.006,pick(paper),false,yaw);
       box(bx,by,.789,w,l,1,pages[theme],false,yaw,spread);
     } else {
       book(bx,by,.781,yaw,theme,1+wig(.033),true);
     }
     // Keep a gap between the open spread, tall reference pile and aisle.
     if(id%5!==0){
       const n=id%4===1?10+id%6:id%3===0?5+row:1+id%4;
       stack(a-k*.242,b+.101,.781,n,(theme+1)%3,.862);
     }
     if(id%3!==1){
       const tx=a+.007+wig(.028),ty=b+.167;
       box(tx,ty,.7807,.246,.089,1,ao,false,0,flat);
       box(tx,ty,.798,.206,.068,.036,pick(cases),false,0,penBody);
       box(tx,ty,.817,.186,.006,.0025,iron);
       box(tx+.069,ty-.003,.82,.021,.01,.004,edge);
     }
     const nx=a+k*(opened?.274:.221),ny=b-.058,t=1.36+wig(.118);
     box(nx,ny,.786,.132,.008,.009,id%4?ink:0x984139,false,t);
     box(nx+Math.cos(t)*.051,ny+Math.sin(t)*.051,.786,.039,.011,.011,0x486994,false,t);
     if(id%4===2)box(nx+k*.018,b-.158,.787,.038,.018,.013,cream,false,-.3);
   }
   if(!own&&(id%4===1||id%7===0)){
      const q=a+k*.238,r=b+.159,H=.153+rnd()*.061,m=pick([0x375445,0x4e7996,cream,0xbe887e,0x515963]);
      box(q,r,.7808,.104,.104,1,aoCup,false,0,flat);
      box(q,r,.783,.039,.039,.006,black,false,0,round);
      box(q,r,.786+H/2,.036,.036,H,m,false,0,round);
      box(q,r,.785+H,.037,.037,.009,iron,false,0,round);
      box(q,r,.799+H,.036,.036,.022,id%3?m:ink,false,0,round);
      box(q,r,.816+H,.028,.028,.013,m,false,0,round);
   }
   // Fabric satchels face the aisle. Point projections on the side are intentionally narrow.
   if(id%4!==0){
      const x=a+k*.361,y=b-.068;
      const dark=pick(fabrics),trim=pick(fabrics);
      if(id%3===0||id%8===5){
        // Sling organiser with stacked side pockets, like the ones on the photographed desks.
        const z=.166+rnd()*.042;
        box(x,y,z+.212,.062,.278,.424,dark,false,0,satchel);
        for(let i=0;i<4;i++){
           const xx=x+k*(.031+.014*(3-i)),zz=z+.085*i;
           book(xx+k*.011,y,zz+.103,0,(id+i)%3,.927,false,k);
           box(xx+k*.020,y,zz+.051,.022,.260,.102,dark);
           box(xx+k*.031,y,zz+.108,.011,.26,.011,trim);
        }
      }else{
        const z=.07+rnd()*.061;
        box(x,y,z+.202,.153,.292,.415,dark,false,0,satchel);
        box(x+k*.074,y,z+.16,.075,.25,.229,trim,false,0,pouch);
        box(x+k*.106,y,z+.217,.009,.22,.007,black);
        box(x+k*.114,y,z+.175,.008,.068,.033,edge);
        box(x+k*.118,y,z+.175,.004,.049,.012,iron);
        for(let t of [-1,1])box(x,y+.099*t,z+.343,.054,.047,.143,dark,false,0,pouch);
        box(x,y,z+.418,.053,.182,.024,dark);
        if(id%4===3){
           box(x,y-.137,z+.104,.087,.079,.174,dark,false,0,pouch);
           box(x,y-.143,z+.192,.028,.028,.121,pick(cases),false,0,round);
           box(x,y-.143,z+.26,.024,.024,.016,edge,false,0,round);
        }
      }
      box(a+k*.341,b+.008,.568,.021,.016,.392,black);
      box(a+k*.353,b+.008,.629,.012,.029,.033,iron);
      box(a+k*.35,b+.008,.63,.014,.019,.015,black);
      box(a+k*.315,b+.008,.740,.067,.016,.018,black);
      contact(x,y,.385,.558);
   }
 }
 let id=0;
 for(let row=0;row<7;row++)for(let group=0;group<4;group++){
   const b=3.45-row*1.21,c=-3.30+group*2.2;
   for(let side of [-1,1])desk(c+.35*side,b,side,row,group,++id);
 }
 // The same three editions sit on the lectern; the side table holds a stack.
 for(let j=0;j<3;j++)
    book([-.47,-.19,.105][j],5.20+[.019,-.008,.002][j],1.141,[.078,-.051,.023][j],j,1.055,true);
 stack(-1.045,5.28,.894,6,0,1.014,-.065);
 window.classmates?.({box,contact,canvasMat,s,round,unit,obs,solid,roomFinish,title});
};
