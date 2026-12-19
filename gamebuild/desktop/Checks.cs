using System;
using System.Diagnostics;
using System.IO;
using System.Threading.Tasks;
using Microsoft.Web.WebView2.Core;

// Optional offline release diagnostics. No player data is read or altered:
// --self-test uses its own profile under the test working directory.
internal partial class Campus {
    Task<string> JS(string expr){return core.ExecuteScriptAsync(expr);}
    async Task Expect(string expr,string label,int seconds){
        var timer=Stopwatch.StartNew();
        while(timer.Elapsed.TotalSeconds<seconds){
            if(await JS("Boolean("+expr+")")=="true"){Program.Note("OK "+label);return;}
            string err=await JS("document.getElementById('failure')?.textContent||''");
            if(err.Length>2)throw new Exception(err);
            await Task.Delay(180);
        }
        throw new TimeoutException(label+" : "+await JS("[document.body.dataset.mode,document.getElementById('statusLabel')?.textContent,document.getElementById('failure')?.textContent]"));
    }
    async Task Snap(string name){
        using(var f=File.Create(Path.Combine(Program.Root,name+".jpg")))await core.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Jpeg,f);
    }
    async Task Check(){
        try{
            using(var badge=Icon.ToBitmap()){
                badge.Save(Path.Combine(Program.Root,"window-icon.png"),System.Drawing.Imaging.ImageFormat.Png);
                Program.Note("Window icon: "+badge.Width+"x"+badge.Height);
            }
            await Expect("document.body.dataset.mode==='home'","campus loaded",65);
            await Task.Delay(360);
            await Snap("home");
            bool repeat=await JS("localStorage.getItem('pdyz.walk.sense')==='1.75'")=="true";
            Program.Note("Stored sensitivity at launch: "+await JS("localStorage.getItem('pdyz.walk.sense')"));
            await JS("document.getElementById('begin').click()");
            await Expect("document.body.dataset.mode==='fly' && document.getElementById('arrival').currentTime>.6","in-game flight movie",8);
            if(repeat)await JS("document.getElementById('skip').click()");
            else {await Task.Delay(3000);await Snap("flight");}
            await Expect("document.body.dataset.mode==='walk'","arrived",17);
            await Task.Delay(400);
            await Snap("gate");
            await JS("document.getElementById('wide').click()");
            await Task.Delay(540);
            if(!fullscreen)throw new Exception("fullscreen not entered");
            await JS("document.dispatchEvent(new KeyboardEvent('keydown',{code:'F11',bubbles:true}))");
            await Task.Delay(650);
            if(fullscreen)throw new Exception("fullscreen not restored");
            Program.Note("OK window/fullscreen");
            await JS("document.getElementById('help').click()");
            await Expect("document.getElementById('sens')","controls",4);
            if(repeat)await Expect("document.getElementById('sens').value==='175'","restored sensitivity",4);
            await JS("(()=>{const s=document.getElementById('sens');s.value=175;s.dispatchEvent(new Event('input'));window.dispatchEvent(new KeyboardEvent('keydown',{code:'Escape',bubbles:true}));})()");
            await Expect("localStorage.getItem('pdyz.walk.sense')==='1.75'&&document.body.dataset.mode==='walk'","saved sensitivity",4);
            await JS("document.getElementById('book').click()");
            await Expect("document.body.dataset.mode==='map'","map",4);
            await JS("window.dispatchEvent(new KeyboardEvent('keydown',{code:'Escape',bubbles:true}))");
            await Expect("document.body.dataset.mode==='walk'","resume",4);
            await JS("document.getElementById('camera').click()");
            await Expect("document.body.dataset.mode==='photo'","photo",5);
            await JS("document.getElementById('save').click()");
            for(int i=0;i<40&&saved==0;i++)await Task.Delay(100);
            if(saved==0)throw new Exception("Missing postcard");
            Program.Note("PASS: offline EXE, flight, gameplay, map, settings, fullscreen, native postcard.");
            await Task.Delay(500);
            Close();
        }catch(Exception e){Fail(e);}
    }
}
