<p align="center">
  <img src="docs/images/badge.jpg" width="136" alt="山东省平度第一中学校徽">
</p>

<h1 align="center">Roam No.1 High:平度一中模拟器</h1>

<p align="center"><strong>还原母校平度一中，带你以第一/三人称走进校园</strong></p>

<p align="center">
  <a href="https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Roam-No.1-High-v1.0.0-win-x64.exe"><strong>Windows 版（EXE）</strong></a>　·　<a href="https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Roam-No.1-High-v1.0.0.html"><strong>离线网页版（HTML）</strong></a>　·　<a href="https://github.com/0204tt/Roam-No.1-High/archive/refs/heads/main.zip">主分支整包（ZIP）</a>　·　<a href="https://github.com/0204tt/Roam-No.1-High/releases/tag/v1.0.0">v1.0.0 发行说明</a>
</p>

<p align="center"><a href="Blender/README.md">Blender 工程</a>　·　<a href="漫游一中预览/">实机截图与开场航拍</a>　·　<a href="Blender/making/README.md">建模手记</a>　·　<a href="https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Roam-No.1-High-v1.0.0-Production.zip">制作素材包（ZIP）</a></p>

![《漫游一中》开场画面：从空中俯瞰平度一中](docs/images/campus.png)

![从南门外出发，穿着校服走进校园](docs/images/south-gate.png)

## 如果再给你一个课间，你会先去哪儿？

去操场投两个球，去新华书店翻几页书，还是回教室看看自己当年坐的那个位置？

《漫游一中》是一款以山东省平度第一中学为原型的 3D 校园漫游游戏。开场时，镜头从校园上空缓缓落到南门外。从这里起，路线由你决定。

## 设计思路

做这个项目时，我最想还原的，是那种**不用看地图，也知道下一个路口该往哪儿拐**的感觉。

我先根据校园平面图和航拍画面，在 Blender 里搭出楼群、道路和操场，再对照照片，沿着学生每天走的路线一点点补细节。

校园模型通过 Three.js 在浏览器里实时渲染，Windows 版则用 WebView2 把同一套场景和交互打包成独立程序。两个版本都可以离线游玩。

## 在一中可以做什么？

- **自由漫游**：用第一人称沿着熟悉的路走一遍，或切换到第三人称，看看穿着一中校服的自己。地图上有 **56 个互动点**，可开启步行指引，也可直接前往。
- **回到教室**：走进东、中、西教学楼的 101 教室，找到座位坐下，低头看看桌上的数学和物理课本，抬头试着切换讲台上的课件。
- **逛逛校园**：从西餐厅穿到北餐厅，抽一张午餐签；去宿舍楼下拿起绿色电话，或穿过德源楼的连廊，看看竹风报告厅外墙上的金字。
- **上节体育课**：试试百米短跑、操场环跑、篮球罚球、足球点球、排球接球和羽毛球颠球。跑累了，也可以到看台上坐一会儿。
- **留张明信片**：在户外把时间调到清晨、落日或夜晚，选好角度，保存一张不带游戏界面的校园明信片。

按 `M` 打开校园地图，选一个想去的地方。想自己走过去，就点「步行指引」，跟着小地图上的金色路线走。

![校园地图与手记：在 56 个互动点中选择目的地，查看已收集的印章](docs/images/map.png)

## 怎么开始？

只想玩，下载上方的 EXE 或 HTML，任选一个即可。想连源码一起保存，点「主分支整包（ZIP）」或 **Code → Download ZIP**，解压后打开根目录里的 `漫游一中.exe` 或 `漫游一中.html`，无需重新打包。

| 版本 | 打开方式 |
| --- | --- |
| Windows 桌面版 | 在 64 位 Windows 10 / 11 上[下载 EXE](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Roam-No.1-High-v1.0.0-win-x64.exe)，双击运行。需要 .NET Framework 4.8 和 Microsoft Edge WebView2 运行时。 |
| 网页版 | [下载 HTML](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Roam-No.1-High-v1.0.0.html)，用新版 Edge 或 Chrome 打开，建议开启浏览器图形加速。 |

两个版本都不需要安装 Blender。探索进度保存在本机，桌面版和网页版各自记录。想修改游戏？参见[从源码运行与打包](https://github.com/0204tt/Roam-No.1-High/blob/main/docs/BUILD.md)。

点击 **走进校园** 观看开场航拍，或选 **直接到南门外**。站在校名石旁按 `E` 领取校园手记，再按 `W` 走进校门。

| 按键 | 操作 |
| --- | --- |
| `W A S D` / `Shift` / `空格` | 行走 / 加速 / 跳跃 |
| 鼠标 / 方向键 | 环顾四周，按 `Esc` 释放鼠标 |
| `G` | 切换第一、第三人称 |
| `E` / `M` | 与附近的物品或地点互动 / 打开校园地图 |
| `C` / `X` / `B` | 直达中教学楼 101 / 入座或起身 / 切换上课与下课 |
| `T` / `P` | 调整时间 / 拍摄明信片 |
| `H` | 打开操作指南，调整视角灵敏度和画质 |
| `R` | 回到南门外 |

## 推荐路线 · 去涌泉广场看一次落日

从 **南门** 出发，走过 **五星花坛**，到 **涌泉广场** 东侧。按 `T` 把时间调到 **17:18**，朝雕塑望过去，夕阳正好落在它旁边。再把滑块拖到 **17:42**，看看树梢和水面上的光。

![17:42，涌泉广场的夕阳映在水面上](docs/images/sunset.png)

## 工程与制作资料

**改校园看 [Pingdu_Walk_v7.blend](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Pingdu_Walk_v7.blend)，改教室看 [一中教室.blend](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Pingdu_Classroom.blend)。** 这两个直链下载的是内嵌贴图版。如果使用主分支整包，请保留 `Blender/assets/`，三份校园模型共用其中的贴图。

| 想看什么 | 从这里开始 |
| --- | --- |
| 四份可编辑工程 | [Blender 工程目录](Blender/) · [模型区别与打开方法](Blender/README.md) · [建模脚本](Blender/src/) |
| 外景是怎么做的 | [建模手记 1080p](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Pingdu_MakingOf.mp4) · [720p](Blender/Pingdu_MakingOf_720p.mp4) · [配乐、字幕与剪辑](Blender/making/) |
| 校园渲染与线框对照 | [28 张定稿](Blender/renders/) · [外景航拍](Blender/Pingdu.mp4) · 解压后打开 `Blender/index.html` 浏览离线图集 |
| 运行与修改游戏 | [操作说明](漫游一中-操作说明.txt) · [游戏源码](Walk/) · [开发工具](gamebuild/README.md) · [构建说明](docs/BUILD.md) |

主分支整包接近 1 GB。只想玩，单独下载 EXE 或 HTML 更快。需要重剪建模视频、查看 91 张试渲图或使用导航烘焙数据时，再下载[制作素材包](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Roam-No.1-High-v1.0.0-Production.zip)，解压并合并同名目录。正常游玩和打开模型都不需要这份补充包。

## 第一版还有哪些不足？

目前是 **v1.0.0**。由于可参考的照片和视频有限，部分建筑比例、室内陈设和道路细节是根据现有画面推测的，和真实校园会有出入。部分楼层和房间暂未开放，树木密集处和水面附近转动镜头时也可能出现卡顿。

后续希望补齐更多室内场景，细化建筑和人物，并在保留画面清晰度的前提下改善流畅度。

如果你也在一中读过书，欢迎在 [Issues](https://github.com/0204tt/Roam-No.1-High/issues) 里告诉我：**你站在哪儿、朝哪个方向看、记忆里那里是什么样子。** 哪怕只是一扇门的位置，也很有帮助。分享照片时，请先遮挡人脸、姓名等个人信息。

## 免责声明

本项目纯属娱乐，仅供个人学习、交流和校园纪念。作品由个人制作，并非山东省平度第一中学官方发布，也不代表学校立场。游戏中的校园布局、人物和互动情节经过艺术化处理，仅供虚拟体验，请勿作为现实导航或校务信息的依据。

校徽、教材封面及其他引用素材的相关权利归各自权利人所有。如有涉及版权或隐私的问题，请通过 [Issues](https://github.com/0204tt/Roam-No.1-High/issues) 联系我，我会及时核实处理。

---

![暮色中的校训石：永进无止](docs/images/motto.png)

<p align="center"><strong>永进无止</strong><br><em>献给每一个曾经从这扇校门走进去的人。</em></p>
