// Desktop only. Keep photo contents in the game until the player chooses Save.
(()=>{
 const post = text=>window.chrome.webview.postMessage(text);
 const fs = ()=>post('fullscreen');
 document.querySelector('#wide').title='切换全屏 · F11';
 document.addEventListener('keydown',e=>{
   if(e.code==='F11'){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)fs()}
 },true);
 document.querySelector('#save').addEventListener('click',e=>{
   e.preventDefault();
   const uri=e.currentTarget.href;
   if(uri.startsWith('data:image/jpeg;base64,'))post('postcard:'+e.currentTarget.download+'\n'+uri.substring(23));
 });
 // Return focus to the game after the native Save As dialog closes.
 window.chrome.webview.addEventListener('message',e=>{
   if(e.data==='saved'){
      const link=document.querySelector('#save');
      link.textContent='已保存';
      setTimeout(()=>{link.textContent='保存到本机'},1700);
   }
 });
})();
