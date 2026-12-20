"""Inline the silent first-party 60p take. No network, codec, or companion files required."""
from pathlib import Path
from base64 import b64encode
here=Path(__file__).resolve().parent
video=b64encode((here.parents[1]/'漫游一中预览'/'57-南门开场航拍.mp4').read_bytes()).decode('ascii')
loader="""// 1600 x 900, 60 Hz, rendered by gamebuild/v7/record.cjs from the campus scene.
(()=>{
 const player=document.getElementById('arrival');
 if(!player.canPlayType('video/mp4; codecs="avc1.64002A"'))return;
 try{
   const data="@BASE64@";
   const chunks=[];
   for(let k=0;k<data.length;k+=262144){
     const src=data.slice(k,k+262144);
     if(Uint8Array.fromBase64)chunks.push(Uint8Array.fromBase64(src));
     else{
       const raw=atob(src),piece=new Uint8Array(raw.length);
       for(let j=0;j<raw.length;j++)piece[j]=raw.charCodeAt(j);
       chunks.push(piece);
     }
   }
   player.muted=true;
   player.src=URL.createObjectURL(new Blob(chunks,{type:'video/mp4'}))
 }catch(e){console.warn('使用实时校园镜头',e)}
})();
"""
(here.parents[1]/'Walk'/'take.js').write_text(loader.replace('@BASE64@',video),encoding='utf-8')
