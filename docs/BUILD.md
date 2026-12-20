# 从源码运行与打包

主分支根目录已包含两个离线成品：`漫游一中.exe` 和 `漫游一中.html`。解压项目后任选一个打开即可，也可在 [v1.0.0 发行页](https://github.com/0204tt/Roam-No.1-High/releases/tag/v1.0.0) 单独下载。下面的构建命令会更新根目录中对应的成品，仅修改游戏时需要运行。

## 浏览器调试

用新版 Chrome 或 Edge 直接打开 `Walk/index.html`。如需本地服务器，在项目根目录运行：

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory Walk
```

然后访问 <http://127.0.0.1:8000/>。使用 Python 3.10 或更高版本，无需安装第三方 Python 包。

## 离线单文件

在项目根目录运行 `python gamebuild/pack.py`，生成 `漫游一中.html`。脚本按入口页的顺序合并相关脚本和内嵌资源。修改了 `Walk/` 下的内容后，请先重新生成 HTML 再打包 Windows 版。

## Windows x64

在 64 位 Windows 10 / 11 上准备 .NET Framework 4.8 和 Microsoft Edge WebView2 运行时。在项目根目录用 PowerShell 执行以下命令。仅首次下载 SDK 包时需要联网。

```powershell
$dir = 'gamebuild/desktop/deps'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$version = '1.0.2903.40'
$url = "https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/$version/microsoft.web.webview2.$version.nupkg"
Invoke-WebRequest -Uri $url -OutFile "$dir/webview2.$version.nupkg"
python gamebuild/pack.py
python gamebuild/desktop/build.py
```

构建脚本核对 SDK 包的 SHA-256，再把离线网页、校徽和 WebView2 组件嵌入 `漫游一中.exe`。发行版仅将输出文件改为便于下载的英文文件名。

## 项目结构

- `Walk/index.html`：游戏界面和脚本入口。
- `Walk/walk.js`、`rig.js`、`student.js`：移动、交互、视角和校服角色。
- `Walk/stage.js`、`campus.js`、`grove.js`：校园场景、光影与植被。
- `Walk/rooms.js`、`desks.js`、`dining.js` 等：室内场景。
- `gamebuild/desktop/`：Windows 外壳、构建脚本和应用图标。
- `docs/images/`：README 使用的校徽和游戏截图。
- [Blender/](../Blender/README.md)：四个可编辑工程、共享贴图、Python 建模脚本、图集与建模手记。
- [gamebuild/](../gamebuild/README.md)：场景导出、导航烘焙、图集和角色生成、画面测试等开发工具。
- [漫游一中预览/](../漫游一中预览/)：实机截图、各版对照与开场航拍。

游戏运行使用 `Walk/` 的场景数据。改动 Blender 模型后要先重新导出相关数据，再打包游戏。开发脚本保留了制作时的版本差异；从仓库得到当前成品只需上方的打包步骤，不必重新建模。仓库不含私人参考照片、原始拍摄视频、个人存档和本机依赖缓存。

## 第三方组件

- Three.js：见 [THREE-LICENSE.txt](../Walk/THREE-LICENSE.txt)。
- 天空与地表纹理：Poly Haven（CC0），资源名称见 [pack.py](../gamebuild/pack.py)。
- Windows 版使用 Microsoft Edge WebView2，组件附带的许可与声明由构建脚本嵌入程序。
