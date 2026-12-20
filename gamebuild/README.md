# 《漫游一中》制作工具

普通游玩只需要仓库根目录的 EXE 或 HTML；两种成品如何从运行源码构建，见[构建说明](../docs/BUILD.md)。这里还保留了建模、导出和画面测试用的开发工具。历次版本脚本针对当时的场景与对象名称，**不要把 v3 至 v8 全部依次运行在 V7 成品上**。修改或重新导出前请使用工作副本。

| 目录或脚本 | 用途 |
| --- | --- |
| [mesh.py](mesh.py)、[ortho.py](ortho.py)、[surfaces.py](surfaces.py) | Blender 场景网格、正射图和表面导出 |
| [classExport](classExport/) | 教室几何、贴图、导出和重建脚本 |
| [grove](grove/) / [crowd](crowd/) | 林木图集、近景树枝与人物动作 |
| [nav](nav/) | 导航、碰撞烘焙与测试。C++ 源文件为 `bake.cpp` |
| [play](play/) / [kick](kick/) | 运动区小游戏测试 |
| [v3](v3/) 至 [v7](v7/) | 各轮场景和交互修订脚本、验证工具及航拍录制 |
| [v8](v8/) | 镜头性能实验脚本，不改变本次发布的清晰版 |
| [desktop](desktop/) | Windows 程序、图标源文件和打包脚本 |

## 开发环境

- 从仓库根目录执行 `npm ci --prefix gamebuild` 安装锁定的 Node 依赖。浏览器测试默认使用 Windows 上的 Chrome；可通过环境变量 `CHROME_PATH` 指定路径。
- 使用 [Blender 4.5 LTS](../Blender/README.md) 执行依赖 bpy 的脚本。教室导出快照已包含 `model.json`、几何及纹理。需要重新生成时，在根目录执行下列命令，**会替换** `Blender/一中教室.blend`：

```powershell
blender -b --factory-startup --python-exit-code 1 -P gamebuild/classExport/blend.py -- save
```

- [开场航拍](../漫游一中预览/57-南门开场航拍.mp4) 是最终成片，`v7/take.py` 会将它嵌入 `Walk/take.js`。如要重新录制，`v7/record.cjs` 接受 `bake` 和 FFmpeg 可执行文件路径，输出的是中间片 `flight.mp4`。
- 场景涉及的教材纹理已内嵌在 `Walk/textbooks.js`。若希望自行替换，运行 `python gamebuild/v6/textbooks.py <图片目录>`，文件名见脚本。私人照片库、依赖缓存与运行日志没有随仓库分发。
- 需要导航烘焙数据、画面测试图或中间视频时，将[制作素材包](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Roam-No.1-High-v1.0.0-Production.zip)中的 `gamebuild/` 合并到本目录。

Three.js 许可见 [THREE-LICENSE.txt](../Walk/THREE-LICENSE.txt)。
