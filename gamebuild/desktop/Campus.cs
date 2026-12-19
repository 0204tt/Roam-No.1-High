using System;
using System.Drawing;
using System.Drawing.Text;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

internal partial class Campus : Form {
    const string Home="https://campus.pdyz.invalid/";
    readonly WebView2 view=new WebView2();
    CoreWebView2 core;
    CoreWebView2Environment env;
    bool fullscreen,ending;
    FormWindowState before;
    Rectangle restore;
    Stream site;
    [DllImport("dwmapi.dll")]
    static extern int DwmSetWindowAttribute(IntPtr handle,int flag,ref int value,int size);
    static readonly Color Pine=Color.FromArgb(15,43,38);

    internal Campus(){
        Text=Program.Title;
        BackColor=Pine;
        // Read the actual badge, not the shell's cached association for this path.
        using(var badge=Program.Resource("SchoolBadge.ico"))
            Icon=new Icon(badge,SystemInformation.IconSize);
        AutoScaleMode=AutoScaleMode.None;
        StartPosition=FormStartPosition.CenterScreen;
        var work=Screen.FromPoint(Cursor.Position).WorkingArea;
        int w=Math.Min(1440,(int)Math.Min(work.Width*.90,work.Height*1.47));
        ClientSize=new Size(w,w*9/16);
        MinimumSize=new Size(700,460);
        if(Program.Test){
            ShowInTaskbar=false;
            StartPosition=FormStartPosition.Manual;
            Location=new Point(-13000,-13000);
            ClientSize=new Size(1280,720);
        } else WindowState=FormWindowState.Maximized;
        view.Dock=DockStyle.Fill;
        view.BackColor=Pine;
        view.DefaultBackgroundColor=Pine;
        view.Visible=false;
        Controls.Add(view);
    }
    protected override void OnPaint(PaintEventArgs e){
        base.OnPaint(e);
        if(view.Visible||ClientSize.Width<2)return;
        var g=e.Graphics;
        int x=ClientSize.Width/2,y=ClientSize.Height/2;
        g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
        using(var label=new Font("Microsoft YaHei UI",14,FontStyle.Regular))
        using(var font=new Font("SimSun",34,FontStyle.Bold))
        using(var ink=new SolidBrush(Color.FromArgb(249,244,222)))
        using(var gold=new SolidBrush(Color.FromArgb(247,207,136)))
        using(var align=new StringFormat{Alignment=StringAlignment.Center,LineAlignment=StringAlignment.Center}){
            g.DrawString("漫 游 一 中",font,ink,x,y-20,align);
            g.DrawString("正在准备校园",label,gold,x,y+38,align);
        }
    }
    protected override async void OnShown(EventArgs args){
        base.OnShown(args);
        int dark=1,tint=ColorTranslator.ToWin32(Pine);
        DwmSetWindowAttribute(Handle,20,ref dark,4);
        DwmSetWindowAttribute(Handle,35,ref tint,4);
        try {
            env=await CoreWebView2Environment.CreateAsync(null,Path.Combine(Program.Root,"Profile"));
            if(ending)return;
            await view.EnsureCoreWebView2Async(env);
            if(ending)return;
            core=view.CoreWebView2;
            Program.Note("WebView2 "+env.BrowserVersionString);
            view.AllowExternalDrop=false;
            var s=core.Settings;
            s.IsStatusBarEnabled=false;
            s.AreDevToolsEnabled=false;
            s.AreDefaultContextMenusEnabled=false;
            s.AreBrowserAcceleratorKeysEnabled=false;
            s.IsZoomControlEnabled=false;
            s.IsPinchZoomEnabled=false;
            s.IsSwipeNavigationEnabled=false;
            s.IsGeneralAutofillEnabled=false;
            s.IsPasswordAutosaveEnabled=false;
            s.AreHostObjectsAllowed=false;
            s.IsWebMessageEnabled=true;
            core.AddWebResourceRequestedFilter("https://*",CoreWebView2WebResourceContext.All);
            core.AddWebResourceRequestedFilter("http://*",CoreWebView2WebResourceContext.All);
            core.WebResourceRequested+=Serve;
            core.NavigationStarting+=(o,a)=>{a.Cancel=a.Uri!=Home;};
            core.NewWindowRequested+=(o,a)=>{a.Handled=true;};
            core.WebMessageReceived+=FromGame;
            core.NavigationCompleted+=async (o,a)=>{
                if(!a.IsSuccess){Fail(new Exception("加载校园失败："+a.WebErrorStatus));return;}
                view.Visible=true;
                view.Focus();
                Program.Note("Navigation OK");
                if(Program.Test)await Check();
            };
            core.ProcessFailed+=(o,a)=>{
                if(a.ProcessFailedKind==CoreWebView2ProcessFailedKind.BrowserProcessExited||
                   a.ProcessFailedKind==CoreWebView2ProcessFailedKind.RenderProcessExited)
                    Fail(new Exception("画面进程已关闭，请重新启动游戏。"));
            };
            core.Navigate(Home);
        }catch(Exception e){Fail(e);}
    }
    void Serve(object sender,CoreWebView2WebResourceRequestedEventArgs e){
        if(e.Request.Uri!=Home||e.Request.Method!="GET"||e.ResourceContext!=CoreWebView2WebResourceContext.Document){
            e.Response=env.CreateWebResourceResponse(null,404,"Not Found","Cache-Control: no-store");
            return;
        }
        site=Program.Resource("Campus.html");
        e.Response=env.CreateWebResourceResponse(site,200,"OK","Content-Type: text/html; charset=utf-8\r\nCache-Control: no-store\r\nX-Content-Type-Options: nosniff\r\nContent-Security-Policy: default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; media-src blob: data:; font-src data:; connect-src blob: data:; worker-src blob:; base-uri 'none'; frame-ancestors 'none'");
    }
    void Fail(Exception e) {
        if(ending)return;
        ending=true;
        Program.Error(e);
        BeginInvoke(new Action(Close));
    }
    void Toggle(){
        if(ending)return;
        SuspendLayout();
        if(!fullscreen){
            var display=Screen.FromControl(this).Bounds;
            before=WindowState;
            restore=before==FormWindowState.Normal?Bounds:RestoreBounds;
            WindowState=FormWindowState.Normal;
            FormBorderStyle=FormBorderStyle.None;
            Bounds=Program.Test?new Rectangle(-13000,-13000,display.Width,display.Height):display;
        } else {
            FormBorderStyle=FormBorderStyle.Sizable;
            Bounds=restore;
            WindowState=before;
        }
        fullscreen=!fullscreen;
        ResumeLayout(true);
        view.Focus();
    }
    void FromGame(object sender,CoreWebView2WebMessageReceivedEventArgs e){
        if(e.Source!=Home||ending)return;
        var msg=e.TryGetWebMessageAsString();
        // Native window changes and dialogs must run outside WebView2 callbacks.
        if(msg=="fullscreen")BeginInvoke(new Action(Toggle));
        else if(msg.StartsWith("postcard:",StringComparison.Ordinal)&&msg.Length<32000000)
           BeginInvoke(new Action(()=>SaveCard(msg)));
    }
    int saved;
    void SaveCard(string msg){
        if(ending)return;
        try{
            int split=msg.IndexOf('\n');
            if(split<10||split>155)return;
            string file=msg.Substring(9,split-9);
            if(file.IndexOfAny(Path.GetInvalidFileNameChars())>=0||!file.EndsWith(".jpg",StringComparison.OrdinalIgnoreCase))return;
            var jpg=Convert.FromBase64String(msg.Substring(split+1));
            if(jpg.Length<4||jpg[0]!=255||jpg[1]!=216||jpg[jpg.Length-2]!=255||jpg[jpg.Length-1]!=217)return;
            if(Program.Test)file=Path.Combine(Program.Root,"postcard.jpg");
            else using(var dialog=new SaveFileDialog{Title="保存校园明信片",FileName=file,
                InitialDirectory=Environment.GetFolderPath(Environment.SpecialFolder.MyPictures),
                Filter="JPEG 图片 (*.jpg)|*.jpg",DefaultExt="jpg",AddExtension=true,RestoreDirectory=true,OverwritePrompt=true}){
                dialog.FileOk+=(s,a)=>{
                    string ext=Path.GetExtension(dialog.FileName).ToLowerInvariant();
                    if(ext!=".jpg"&&ext!=".jpeg"){
                        a.Cancel=true;
                        MessageBox.Show("明信片请使用 .jpg 或 .jpeg 扩展名。","保存校园明信片");
                    }
                };
                if(dialog.ShowDialog(this)!=DialogResult.OK)return;
                file=dialog.FileName;
            }
            File.WriteAllBytes(file,jpg);
            saved++;
            core.PostWebMessageAsString("saved");
        }catch(Exception ex){
            if(Program.Test){Fail(ex);return;}
            MessageBox.Show(this,ex.Message,"保存明信片时遇到问题",MessageBoxButtons.OK,MessageBoxIcon.Warning);
        }
        finally{if(!ending)view.Focus();}
    }
    protected override void OnFormClosing(FormClosingEventArgs e){ending=true;base.OnFormClosing(e);}
    protected override void OnFormClosed(FormClosedEventArgs e) {
        view.Dispose();
        if(site!=null)site.Dispose();
        base.OnFormClosed(e);
    }
}
