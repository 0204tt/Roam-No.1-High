from pathlib import Path
p=Path(__file__).resolve().parent/'people.template.js'
t=p.read_text(encoding='utf-8-sig')
t=t.replace('  let jobs=[],ready=false,start;',"""  let jobs=[],ready=false,start;
  const T=window.THREE,world=sceneMeshes.find(o=>o.parent&&o.userData.grp==='60')?.parent;
  // The campus uses cached sun shadows. A moving foot should not leave its silhouette behind.
  const k=48,texels=new Uint8Array(k*k*4);
  for(let j=0;j<k*k;j++){
    const x=(j%k+.5)*2/k-1,y=((j/k|0)+.5)*2/k-1;
    texels[j*4]=texels[j*4+1]=texels[j*4+2]=255;
    texels[j*4+3]=Math.round(255*Math.max(0,1-x*x-y*y)**2.3);
  }
  const tex=new T.DataTexture(texels,k,k);
  tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearFilter;tex.needsUpdate=true;
  const ao=new T.InstancedMesh(new T.PlaneGeometry(1.34,.947).rotateX(-PI/2),
    new T.MeshBasicMaterial({color:0x221911,map:tex,transparent:true,opacity:.47,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-3}),100);
  ao.name='脚步 · 随行软影';ao.frustumCulled=false;ao.count=0;
  ao.instanceMatrix.setUsage(T.DynamicDrawUsage);world?.add(ao);
  const foot=new T.Matrix4();let shadowCount=0;
  const dynamicNames=new Set(META.filter(m=>m[2]||m[3]).map(m=>m[0]));
  for(let ob of sceneMeshes)if(dynamicNames.has(ob.name))ob.castShadow=false;""")
t=t.replace("const C=Math.cos(theta),S=Math.sin(theta);","""if(moving){
            foot.makeTranslation(a,y+.017,b);
            if(mode==='ride'){foot.elements[0]=1.67;foot.elements[10]=.94;}
            ao.setMatrixAt(shadowCount++,foot);
          }
          const C=Math.cos(theta),S=Math.sin(theta);""")
t=t.replace("for(let fn of jobs)fn(t-start);","shadowCount=0;\n    for(let fn of jobs)fn(t-start);\n    ao.count=shadowCount;ao.instanceMatrix.needsUpdate=true;")
p.write_text(t,encoding='utf-8')
