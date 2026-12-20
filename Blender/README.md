# 漫游一中 · Blender 工程

**修改校园，请从 `Pingdu_Walk_v7.blend` 开始；只想研究一间教室，请打开 `一中教室.blend`。** 两者是独立场景，教室并不藏在校园工程的某个集合里。

| 仓库中的工程 | 内容 | 单独下载（已内嵌贴图） |
| --- | --- | --- |
| [Pingdu_Walk_v7.blend](Pingdu_Walk_v7.blend) | v1.0.0 采用的校园外景，9,005 个对象 | [最新校园 V7](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Pingdu_Walk_v7.blend) |
| [一中教室.blend](一中教室.blend) | 独立的教室建模快照，112 个对象、29 张图像 | [教室](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Pingdu_Classroom.blend) |
| [Pingdu_Campus.blend](Pingdu_Campus.blend) | 最初的外景重建、28 个静帧机位和 16 秒航拍 | [外景与动画](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Pingdu_Campus.blend) |
| [Pingdu_Walk.blend](Pingdu_Walk.blend) | 漫游基础版，保留早期楼体、植被与场地供对照 | [基础版](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Pingdu_Walk.blend) |

## 打开与编辑

- 用 Blender 4.5 LTS 打开。已在 4.5.9 LTS 后台逐个核对场景、网格和图像。**从仓库下载时，解压整个项目并保留同级的 `assets/` 文件夹**，三份校园工程共用其中的五张纹理和 HDR 天空。只想下载一份模型时，用上表最右列。早期漫游版另有 Windows 楷体引用，其他平台可自行替换字体。
- 先另存副本。小键盘 `0` 进入相机，`F12` 渲染当前帧。查看动画时，打开外景工程，在右上角切换到「02 | 秋日航线 · 16s」，按空格播放。渲染较慢时先降低采样或输出比例。
- [src/](src/) 是搭建校园的 Python 脚本，[assets/](assets/) 含共享纹理和校名石字形。工程以米为单位，水池中心为原点，X 向东、Y 向北、Z 向上。位置和尺寸来自影像估算。
- 游戏中的教室、餐厅、人物、教材和交互还由 [Walk/](../Walk/) 中的脚本实时生成。单独保存 Blender 工程不会自动更新 HTML 或 EXE。打包游戏请看[构建说明](../docs/BUILD.md)。

## 在 Blender 中运行建模脚本

在 **本目录** 打开 PowerShell，将第一行改为本机 Blender 的路径。以下示例新建一个模型副本，不会替换上面的四个文件。

```powershell
$bl = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
& $bl -b --factory-startup --python-exit-code 1 -P src/build.py -- all none 2560 40 Check_ Rebuild
```

重新生成中文题字时需要系统楷体。校名轮廓已保存在 `assets/stone.json`，不必再次提取照片。常用入口：`core.py` 管几何与材质，`north.py` 和 `south.py` 管建筑，`sports.py` 管运动区，`flora.py` 管植被，`director.py` 管镜头与光照。

## 外景与视频

- 下载整个项目后，打开 [index.html](index.html) 浏览四组线框对照、校园导览和 [28 个定稿机位](renders/)。也可直接看 [16 秒航拍](Pingdu.mp4)。
- [外景重建说明](外景重建.md) · [影像对位记录](comparison.md) · [初版外景检查记录](audit.json)。
- [建模手记](making/README.md) 保留最初的片名《秋在一中》，记录游戏定名前的外景制作阶段。

## 纹理来源

天空及地表来自 Poly Haven（CC0）：[Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)、[Asphalt 02](https://polyhaven.com/a/asphalt_02)、[Brown Mud Leaves 01](https://polyhaven.com/a/brown_mud_leaves_01)、[Aerial Grass Rock](https://polyhaven.com/a/aerial_grass_rock)、[Concrete Wall 004](https://polyhaven.com/a/concrete_wall_004)、[Concrete Floor 02](https://polyhaven.com/a/concrete_floor_02)。
