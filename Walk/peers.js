// Seated classmates: original, anonymous characters, in a single skinned-by-shader surface.
window.classmates=function({s,title,roomFinish}){
 const T=THREE,V=T.Vector3, PI=Math.PI, pos=[],cols=[],bones=[],indices=[],palette=new Map();
 let seed=438307;const rnd=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 let x0,z0,relax,phi,lean,turn,headH,osc,sk,slant,scale,tilt;
 function vertex(x,y,z,color,v=1,head=false){
   if(head){
     const sy=Math.sin(turn),cy=Math.cos(turn),sx=Math.sin(tilt),cx=Math.cos(tilt);
     let zz=y*sx+z*cx;y=headH+y*cx-z*sx;z=zz*cy-x*sy-.032;x=x*cy+zz*sy;
   }
   let w=T.MathUtils.smoothstep(y,.73,1.06);
   pos.push(x0+x*scale+slant*w,y+(scale-1)*(y-.7)*.6,z0+z-w*lean);
   if(!palette.has(color))palette.set(color,new T.Color(color));
   let c=palette.get(color);cols.push(c.r*v,c.g*v,c.b*v);
   bones.push(osc,w,head?1:0);
 }
 function stitch(a,n){
   for(let j=0;j<n;j++){const i=a+j,k=a+(j+1)%n;indices.push(i,i+n,k,k,i+n,k+n)}
 }
 // Rings go from the lower pole to the upper pole.
 function shape(rows,c,n=12,head=false,wrinkle=0){
   let base=pos.length/3;
   for(let i=0;i<rows.length;i++){
    const [x,y,z,r,l]=rows[i];
    for(let j=0;j<n;j++){
     let t=2*PI*j/n,fold=Math.cos(5*t+2*i+osc)*wrinkle;
     vertex(x+r*Math.cos(t)*(1+fold),y,z+l*Math.sin(t)*(1+fold),c,.935+fold+i/rows.length*.096,head);
    }
    if(i)stitch(base+(i-1)*n,n);
   }
 }
 function oval(a,b,d,rx,ry,rz,c,head=false,n=10,k=6){
   let rows=[];for(let i=0;i<=k;i++){let t=(i/k-.5)*PI;rows.push([a,b+ry*Math.sin(t),d,rx*Math.cos(t),rz*Math.cos(t)])}shape(rows,c,n,head);
 }
 function tube(a,b,ra,rb,c,head=false,n=8){
   let A=new V(...a),D=new V(...b).sub(A),e=D.clone().normalize(),u=new V(0,0,1);
   if(Math.abs(e.z)>.94)u.set(0,1,0);
   u.cross(e).normalize();const f=u.clone().cross(e),q=new V();let start=pos.length/3;
   for(let i=0;i<2;i++)for(let j=0;j<n;j++){
     let t=j*PI*2/n,r=i?rb:ra;q.copy(A).addScaledVector(D,i).addScaledVector(u,r*Math.cos(t)).addScaledVector(f,r*Math.sin(t));
     vertex(q.x,q.y,q.z,c,1,head)
   }
   stitch(start,n)
 }
 const ink=0x23201f,white=0xf0eee7,lemon=0xf6c539;
 let count=0;
 for(let j=0;j<7;j++)for(let g=0;g<4;g++)for(let kk of [-1,1]){
   if((j===3||j===2)&&g===2&&kk===-1)continue; // X reserves this desk for the player.
   if(rnd()<.14)continue;
   x0=(g-1.5)*2.2+kk*.35;z0=-(3.45-j*1.21-.51);
   relax=rnd()>.63;scale=.92+rnd()*.16;lean=relax?.114:.035+rnd()*.045;slant=(rnd()-.5)*.064;
   turn=(rnd()-.5)*.65+x0*.071;tilt=relax?-.53:-.014-rnd()*.19;osc=rnd()*6.28;
   const pony=rnd()>.49,glasses=rnd()>.62;
   const shirt=[0x1f4039,0x253c31,0x243f39,0x223b30,0x334c3e,0x274637,0x1d3b30,0x223934][~~(rnd()*8)],pants=0x1d362e;
   const hair=[0x2c2827,0x292525,0x232327,0x272525,0x39312e,0x252425][~~(rnd()*6)];
   sk=[0xd4a385,0xc78d68,0xe2b194,0xd7a080][~~(rnd()*4)];
   headH=1.236+(rnd()-.5)*.06-(relax?.057:0);
   shape([[0,.46,0,.1,.071],[0,.495,.01,.16,.117],[0,.58,.01,.167,.132],[0,.632,0,.158,.128],[0,.69,0,.171,.143],[0,.765,0,.159,.134],[0,.86,0,.161,.137],[0,.96,0,.184,.131],[0,1.006,0,.187,.117],[0,1.038,0,.146,.102],[0,1.076,0,.072,.076],[0,1.078,0,.001,.001]],shirt,16,false,.049);
   shape([[0,1.02,0,.105,.115],[0,1.061,0,.086,.105],[0,1.095,0,.1,.111],[0,1.101,0,.062,.063]],shirt);
   for(let j=0;j<4;j++)tube([-.048+.022*j,1.001,.126],[-.022+.022*j,1.031,.112],.005,.005,0xd2d9d7,false,5);
   tube([0,1.045,0],[0,headH-.037,-.037],.064,.054,sk);
   shape([[0,-.116,-.065,.024,.025],[0,-.094,-.034,.061,.068],[0,-.053,-.018,.081,.093],[0,.016,0,.088,.107],[0,.073,0,.082,.099],[0,.111,0,.057,.063],[0,.12,0,.003,.003]],sk,14,true);
   const style=(osc*83)%1;
   oval(0,.029,.027,.098+style*.006,.119,.103+style*.011,hair,true,14,8);
   oval(0,-.026,.067,.081,.067,.052,hair,true,12,6);
   if(!pony&&style>.33){
     for(let t=0;t<9;t++){
       const a=(t-4)*.34;
       oval(.081*Math.sin(a),.029+.022*Math.sin(t*2.7),.028+.08*Math.cos(a),.027,.047+.012*Math.sin(4.15*t),.032,t%2?hair:0x2b2826,true,7,5)
     }
   }
   oval(.007,.087,-.032,.099,.066,.096,hair,true,13);
   for(let k=-3;k<=3;k++){
     const a=k*.023;oval(a,.068+Math.abs(k)*.003,-.083+.0039*k*k,.029,.041+rnd()*.024,.034,hair,true,7,5)
   }
   if(pony){
     oval(0,.008,.091,.083,.114,.064,hair,true);
     oval(0,0,.143,.041,.044,.042,0x393032,true);
     if(style<.28){
       oval(.01,.077,.137,.068,.071,.064,hair,true,11);
       oval(.015,.12,.15,.046,.032,.036,0x302729,true,8)
     }else shape([[.025,-.13-.146*style,.173,.01,.027],[.018,-.155,.151,.048,.048],[0,-.086,.158,.048,.056],[0,-.033,.169,.037,.041],[0,.01,.157,.021,.025]],hair,10,true,.108)
   }
   for(let k of [-1,1]){
     oval(k*.085,-.019,-.005,.016,.026,.018,sk,true,7,5);
     oval(k*.077,.042,.018,.021,.059,.067,hair,true,8,5);
     oval(k*.036,-.007,-.099,.012,.004,.004,ink,true,6,4);
     tube([k*.019,.014,-.105],[k*.054,.014,-.088],.0039,.0022,hair,true,5);
     if(glasses){
       tube([0,-.002,-.116],[k*.069,.004,-.096],.0026,.0026,ink,true,5);
       tube([k*.069,.004,-.096],[k*.094,.0,.001],.002,.002,ink,true,5)
     }
     tube([k*.081,.541,-.06],[k*.101,.501,-.353],.094,.072,pants);
     tube([k*.101,.508,-.349],[k*.116,.088,-.393],.077,.054,pants);
     tube([k*.176,.48,-.358],[k*.17,.091,-.389],.011,.008,white);
     oval(k*.113,.068,-.442,.058,.052,.124,rnd()>.4?0x383632:0xc2c4bb);
     const reach=k===1?.509:.478, elbow=[k*.209,.824,-.255],wrist=[k*(k===1?.074:.123),.818,-reach];
     tube([k*.165,.979,.002],elbow,.081,.065,white);
     oval(k*.174,.98,0,.079,.069,.08,white);
     oval(...elbow,.066,.062,.068,white);
     tube(elbow,wrist,.063,.046,white);
     tube([k*.21,1.036,.025],[k*.274,.838,-.25],.008,.008,lemon);
     tube([k*.192,1.034,.033],[k*.263,.828,-.231],.005,.005,lemon);
     tube([k*.156,1.017,.086],[k*.165,.915,.018],.015,.012,shirt);
     tube([k*.013,1.067,-.086],[k*.016,.679,-.136],.004,.005,0x859089);
     tube([k*.082,1.047,-.086],[k*.163,1.0,-.071],.007,.009,lemon);
     tube([k*.267,.843,-.253],[wrist[0]+k*.02,.854,-reach],.007,.006,lemon);
     tube([wrist[0]+k*.013,.818,-reach+.032],wrist,.047,.045,shirt);
     oval(wrist[0]-k*.011,.812,-reach-.047,.037,.026,.061,sk);
     if(k===1)tube([.039,.787,-reach-.091],[.098,.918,-reach-.015],.0046,.0045,ink,false,5)
   }
   oval(0,-.033,-.104,.011,.023,.019,sk,true,7,5);
   tube([-.019,-.074,-.107],[.019,-.074,-.107],.002,.002,0x895347,true,6);
   count++
 }
 const geo=new T.BufferGeometry();
 for(const [key,a]of Object.entries({position:pos,color:cols,motion:bones}))geo.setAttribute(key,new T.Float32BufferAttribute(a,3));
 geo.setIndex(indices);geo.computeVertexNormals();geo.computeBoundingSphere();
 const shader=roomFinish(new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}));
 const f=shader.onBeforeCompile,timer={value:0};
 shader.onBeforeCompile=function(sh){
   f(sh);sh.uniforms.studyTime=timer;
   sh.fragmentShader=sh.fragmentShader.replace('outgoingLight*=shade;',[
      'if(vColor.r<.06 && vColor.g<.053 && P.y>1.044){',
      'float sheen=pow(1.-max(dot(normal,normalize(vViewPosition)),.0),2.);',
      'outgoingLight+=vec3(.012,.01,.009)*(.45+.55*fleck(face*vec2(372.,19.)))*(.4+2.*sheen);',
      '}',
      'outgoingLight*=shade*(.907+.135*fleck(face*231.));'
   ].join('\n'));
   sh.vertexShader='attribute vec3 motion;uniform float studyTime;\n'+sh.vertexShader.replace('#include <begin_vertex>',[
     '#include <begin_vertex>',
     'float tt=studyTime*(.91+.036*motion.x)+motion.x*3.5;',
     'transformed.y+=motion.y*.005*sin(tt*1.5);',
     'transformed.x+=motion.y*.01*sin(tt*.73);',
     'transformed.z+=motion.y*.013*sin(tt*.846)+.009*motion.z*cos(tt*1.19);'
   ].join('\n'))
 };
 shader.customProgramCacheKey=()=> 'class-motion-v1';
 let group=new T.Mesh(geo,shader);group.name='同学们';group.userData.unique=true;s.add(group);
 group.visible=!title.includes('东教学楼');s.userData.classGroup=group;s.userData.breath=timer;
};
