"""Build the Windows x64 single-file release. Run after gamebuild/pack.py."""
from pathlib import Path
import hashlib, os, subprocess, zipfile
here=Path(__file__).resolve().parent
os.chdir(here)
repo=here.parents[1]
src=repo/'漫游一中.html'
dest=repo/'漫游一中.exe'
pkg=Path('deps/webview2.1.0.2903.40.nupkg')
assert hashlib.sha256(pkg.read_bytes()).hexdigest().upper()=='EF128016DD1E51C59178C827ED5B8AA3322C57AFA8675D930F8109505542AD74'
stage=Path('build')
stage.mkdir(exist_ok=True)
csc=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
args=[str(csc),'/nologo','/optimize+','/platform:x64','/target:winexe','/codepage:65001','/win32manifest:app.manifest','/win32icon:icon/app.ico','/out:build/漫游一中.exe','/r:System.Windows.Forms.dll','/r:System.Drawing.dll']
with zipfile.ZipFile(pkg) as z:
    for path in ['lib/net462/Microsoft.Web.WebView2.Core.dll','lib/net462/Microsoft.Web.WebView2.WinForms.dll','runtimes/win-x64/native/WebView2Loader.dll','LICENSE.txt','NOTICE.txt']:
        out=stage/Path(path).name
        out.write_bytes(z.read(path))
        if path.startswith('lib/'):args.append('/r:'+str(out))
        args.append('/resource:'+str(out)+','+out.name)
html=src.read_text(encoding='utf-8-sig')
def change(a,b):
    global html
    assert html.count(a)==1,a
    html=html.replace(a,b)
# The HTML is read from the executable by WebResourceRequested, not a local server.
change("async function full(){try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{toast('可用 F11 切换浏览器全屏')}}","function full(){window.chrome.webview.postMessage('fullscreen')}")
change('请在开启硬件加速的最新版 Edge 或 Chrome 中打开。','请检查显卡驱动和 WebView2 运行时。')
change('请用开启硬件加速的最新版 Chrome 或 Edge 打开。','请检查显卡驱动和 WebView2 运行时。')
change('PINGDU &nbsp; / &nbsp; CAMPUS WALK','PINGDU &nbsp; / &nbsp; CAMPUS WALK &nbsp; 1.0')
bridge=Path('desktop.js').read_text(encoding='utf8')
change('</body>','<script>\n'+bridge+'\n</script>\n</body>')
(stage/'Campus.html').write_bytes(html.encode('utf8'))
args+=['/resource:build/Campus.html,Campus.html','/resource:icon/app.ico,SchoolBadge.ico','Program.cs','Campus.cs','Checks.cs']
subprocess.run(args,check=True)
(stage/'漫游一中.exe').replace(dest)
print(dest, dest.stat().st_size, hashlib.sha256(dest.read_bytes()).hexdigest())

