/* The storefront is photographic reference; the fit-out is a scale-consistent study.
   Coordinates use the walking system's east, north, height convention. */
window.furnishBookstore=function({T,s,x,d,H,box,contact,sign,canvasMat,lit,obs,roomFinish}){
  let seed=1467;
  function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  const oak=0xc28b59,trim=0xcf9962,walnut=0x693b28,bronze=0xb38a4e,brass=0xd5b578,shade=0x433328,
        jade=0x255146,linen=0xede2cb,red=0x922e29;
  const tube=new T.CylinderGeometry(1,1,1,24);
  function cyl(a,b,z,r,h,c){return box(a,b,z,r,r,h,c,false,0,tube)}
  function text(g,t,u,v,size,color,font='Microsoft YaHei'){
    g.textBaseline='middle';g.textAlign='center';g.fillStyle=color;
    g.font='bold '+size+'px "'+font+'",serif';g.fillText(t,u,v)
  }
  const books=['朝花夕拾','梦溪笔谈','海底两万里','东坡词','徐霞客游记','诗经'];
  const authors=['鲁迅','沈括','儒勒·凡尔纳','苏轼','徐霞客','国风 · 雅 · 颂'];
  // Paint original dust jackets: foiled titles above several layers of ink landscape.
  const jackets=books.map((name,i)=>canvasMat(320,464,(g,w,h)=>{
    const schemes=[
      ['#b34937','#f2c279','#502629'],['#105d53','#7cbe96','#163933'],
      ['#153963','#3f9fb7','#152c4e'],['#ecd3a6','#9b4c36','#432722'],
      ['#dbe3ce','#639193','#224342'],['#5b2845','#c9766b','#32152f']
    ];
    const [base,mid,ink]=schemes[i],fg=i===3||i===4?ink:'#fff0ca';
    g.fillStyle=base;g.fillRect(0,0,w,h);
    g.fillStyle=i===3||i===4?'#c95535':'#efc475';
    g.beginPath();g.arc(79+(i%2)*131,269,45,0,2*Math.PI);g.fill();
    for(let j=0;j<5;j++){
      g.fillStyle=j<2?mid:ink;g.globalAlpha=.42+.1*j;
      g.beginPath();g.moveTo(0,h);
      for(let k=0;k<=w;k+=2){
        let u=(k+31*i+59*j)*.033;
        g.lineTo(k,296+j*34+Math.sin(u)*(i===2?14:34)+Math.sin(2.9*u)*9+Math.cos(9*u)*2)
      }
      g.lineTo(w,h);g.fill()
    }
    g.globalAlpha=1;g.lineWidth=2;g.strokeStyle=fg;g.strokeRect(14,14,w-28,h-28);
    text(g,'经 典 文 库',160,57,17,fg);
    text(g,name,160,122,name.length>4?48:57,fg,'KaiTi');
    text(g,authors[i],160,191,23,fg,'SimSun');
    text(g,'阅 读 四 季',160,420,16,'#f1d89c')
  }));
  // A single instanced batch: each cloth spine has its own vertical title,
  // volume markings and jacket colour. Do not build thousands of Object3Ds.
  const titles=books.concat(['古文观止','世说新语','史记','浮生六记','呐喊','边城','唐诗三百首','论语','楚辞','西游记','红楼梦','繁星','山海经','格物笔记','星空图鉴','自然观察','中学物理','数学手册']);
  const inks=['#b54435','#e4ab49','#255a61','#e1c7a0','#36374e','#efe5cf','#7a3431','#80a3a1','#204464','#627747','#c47d53','#ece3c7'];
  const atlas=canvasMat(1152,1920,(g,w,h)=>{
    for(let i=0;i<48;i++){
      g.save();g.translate(i%12*96,Math.floor(i/12)*480);
      let j=(i*7+Math.floor(i/12)*3)%12,fg=[1,3,5,7,10,11].includes(j)?'#412e25':'#f7edce';
      g.fillStyle=inks[j];g.fillRect(0,0,96,480);
      g.fillStyle='#20170724';g.fillRect(0,0,9,480);g.fillRect(89,0,7,480);
      g.fillStyle=fg;g.fillRect(12,25,72,4);g.fillRect(12,32,72,2);
      const name=titles[i%titles.length];
      for(let k=0;k<name.length;k++)text(g,name[k],48,83+49*k,40,fg,'SimSun');
      text(g,String(1+i%8).padStart(2,'0'),48,369,26,fg,'Georgia');
      g.fillStyle='#f1e4ca';g.fillRect(0,397,96,44);
      g.fillStyle='#423b31';for(let k=0;k<12;k++)g.fillRect(17+k*5,406,k%3===0?4:2,21);
      g.restore()
    }
  });
  const spines=[],cells=[];
  const dummy=new T.Object3D();
  function bookRow(a,b,z,length,angle){
    const co=Math.cos(angle),si=Math.sin(angle);
    let u=-length/2+.012;
    const cap=length/2-.014,series=~~(rand()*48);
    while(u<cap-.028){
      let w=Math.min(cap-u,.023+rand()*.035),h=.202+.067*rand(),depth=.147+.063*rand();
      let front=.253-.025*rand(),p=front-depth/2;
      dummy.position.set(a+(u+w/2)*co+p*si,z+h/2,-b-(u+w/2)*si+p*co);
      dummy.scale.set(w,h,depth);dummy.rotation.set(0,angle,0);dummy.updateMatrix();
      spines.push(dummy.matrix.clone());
      const j=rand()<.20?series:~~(rand()*48);
      cells.push(j%12,3-Math.floor(j/12));
      u+=w+.0018+(rand()>.95?.042:0)
    }
  }
  // Six-level oak wall cases and shorter two-sided gondolas in the centre.
  function casework(a,b,r,count,width,levels,category,both=false){
    const co=Math.cos(r),si=Math.sin(r),L=count*width,ht=.262+levels*.31,depth=both?.637:.368;
    function at(u,p,z,w,l,h,m){return box(a+u*co+p*si,b+u*si-p*co,z,w,l,h,m,false,r)}
    obs.push([a,b,.225+Math.abs(co)*L/2+Math.abs(si)*depth/2,.225+Math.abs(si)*L/2+Math.abs(co)*depth/2]);
    contact(a,b,Math.abs(co)*L*1.55+1.13,Math.abs(si)*L*1.55+1.13);
    at(0,0,.072,L-.064,depth-.054,.144,shade);
    at(0,0,.191,L,depth,.127,walnut);
    at(0,0,ht/2,L-.028,.043,ht,shade);
    at(0,0,ht+.04,L+.042,depth+.048,.075,oak);
    for(let k=0;k<=count;k++)at(k*width-L/2,0,ht/2,.043,depth,ht,oak);
    for(let j=0;j<=levels;j++){
      const z=.251+.31*j;
      at(0,0,z,L-.012,depth-.01,.031,trim);
      for(let side of (both?[-1,1]:[1])){
        at(0,side*depth/2,z-.016,L,.012,.011,bronze);
        if(j===levels)continue;
        for(let k=0;k<count;k++){
          let u=(k+.5)*width-L/2,p=both?0:-.099;
          bookRow(a+u*co+p*si,b+u*si-p*co,z+.016,width-.042,r+(side<0?Math.PI:0))
        }
      }
    }
    if(both){
      // Toward the entrance: framed end panel and face-out selections.
      const front=b-L/2;
      box(a,front-.046,ht/2,.60,.052,ht-.048,jade);
      box(a,front-.079,ht-.129,.55,.02,.145,sign(category,'#245045','#ffedcb'));
      for(let j=0;j<3;j++){
        const y=front-.12,z=ht-.612-.412*j;
        box(a,y,z,.60,.136,.031,trim);
        for(let k of [-1,1])display(a+k*.134,y,z+.016,(j*2+(k===1?1:0))%6)
      }
    }else{
      at(0,0,ht+.218,L+.029,depth+.035,.30,jade);
      at(0,depth/2+.023,ht+.363,L,.022,.023,brass);
      at(0,depth/2+.024,ht+.079,L,.019,.018,brass);
      at(0,depth/2+.026,ht+.222,1.01,.013,.245,sign(category,'#255146','#f5e6c9'));
      at(0,depth/2-.011,ht-.03,L-.102,.021,.018,lit)
    }
  }
  function display(a,b,z,id){
    box(a,b,z+.139,.186,.039,.278,linen);
    for(let t of [-1,1])box(a,b+t*.021,z+.14,.192,.005,.282,t>0?red:jackets[id]);
    box(a-.092,b,z+.14,.01,.042,.283,walnut)
  }
  function pile(a,b,z,count,id){
    for(let i=0;i<count;i++){
      const ang=(rand()-.5)*.136;
      box(a,b,z+.016+i*.039,.225,.322,.034,0xf1e8cd,false,ang);
      box(a,b,z+.036+i*.039,.23,.327,.006,jackets[id],false,ang)
    }
  }
  for(let k of [-1,1])casework(2.966*k,6.136,0,3,.94,6,k<0?'文学经典':'历史人文');
  ['学习资料','自然科学','艺术生活','语言工具'].forEach((v,i)=>casework(4.633,4.11-2.757*i,-Math.PI/2,3,.906,6,v));
  casework(-1.52,1.86,Math.PI/2,3,.91,4,'诗词散文',true);
  casework(2.61,2.05,Math.PI/2,3,.86,4,'读者推荐',true);
  casework(2.61,-2.03,Math.PI/2,3,.88,4,'本周精选',true);
  const cover=new T.BoxGeometry(),cloth=roomFinish(new T.MeshLambertMaterial({map:atlas.map}));
  cover.setAttribute('cell',new T.InstancedBufferAttribute(new Float32Array(cells),2));
  const finish=cloth.onBeforeCompile;
  cloth.onBeforeCompile=g=>{
    finish(g);
    g.vertexShader='attribute vec2 cell;\n'+g.vertexShader.replace('#include <uv_vertex>',[
      '#include <uv_vertex>',
      'vec2 inner=normal.z>.9 ? uv*.945+.0275 : vec2(.17,.75);',
      'if(abs(normal.y)>.9)inner=vec2(.097,.121);',
      'vMapUv=(cell+inner)/vec2(12.,4.);'
    ].join('\n'));
  };
  cloth.customProgramCacheKey=()=> 'bookstore-spines-1';
  let set=new T.InstancedMesh(cover,cloth,spines.length);
  spines.forEach((m,i)=>set.setMatrixAt(i,m));
  set.userData.unique=true;set.name='新华书店 · 书脊';s.add(set);

  // Red enamel wall sign over the service desk, framed by fluted oak.
  box(0,d-.26,1.421,3.08,.188,2.82,walnut,true);
  for(let i=-20;i<=20;i++)box(i*.073,d-.372,1.427,.052,.067,2.805,oak);
  box(0,d-.44,2.183,2.95,.106,1.055,bronze);
  box(0,d-.505,2.183,2.90,.047,1.012,canvasMat(1440,500,(g,w,h)=>{
    const tone=g.createLinearGradient(0,0,0,h);
    tone.addColorStop(0,'#b93332');tone.addColorStop(1,'#851d20');
    g.fillStyle=tone;g.fillRect(0,0,w,h);g.strokeStyle='#ecc88c';g.lineWidth=4;g.strokeRect(23,23,w-46,h-46);
    text(g,'新 华 书 店',720,194,222,'#ffdf9d','KaiTi');
    text(g,'X I N H U A    B O O K S T O R E',720,384,49,'#fff1cc','Georgia')
  }));
  const desk=-.48;
  box(desk,4.38,.484,2.512,.696,.964,jade,true);
  box(desk,4.38,.965,2.617,.779,.092,oak);
  box(desk,4.38,.062,2.517,.70,.119,shade);
  box(desk,4.025,.871,2.484,.009,.014,brass);
  box(desk,4.025,.139,2.484,.011,.017,brass);
  box(desk,4.011,.535,.93,.023,.244,sign('服 务 台','#255146','#fee4b3'));
  contact(desk,4.38,4.16,1.78);
  box(desk+.29,4.36,1.041,.34,.20,.06,shade);
  box(desk+.29,4.36,1.15,.052,.05,.229,shade);
  box(desk+.29,4.36,1.322,.477,.066,.293,0x333433);
  box(desk+.29,4.323,1.327,.18,.016,.037,0x59595a);
  pile(desk-.462,4.297,1.011,3,4);
  pile(desk-.783,4.32,1.011,2,2);

  // A stepped face-out table with a clear aisle at X = 1.05.
  const fa=-.693,fb=-2.081;
  contact(fa,fb,3.99,2.29);
  box(fa,fb,.341,2.405,1.322,.681,walnut,true);
  box(fa,fb,.405,2.423,1.332,.515,oak);
  box(fa,fb,.708,2.51,1.388,.094,trim);
  box(fa,fb-.676,.43,1.096,.033,.307,sign('新书上架','#962e29','#ffe4b7'));
  for(let j=0;j<2;j++){
    const z=.755+.203*j,b=fb-.145+.358*j;
    box(fa,b+.113,z+.094,2.348,.372,.188,oak);
    box(fa,b+.112,z+.196,2.403,.392,.018,trim);
    box(fa,b-.082,z+.207,2.372,.018,.039,bronze);
    for(let k=0;k<6;k++)display(fa+(k-2.5)*.37,b+.025,z+.205,(k+j*2)%6)
  }
  for(let k=0;k<6;k++)pile(fa+(k-2.5)*.37,fb-.459,.756,2+(k+2)%4,k);

  // Pendant shades over the display, kept clear of the existing ceiling battens.
  const shadeGeo=new T.CylinderGeometry(.39,1,1,28,1,true);
  function pendant(a,b,z,r){
    cyl(a,b,(z+H)/2,.009,H-z,shade);
    cyl(a,b,H-.095,.066,.042,bronze);
    cyl(a,b,z+.112,.051,.09,bronze);
    box(a,b,z,r,r,.187,jade,false,0,shadeGeo);
    cyl(a,b,z-.094,r,.018,brass);cyl(a,b,z-.105,r*.916,.009,lit)
  }
  for(let k of [-1,1])pendant(fa+.688*k,fb+.053,2.691,.217);
  for(let k of [-1,0,1])pendant(-4.31,k*2.747,2.45,.169);
  // Window bar with cushioned stools, notebooks and open volumes.
  const wa=-4.172;
  box(wa,0,.808,.777,7.81,.077,oak,true);
  box(wa,0,.708,.689,7.72,.12,walnut);
  for(let y of [-3.752,-1.43,1.43,3.752])box(wa,y,.38,.653,.071,.76,oak);
  for(let k=-2;k<=2;k++){
    const a=-3.359,b=k*1.488;
    obs.push([a,b,.451,.451]);contact(a,b,.97,.838);
    cyl(a,b,.453,.235,.055,walnut);cyl(a,b,.502,.229,.065,jade);
    cyl(a,b,.19,.164,.031,bronze);
    for(let j of [-1,1])for(let u of [-1,1])cyl(a+j*.126,b+u*.126,.223,.022,.444,shade);
    if(k===0||k===-2){pile(wa,b,.847,2,k===0?2:3);continue}
    box(wa,b,.862,.26,.372,.029,0x8c3831);
    for(let t of [-1,1]){
      box(wa,b+t*.091,.884,.253,.174,.023,0xfff5db);
      for(let q=0;q<14;q++)box(wa+(q-6.5)*.014,b+t*.091,.896,.0022,q===13?.076:.124,.001,0x706e63);
    }
    box(wa+.18,b+.03,.854,.011,.142,.012,0x2c4451,false,.31)
  }
  // Matte leaf clusters on branching stems.
  const leaf=new T.SphereGeometry(1,8,5);
  function plant(a,b,h,z=0){
    cyl(a,b,z+h*.126,.154*h,h*.252,linen);
    cyl(a,b,z+h*.245,.167*h,h*.046,0xd1b693);
    cyl(a,b,z+h*.271,.137*h,h*.012,shade);
    for(let i=0;i<19;i++){
      let phi=i*2.4,dy=h*(.126+rand()*.473),rad=h*(.074+.114*rand());
      let xx=a+rad*Math.cos(phi),yy=b+rad*Math.sin(phi);
      cyl(xx,yy,z+h*.248+dy*.5,.007*h,dy,0x456032);
      const obj=box(xx,yy,z+.247*h+dy,.074*h,.018*h,.142*h,[0x35573e,0x446d4b,0x678243][i%3],false,-phi,leaf);
      obj.rotateZ((i%2?-1:1)*(.32+.72*rand()))
    }
  }
  for(let b of [-4.672,5.012]){
    plant(-4.067,b,1.465);contact(-4.067,b,1.11,1.073);obs.push([-4.067,b,.438,.438])
  }
  plant(desk+.952,4.323,.51,1.011);
  plant(wa,-3.586,.606,.847)
};
