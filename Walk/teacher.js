// Classroom teacher, metres, +Z faces the seats. Three colour batches, no asset requests.
window.makeTeacher=function(T){
 'use strict';
 const group=new T.Group(), {sin,cos,PI,sqrt,abs,max,min,exp}=Math, tau=2*PI, V=T.Vector3;
 const skin=0xdda583, warm=0xc68c6c, polo=0xa1b6a7, black=0x232328;
 const cache=new Map(), mat=new T.MeshLambertMaterial({vertexColors:true, side:T.DoubleSide});
 let pos=[],col=[],idx=[];
 function vertex(x,y,z,c,k=1){
   if(!cache.has(c))cache.set(c,new T.Color(c));
   const a=cache.get(c);col.push(k*a.r,k*a.g,k*a.b);
   pos.push(x,y,z);return pos.length/3-1;
 }
 function flush(name){
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
   g.setAttribute('color',new T.Float32BufferAttribute(col,3));
   g.setIndex(idx);g.computeVertexNormals();
   const mesh=new T.Mesh(g,mat); mesh.name=name; mesh.userData.unique=true;
   group.add(mesh); pos=[];col=[];idx=[];return mesh;
 }
 // Section normal is tangent along the body crossed with the ring tangent.
 function shell(m,n,fn){
   const start=pos.length/3;
   for(let i=0;i<m;i++){
     for(let j=0;j<n;j++){
       fn(i,tau*j/n,j);
       if(i===m-1)continue;
       const a=start+i*n+j,b=start+i*n+(j+1)%n;
       idx.push(a,a+n,b,b,a+n,b+n);
     }
   }
 }
 function oval(x,y,z,w,h,d,c,n=10){
   const m=Math.ceil(n*.65);
   shell(m+1,n,(i,t)=>{
     const a=PI*(i/m-.5),r=cos(a);
     vertex(x+w*r*cos(t),y+h*sin(a),z+d*r*sin(t),c,.93+.07*sin(a));
   });
 }
 // Each ring: y, width, depth, centre x/z, amplitude of folds, baked shade.
 function cloth(rows,c,n=32){
   shell(rows.length,n,(i,t)=>{
     const [y,w,d,x=0,z=0,f=0,k=1]=rows[i];
     const a=sin(t*7+y*9)+.38*cos(12*t-6*y)+.3*sin(15*t+y*4);
     vertex(x+cos(t)*(w+f*a),y+f*sin(3*t+12*y)+(c===polo?(.031*cos(t*2+.5)-.028*cos(3*t))*exp(-(((y-1.2)/.145)**2)):0),z+sin(t)*(d+f*a*.81),c,k+f*a*8);
   });
 }
 // Tapered curves. Cross-sections parallel transported along the centreline.
 function tube(path,c,n=8){
   const pts=path.map(p=>new V(p[0],p[1],p[2]));
   let u=new V(0,0,1),v=new V(),e=new V();
   shell(pts.length,n,(i,t,j)=>{
     if(!j){
       e.subVectors(pts[min(pts.length-1,i+1)],pts[max(0,i-1)]).normalize();
       if(abs(e.dot(u))>.99)u.set(0,1,0);
       u.addScaledVector(e,-e.dot(u)).normalize(); v.crossVectors(u,e);
     }
     const p=pts[i],r=path[i][3],a=r*cos(t),b=r*sin(t);
     vertex(p.x+a*u.x+b*v.x,p.y+a*u.y+b*v.y,p.z+a*u.z+b*v.z,c,path[i][4]??1);
   });
 }
 function patch(list,c,reverse=false){
   const p=list.map(a=>vertex(a[0],a[1],a[2],c,a[3]??1));
   for(let i=1;i<p.length-1;i++)idx.push(p[0],p[reverse?i+1:i],p[reverse?i:i+1]);
 }
 // Tailored black trousers. Right foot bears the weight; left half a step forward.
 for(const s of [-1,1]){
   const step=s*.053;
   cloth([[0,.05,.115,s*.131,step+.052,0,.56],[.008,.061,.142,s*.134,step+.055],
     [.024,.062,.141,s*.134,step+.055],[.029,.06,.139,s*.134,step+.053]],0x17171b);
   cloth([[.026,.061,.14,s*.134,step+.053,0,.7],[.053,.061,.135,s*.134,step+.052],
     [.065,.056,.119,s*.133,step+.04],[.085,.055,.087,s*.13,step+.017],
     [.124,.048,.066,s*.129,step,0,.54]],0x373437);
   for(let j=0;j<3;j++){
     const z=.107-.013*j,y=.077+.007*j;
     tube([[-.034+.13*s,y,step+z,.0025],[.13*s,y+.005,step+z,.0025],[.034+.13*s,y,step+z,.0025]],0x17161a,5);
   }
   cloth([
    [.068,.036,.045,s*.128,step,0,.52],[.068,.069,.081,s*.128,step,.003,.76],
    [.081,.071,.078,s*.128,step,.005],[.106,.066,.068,s*.128,step,.006,.7],
    [.133,.073,.078,s*.126,step,.006],[.165,.066,.074,s*.127,step,.002],
    [.28,.067,.079,s*.123,step*.8,.003],[.382,.065,.072,s*.117,step*.7+.008,.002],
    [.425,.068,.079,s*.114,step*.65+.015,.004,.83],[.448,.072,.082,s*.113,step*.62+.012,.003],
    [.474,.068,.079,s*.112,step*.6+.012,.003],[.56,.078,.093,s*.105,step*.4+.006,.003],
    [.71,.091,.116,s*.094,step*.2,.003],[.778,.092,.115,s*.091,0,.003,.8],
    [.82,.09,.105,s*.088,0,.002,.63],[.91,.08,.097,s*.07,0,0,.6]],black);
 }
 cloth([[.732,.049,.063],[.759,.11,.105],[.803,.171,.125],[.93,.17,.13]],black);
 flush('黑西裤 · 皮鞋');
 // Polo, with a loose hem and fabric gathered on the side against the thumb.
 cloth([
   [.822,.15,.117,0,0,0,.65],[.824,.197,.15,.003,0,.004,.85],
   [.835,.198,.15,.003,0,.004],[.84,.197,.149,.003,0,.004,.83],
   [.887,.195,.152,.001,.002,.004],[.932,.186,.143,-.002,.007,.007,.82],
   [.957,.182,.152,-.004,.009,.007],[.986,.177,.144,-.008,.012,.003,.88],
   [1.036,.177,.154,-.009,.014,.005],[1.115,.185,.149,-.012,.014,.003],
   [1.158,.188,.137,-.014,.013,.005,.73],[1.182,.193,.154,-.015,.012,.005],
   [1.202,.195,.141,-.015,.012,.004,.75],[1.222,.2,.154,-.015,.01,.003],[1.237,.201,.148,-.015,.01,.002,.88],
   [1.28,.209,.148,-.018,.01,.003],[1.349,.219,.132,-.019,.007,.003],
   [1.39,.207,.112,-.022,.004,.002],[1.416,.169,.099,-.023,.003,.002],
   [1.441,.096,.08,-.023,.002,0,.85],[1.448,.052,.051,-.023,.002,0,.62]],polo,44);
 cloth([[1.384,.079,.074,-.025,.008,0,.63],[1.451,.069,.064,-.026,.004,0,.76],
    [1.501,.067,.063,-.028,.008,0,.72],[1.56,.063,.067,-.036,.013,0,.65]],skin);
 cloth([[1.404,.07,.072,-.022,.004,0,.67],[1.437,.08,.074,-.022,.004],
    [1.467,.078,.071,-.025,.004],[1.463,.067,.063,-.025,.004,0,.73]],0x94ab99);
 for(const s of [-1,1]){
   const x=-.022;
   patch([[x+.062*s,1.46,.067],[x+.122*s,1.375,.121,.96],
          [x+.051*s,1.346,.157,.85],[x+.009*s,1.396,.13,.91],[x+.019*s,1.449,.101]],0xb1c5b3,s===1);
   tube([[x+.122*s,1.375,.121,.0015],[x+.051*s,1.346,.157,.0025],[x+.009*s,1.396,.13,.0016]],0x829a8a);
 }
 patch([[-.035,1.411,.122],[-.03,1.245,.166],[-.006,1.245,.166],[-.012,1.411,.122]],0x849886);
 patch([[-.034,1.411,.124],[-.028,1.249,.168],[-.009,1.249,.168],[-.013,1.411,.124]],polo);
 for(const [y,z] of [[1.372,.14],[1.323,.151],[1.274,.164]])oval(-.02,y,z,.005,.005,.002,0xe3eadd);
 // Bent right arm, fingers resting at the waist.
 tube([[-.189,1.351,.002,.063],[-.289,1.26,.015,.062],[-.386,1.154,.03,.048],
     [-.391,1.134,.04,.045],[-.361,1.109,.061,.046],[-.307,1.074,.081,.047],
     [-.241,1.033,.099,.032],[-.202,1.017,.104,.031]],skin,18);
 tube([[-.144,1.36,.008,.053],[-.179,1.346,.006,.082],[-.214,1.322,.007,.087],
     [-.25,1.293,.01,.086],[-.284,1.258,.015,.081,.89],[-.301,1.243,.017,.083],
     [-.311,1.238,.018,.079],[-.314,1.235,.018,.066,.6],[-.3145,1.2345,.018,.018,.6],[-.315,1.234,.018,0,.6]],polo,24);
 tube([[-.227,1.028,.103,.03],[-.201,1.013,.109,.036],[-.17,1.002,.112,.037],[-.15,1.002,.115,.027]],skin,14);
 for(let i=0;i<4;i++){
   const y=1.022-i*.014;
   tube([[-.173,y,.132,.01],[-.137+i*.005,y-.002,.139,.009],[-.106+i*.007,y-.006,.149,.007],[-.103+i*.007,y-.007,.149,0]],skin,7);
 }
 tube([[-.213,1.025,.09,.018],[-.191,1.045,.076,.014],[-.164,1.068,.072,.012],[-.162,1.07,.072,0]],skin);
 // Other hand holds a short chalk stick.
 tube([[.174,1.338,0,.068],[.218,1.185,.023,.062],[.228,1.053,.039,.045],
    [.23,1.027,.056,.044],[.235,1.014,.097,.047],[.222,.995,.173,.042],[.201,.981,.252,.029]],skin,18);
 tube([[.14,1.387,-.002,.043],[.167,1.354,0,.079],[.181,1.328,.004,.088],
   [.201,1.26,.013,.082],[.205,1.231,.017,.077,.9],[.21,1.204,.02,.078],
   [.213,1.19,.022,.079],[.214,1.189,.023,.067,.63],[.214,1.188,.023,.018,.6],[.214,1.187,.023,0,.6]],polo,24);
 tube([[.204,.981,.241,.026],[.195,.976,.275,.037],[.183,.968,.303,.035],[.172,.968,.321,.024]],skin,14);
 for(let i=0;i<4;i++){
   const y=.989-.015*i,z=.32-.009*i;
   tube([[.19,y,z-.011,.011],[.17,y,z+.012,.011],[.148,y,z+.007,.011],[.14,y,z-.001,.008],[.138,y,z-.005,0]],skin);
 }
 tube([[.189,.995,.268,.016],[.159,1.001,.286,.015],[.142,.991,.305,.012],[.14,.989,.31,.005]],skin);
 tube([[.173,.953,.304,.0055],[.11,1.042,.339,.0055],[.11,1.043,.34,0]],0xf9f5df);
 const torso=flush('灰绿翻领短袖 · 叉腰执粉笔');

 // Sectioned face, with continuous cheekbones, nose bridge, sockets and chin.
 const profile=[
   [-.12,.005,.007,.047],[-.115,.027,.033,.045],[-.106,.047,.052,.034],
   [-.088,.068,.075,.015],[-.064,.079,.086,.006],[-.035,.084,.091,.002],
   [-.011,.084,.095,.001],[.015,.085,.097,.001],[.036,.083,.098,0],
   [.059,.083,.099,0],[.085,.079,.093,-.002],[.106,.071,.084,-.006],
   [.122,.058,.067,-.009],[.134,.04,.051,-.009],[.142,.015,.023,-.009],[.143,0,0,-.009]];
 function section(y){
   let i=1;
   while(i<profile.length-1&&profile[i][0]<y)i++;
   const a=profile[i-1],b=profile[i],f=(y-a[0])/(b[0]-a[0]);
   return [a[1]+f*(b[1]-a[1]),a[2]+f*(b[2]-a[2]),a[3]+f*(b[3]-a[3])];
 }
 function form(x,y){
   const a=abs(x),m=(u,v,w,h)=>exp(-(((a-u)/w)**2+((y-v)/h)**2));
   const cheek=m(.043,-.019,.029,.023),socket=m(.034,.009,.024,.013);
   const nose=m(0,-.012,.011,.033),tip=m(0,-.028,.013,.013),wing=m(.012,-.033,.007,.008);
   const lip=m(0,-.058,.033,.02),jaw=m(0,-.092,.026,.018);
   const z=.010*cheek-.008*socket+.006*m(.032,.031,.032,.013)
          +.016*nose+.015*tip+.013*wing+.007*lip+.005*jaw
          +.0026*m(.032,-.006,.024,.005)-.002*m(.023+max(0,-.035-y)*.28,-.054,.0035,.024);
   const k=1-.2*socket-.23*m(0,-.039,.018,.004)-.17*m(.032,-.011,.022,.005)
     -.21*m(.023+max(0,-.035-y)*.28,-.054,.0045,.026)-.08*m(0,-.074,.022,.005)-.1*max(0,-y*8);
   return [z,k];
 }
 function face(x,y){
   const [w,d,z]=section(y);
   return z+d*sqrt(max(0,1-(x/w)**2))+form(x,y)[0];
 }
 shell(72,80,(i,t)=>{
   const y=-.12+.263*i/71,[w,d,z]=section(y),x=w*cos(t),front=sin(t);
   const [shape,shade]=front>0?form(x,y):[0,.92];
   vertex(x,y,z+d*front+shape,skin,shade);
 });
 function line(points,c,n=6){
   tube(points.map(([x,y,r,z=.001])=>[x,y,face(x,y)+z,r]),c,n);
 }
 for(const s of [-1,1]){
   oval(s*.085,-.009,-.002,.013,.032,.019,skin,14);
   oval(s*.088,-.008,.008,.008,.021,.009,warm);
   oval(s*.084,-.026,.013,.008,.012,.006,skin);
   // Curving almond-shaped eyes, lids, brow and short under-eye fold.
   const upper=[],lower=[],brow=[],crease=[],bag=[];
   for(let i=0;i<=14;i++){
     const f=i/14,x=s*(.017+.032*f),y=.006+.002*f,a=sin(PI*f);
     upper.push([x,y+.0052*a,.0005+.00085*a,.0025]);
     lower.push([x,y-.0039*a,.00045+.00035*a,.0025]);
     crease.push([x,y+.0092*a+.0009,.0005*a,.0017]);
     bag.push([x,y-.009*a-.003,.00063*a,.001]);
     brow.push([s*(.012+.05*f),.026+.007*a-.002*f,.0027*sqrt(1-f)+.0003,.0008]);
     if(i===14)continue;
     const q=(i+1)/14,r=s*(.017+.032*q),b=sin(PI*q),l=.006+.002*q;
     const point=(u,v)=>[u,v,face(u,v)+.002];
     patch([point(x,y-.004*a),point(r,l-.004*b),point(r,l+.005*b),point(x,y+.005*a)],0xceb8a4,s<0);
   }
   line(upper,0x49312a);line(lower,0x976853);line(crease,0x996c55);line(bag,0xc88d6e);line(brow,0x5b463c);
   const x=s*.032,y=.007,z=face(x,y)+.0028;
   oval(x,y,z,.0052,.00475,.0027,0x30221f,12);
   oval(x-.0013,y+.0012,z+.0026,.001,.0008,.00049,0xe5ddcf,7);
   oval(s*.0108,-.036,face(s*.0108,-.036)-.0017,.0044,.0026,.0024,0x905943);
 }
 const mouth=[],bottom=[],top=[];
 for(let i=0;i<=18;i++){
   const x=.05*(i/18-.5),a=sin(PI*i/18),y=-.063+.003*a-.001*cos(PI*x/.012)*a;
   mouth.push([x,y,.00035+.0008*a,.0035]);
   top.push([x,y+.0014,.0025*a,.0012]);bottom.push([x,y-.00255,.00325*a,.0012]);
 }
 line(top,0xb46c5c);line(bottom,0xc37b6c);line(mouth,0x7d473d);
 // Close-cropped dark hair: high hairline, muted temples and trimmed sideburns.
 shell(17,80,(i,t,j)=>{
   const f=i/16,front=sin(t);
   const edge=front<0?-.003+.054*front:.001+.08*min(1,front*1.62)-.01*exp(-(((front-.5)/.14)**2));
   const y=edge+( .143-edge )*f,[w,d,z]=section(y),r=1.047+.015*sin(j*9+f);
   const k=.8+.21*sin(7*j+3*f)+.12*cos(11*j-4*f)+.45*(1-f)*abs(cos(t));
   vertex(w*cos(t)*r,y+.008*f,z+d*front*r,0x272527,k);
 });
 const head=flush('教师 · 短发');
 group.name='讲台教师';
 group.userData.update=function(t=0){
   const rise=sin(2.12*t)*.0024;
   torso.scale.y=1+rise;torso.position.y=-.83*rise;
   head.position.set(-.062,1.589+rise,.024);
   head.rotation.set(.093+.022*sin(1.41*t),-.17+.142*sin(.64*t),.318+.017*sin(.82*t),'YXZ');
 };
 group.userData.update();
 return group;
};
