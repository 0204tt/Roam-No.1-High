/* Body / camera share the same foot position; no second player collider. */
window.createCampusRig=function(app,nav,p){
 'use strict';
 const T=THREE, camera=app.camera,S=CampusSound,{sin,cos,atan2,min,max,exp,PI}=Math;
 const model=makeStudent(),body=model.root,root=new T.Group();
 root.add(body);root.name='玩家 · 课间';body.traverse(o=>o.layers.enable(3));
 const image=document.createElement('canvas');image.width=image.height=96;
 let ctx=image.getContext('2d'),g=ctx.createRadialGradient(48,48,0,48,48,48);
 g.addColorStop(0,'#10111cf2');g.addColorStop(.32,'#120f1791');g.addColorStop(1,'#11131d00');
 ctx.fillStyle=g;ctx.fillRect(0,0,96,96);
 const mat=new T.MeshBasicMaterial({map:new T.CanvasTexture(image),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1});
 const shadow=new T.Mesh(new T.PlaneGeometry(1.12,1.53),mat);shadow.rotation.x=-PI/2;root.add(shadow);
 // The campus shadow atlas is cached. Project the moving student's joints onto a
 // small soft matte instead of rebaking all buildings and trees every frame.
 const shade=document.createElement('canvas');shade.width=shade.height=256;
 const ink=shade.getContext('2d'),atlas=new T.CanvasTexture(shade);
 atlas.generateMipmaps=false;atlas.minFilter=T.LinearFilter;
 const points=model.bones.map(()=>new T.Vector2());
 let refresh=0;
 function underRoof(x,y,pad=0){
    return Math.abs(x-15.577)<7.5+pad&&Math.abs(y-159.75)<3.29+pad||
       Math.abs(y-64.23)<1.95+pad&&Math.abs(x+54.9)<9.77+pad||
       Math.abs(y-76.54)<1.95+pad&&Math.abs(x+.51)<9.2+pad
 }
 function silhouette(ground,dt,room){
    if(room||underRoof(p.x,p.y)){app.castAt(null);return}
    const sun=app.sunAngle;
    const u=-sun.x/sun.y,v=-sun.z/sun.y,size=max(5.6,3.45+2.6*max(Math.abs(u),Math.abs(v)));
    const ox=u*(.81+rise),oz=v*(.81+rise);
    const c=cos(direction),s=sin(direction);
    app.castAt(atlas,p.x+ox,-p.y+oz,ground,size);
    refresh+=dt;
    if(dt&&refresh<.032)return;
    refresh=0;
    root.updateMatrixWorld(true);
    for(const b of model.bones){
       let m=b.matrixWorld.elements,h=m[13]-ground;
       points[b.i].set(m[12]-p.x+h*u-ox,m[14]+p.y+h*v-oz)
    }
    ink.setTransform(256/size,0,0,256/size,128,128);
    ink.clearRect(-size/2,-size/2,size,size);ink.strokeStyle='#19192b';
    ink.lineCap=ink.lineJoin='round';ink.shadowColor='#1a1c30';ink.shadowBlur=3+rise*6;
    function stroke(a,b,width){
       ink.beginPath();ink.moveTo(points[a].x,points[a].y);
       ink.lineTo(points[b].x,points[b].y);ink.lineWidth=width;ink.stroke()
    }
    stroke(0,2,.41);stroke(2,3,.25);
    const neck=points[3];ink.fillStyle=ink.strokeStyle;ink.beginPath();ink.arc(neck.x+.119*u,neck.y+.119*v,.135,0,2*PI);ink.fill();
    for(const l of model.limbs){
      stroke(l.arm.i,l.elbow.i,.15);stroke(l.elbow.i,l.hand.i,.132);stroke(l.hand.i,l.grip.i,.087);
      stroke(l.hip.i,l.knee.i,.167);stroke(l.knee.i,l.foot.i,.135);
      const q=points[l.foot.i];ink.lineWidth=.114;ink.beginPath();ink.moveTo(q.x,q.y);ink.lineTo(q.x-.15*s,q.y-.15*c);ink.stroke()
    }
    atlas.needsUpdate=true
 }
 const line=new T.BufferGeometry(),coords=new Float32Array(3*25);
 line.setAttribute('position',new T.BufferAttribute(coords,3));
 const wire=new T.Line(line,new T.LineBasicMaterial({color:0x525358}));wire.frustumCulled=false;app.scene.add(wire);wire.visible=false;
 const rows=[[103.846,150,243.654],[52.308,95.769,258.077],[102.308,147.308,283.462],[114.231,163.462,322.5],[51.154,93.846,322.308]];
 let rise=0,vy=0,air=false,landing=0,arm=-1,direction=0,call=null,callTime=0;
 function byPhone(){
   if(p.y<236||p.x<46)return null;
   let near=null,best=2.24;
   for(let [l,r,c]of rows)for(let sign of [-1,1]){
     const x=sign>0?r:l,dx=sign*(p.x-x);
     if(dx<.2||dx>2.24)continue;
     const y=c+1.24*max(-3,min(3,Math.round((p.y-c)/1.24))),d=Math.hypot(y-p.y,dx);
     if(d<best){near={x,y,sign};best=d}
   }
   return near
 }
 function hang(){
   if(!call)return;
   call=null;callTime=0;wire.visible=false;app.hook(null);S.play('click');arm=-1
 }
 function pickup(){
   let q=byPhone();if(!q||air)return false;
   let x=q.x+q.sign*.851,y=q.y;
   if(!nav.free(x,y))return false;
   call=q;callTime=0;arm=-1;
   Object.assign(p,{x,y,z:nav.floor(x,y)+1.65,pitch:-.09,yaw:-q.sign*PI*.5,speed:0});
   direction=p.yaw;
   S.play('phone');return true
 }
 function clear(){
   app.castAt(null);hang();air=false;rise=vy=landing=0;arm=-1;root.visible=false;root.removeFromParent()
 }
 function jump(){
   if(air||call)return false;
   air=true;vy=4.72;landing=0;S.play('lift');return true
 }
 function pose(dt,room,third,motion,disabled){
   if(disabled){clear();return}
   if(!root.parent){(room?.scene||app.scene).add(root);direction=p.yaw}
   root.visible=true;
   if(air){
     rise+=vy*dt-8.2*dt*dt;vy-=16.4*dt;
     if(rise<=0&&vy<0){air=false;vy=rise=0;landing=.045;S.play('land')}
   }
   landing*=exp(-dt*15);
   if(call&&(callTime+=dt)>8.25)hang();
   const worldY=p.z-1.65;
   let ground=room?0:nav.floor(p.x,p.y);
   if(call){
     const {x,y,sign}=call;
     wire.visible=callTime>.105;
     app.hook(wire.visible?call:null);
     for(let i=0;i<=24;i++){
       const t=i/24;
       coords[i*3]=x+sign*(.102+.703*t);
       coords[i*3+1]=1.239+(ground+1.447-1.239)*t-.931*4*t*(1-t);
       coords[i*3+2]=-y-sign*(.04-.143*t)
     }
     line.attributes.position.needsUpdate=true
   }
   let facePlayer=third||!!call;
   // Idle lets the camera orbit all the way around the student, without spinning the feet.
   if(call)direction=-call.sign*PI*.5;
   else if(!facePlayer)direction=p.yaw;
   else if(motion!==null&&p.speed>.02){
     let turn=motion-direction;
     direction+=atan2(sin(turn),cos(turn))*(1-exp(-dt*18))
   }
   model.update(dt,p.speed,vy,air,!!call);
   root.position.set(p.x,ground,-p.y);root.rotation.y=-direction;
   body.position.y=rise-landing*.41;
   shadow.position.y=.016;mat.opacity=.55-.46*rise;
   shadow.scale.setScalar(1+.34*rise);
   silhouette(ground,dt,room);
   const pos=camera.position;
   camera.near=room?.052:p.pitch<-.8?.081:.157;
   if(facePlayer){
     // Extend a camera boom through the padded collision cells. Retraction is immediate;
     // expansion damped, including when leaving a narrow passage.
     const yaw=call?direction+1.39:p.yaw;
     let pitch=call?-.067:max(-1.37,min(.335,p.pitch-.201));
     const dx=sin(yaw),dy=cos(yaw),lift=sin(pitch),reach=cos(pitch);
     const len=call?2.25:room?2.47:3.51,offset=call?0:room?.13:.255;
     const tx=-dx*reach+dy*offset/len,ty=-dy*reach-dx*offset/len;
     const focus=worldY+(call?1.31:1.183)+rise*.66-landing*.54;
     let clearLen=len;
     const roof=room?room.ceiling-.38:underRoof(p.x,p.y,.98)?3.68:100;
     for(let r=.06;r<=len+.064;r+=.065){
       let x=p.x+tx*r,y=p.y+ty*r,h=focus-lift*r;
       if(h>roof||h<ground+.21||!(room||nav).free(x,y)){
         clearLen=max(0,r-.093);break
       }
     }
     if(!dt||arm<0||clearLen<arm)arm=clearLen;else arm+=(clearLen-arm)*(1-exp(-dt*7.3));
     if(arm>.54){
       model.firstPerson(false);
       pos.set(p.x+tx*arm,focus-lift*arm,-p.y-ty*arm);
       camera.rotation.set(pitch,-yaw,0,'YXZ');
       if(arm<1.42&&!call)pos.y+=(1.42-arm)*.56;
       if(arm<.78&&!call)root.visible=false;
       if(call){camera.fov=52;camera.lookAt(call.x+call.sign*.62,ground+.886,-call.y)}
       camera.updateProjectionMatrix();camera.updateMatrixWorld();return
     }
   }else arm=-1;
   // Eye position forward of the jacket; suppress the head geometry but not the sleeves.
   model.firstPerson(true);
   root.rotation.y=-p.yaw;
   pos.y+=rise-landing;
   let head=.114+.109*max(0,(-p.pitch-.68)/.7);
   pos.x+=head*sin(p.yaw);pos.z-=head*cos(p.yaw);
   camera.updateProjectionMatrix();camera.updateMatrixWorld()
 }
 return {pose,jump,clear,hang,pickup,byPhone,refresh(){arm=-1},get airborne(){return air},get calling(){return !!call}}
};

