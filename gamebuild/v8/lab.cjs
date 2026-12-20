const fs=require('fs');process.chdir(__dirname);
for(let file of ['walk','stage','rig']){
 let s=fs.readFileSync('../../Walk/'+file+'.js','utf8').replaceAll('\r\n','\n');
 if(file==='walk'&&process.argv[2]?.includes('low'))s=s.replace('app.pace(level,mix)','app.pace(4,mix)');
 if(file==='stage'&&process.argv[2]?.includes('lean'))s=s.replace('if(quiet||quick)','if(quiet||quick||true)').replace('540000:1680000','456000:456000');
 if(file==='stage'&&process.argv[2]?.includes('mid'))s=s.replace('540000:1680000','540000:1152000');
 if(file==='stage'&&process.argv[2]?.includes('fast'))s=s.replace('   vec3 p=camPoint(u);', `   if(motion>.999 && warmth<.025){
       vec2 dv=u-.5;
       c=max((c-.185)*1.053+.185,0.);
       c=mix(c,vec3(dot(c,vec3(.2126,.7152,.0722))),.041);
       gl_FragColor=vec4(c*(1.-.23*dot(dv,dv)),1.);
       #include <colorspace_fragment>
       return;
   }
   vec3 p=camPoint(u);`);
 if(file==='walk'&&process.argv[2]?.includes('interior'))s=s.replace("['walk','race','seat'].includes(state)||fadeBusy||eco","['walk','race','seat','room'].includes(state)||fadeBusy||eco");
 if(file==='stage'&&process.argv[2]?.includes('interior'))s=s.replace('world===scene&&!still','!still').replace('pixelLimit/(w*h)','(world===scene?pixelLimit:Math.max(765000,pixelLimit))/(w*h)');
 if(file==='walk')s=s.replace("   tuneFrame(real);","   tuneFrame(real);renderer.info.autoReset=false;renderer.info.reset();").replace("   requestAnimationFrame(loop)\n }","   window.obs=[level,+mix.toFixed(2),Math.round(player.yaw*180/Math.PI),Math.round(renderer.info.render.triangles/1000),renderer.info.render.calls,Math.round(player.speed*10),window.blobTime];requestAnimationFrame(loop)\n }")
 if(file==='stage'&&process.argv[2]?.includes('still'))s=s.replace('mirrors[j].visible=!quiet','mirrors[j].visible=false&&!quiet')
 if(file==='rig')s=s.replace("   silhouette(ground,dt,room);","   window.blobTime=0;"+(process.argv[2]?.includes('flat')?"":"silhouette(ground,dt,room);")).replace("    atlas.needsUpdate=true","    window.blobTime=1;atlas.needsUpdate=true")
 fs.writeFileSync(file+'.js',s);
}
const index=fs.readFileSync('../../Walk/index.html','utf8').replace(/<script src="(.*?)\.js"/g,(_,k)=>'<script src="'+(['walk','stage','rig'].includes(k)?'':'../../Walk/')+k+'.js"')
fs.writeFileSync('lab.html',index);
