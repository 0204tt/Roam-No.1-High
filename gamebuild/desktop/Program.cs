using System;
using System.Drawing;
using System.IO;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Windows.Forms;

[assembly: AssemblyTitle("漫游一中")]
[assembly: AssemblyDescription("漫游一中 · 山东省平度第一中学三维校园")]
[assembly: AssemblyProduct("漫游一中")]
[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.1")]
[assembly: AssemblyInformationalVersion("1.0.0")]
[assembly: ComVisible(false)]

internal static class Program {
    internal const string Title = "漫游一中";
    internal static bool Test;
    internal static string Root;
    internal static int Result=0;
    static readonly Assembly Self=typeof(Program).Assembly;
    internal static Stream Resource(string name) {
        Stream s=Self.GetManifestResourceStream(name);
        if(s==null) throw new FileNotFoundException("程序资源缺失："+name);
        return s;
    }
    static byte[] Data(string name) {
        using(Stream s=Resource(name))
        using(var mem=new MemoryStream()) { s.CopyTo(mem); return mem.ToArray(); }
    }
    static Assembly Resolve(object sender, ResolveEventArgs args) {
        string name=new AssemblyName(args.Name).Name;
        if(name!="Microsoft.Web.WebView2.Core" && name!="Microsoft.Web.WebView2.WinForms")return null;
        return Assembly.Load(Data(name+".dll"));
    }
    static string Digest(byte[] data){
        using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(data)).Replace("-","");
    }
    // Write only the Microsoft native loader and notices. The campus and both
    // managed libraries remain embedded. Keep the loader versioned, byte-for-byte.
    static void Install(string folder,string file) {
        string path=Path.Combine(folder,file);
        byte[] bytes=Data(file);
        string hash=Digest(bytes);
        if(File.Exists(path)&&new FileInfo(path).Length==bytes.Length&&Digest(File.ReadAllBytes(path))==hash)return;
        string temp=path+"."+Guid.NewGuid().ToString("N")+".tmp";
        try{
            using(var f=new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None))
                f.Write(bytes,0,bytes.Length);
            if(File.Exists(path))File.Replace(temp,path,null);else File.Move(temp,path);
        } catch(IOException) {
            if(!File.Exists(path)||Digest(File.ReadAllBytes(path))!=hash)throw;
        } finally { if(File.Exists(temp))File.Delete(temp); }
        if(Digest(File.ReadAllBytes(path))!=hash)throw new InvalidDataException("资源校验失败："+file);
    }
    internal static void Note(string message){
        if(Test)File.AppendAllText(Path.Combine(Root,"check.log"),DateTime.Now.ToString("HH:mm:ss.fff")+" "+message+Environment.NewLine,Encoding.UTF8);
    }
    internal static void Error(Exception e){
        Result=1;
        if(Test){Note("FAIL "+e);return;}
        string s=e.GetBaseException().Message;
        if(e.GetType().Name.Contains("WebView2RuntimeNotFound"))
            s="这台电脑缺少 Microsoft Edge WebView2 运行时。请安装微软官方的 WebView2 常青版运行时，再启动游戏。\n\nhttps://developer.microsoft.com/microsoft-edge/webview2/";
        MessageBox.Show("启动校园时遇到问题。\n\n"+s, Title,MessageBoxButtons.OK,MessageBoxIcon.Warning);
    }
    [STAThread]
    static int Main(string[] args) {
        Test=args.Length==1 && args[0]=="--self-test";
        try{
            Root=Test?Path.Combine(Environment.CurrentDirectory,"selftest"):
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"PingduCampus","Walk");
            string dllDir=Path.Combine(Root,"WebView2-1.0.2903.40-x64");
            Directory.CreateDirectory(dllDir);
            Note("START "+Application.ExecutablePath);
            foreach(string f in new[]{"WebView2Loader.dll","LICENSE.txt","NOTICE.txt"})Install(dllDir,f);
            AppDomain.CurrentDomain.AssemblyResolve+=Resolve;
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Start(dllDir);
        }catch(Exception e){Error(e);}
        return Result;
    }
    [MethodImpl(MethodImplOptions.NoInlining)]
    static void Start(string dllDir){
        Microsoft.Web.WebView2.Core.CoreWebView2Environment.SetLoaderDllFolderPath(dllDir);
        using(var app=new Campus()) Application.Run(app);
    }
}

