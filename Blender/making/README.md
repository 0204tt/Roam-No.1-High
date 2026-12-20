# 秋在一中 · 山东省平度第一中学三维建模手记

[1080p 高清版](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Pingdu_MakingOf.mp4) · [720p 手机版](../Pingdu_MakingOf_720p.mp4) · [封面](cover.jpg) · [中文字幕文稿](Pingdu_MakingOf.zh.srt) · [原工程](../Pingdu_Campus.blend)

两版均为 1 分 36 秒，24 帧/秒，H.264 + AAC 立体声，内置章节标记。字幕已经合成到画面中，播放时无需再加载 SRT。配乐《抬头，树梢是金色的》采用本地合成的乐器音色，[音轨](music/score.wav)和[配乐脚本](music/score.py)已保留。

| 时间 | 画面与来源 |
| --- | --- |
| 00:00 | 东南角线框与成片，使用工程里的同一台 28 号相机 |
| 00:06 | 将原始卫星图与 Blender 正射图按同一比例排列，确定广场水池原点 |
| 00:15 | [校园分层重演](shots/assembly.mp4)：从原工程分出道路、运动区、湖岸和各组建筑 |
| 00:27 | [教学楼特写](classroom/class.mp4)：按实际建模脚本重组楼层、窗框、连廊和材质 |
| 00:39 | [校名石特写](stone/stone.mp4)：使用源文件里的轮廓数据重演描线、挤出、贴合 |
| 00:48 | 历次试渲中的楼群、广场、树林和水杉路布光变化 |
| 00:57 | 东湖水面材质的试渲与定稿 |
| 01:06 | 复现南门机位优化前后的参数，叠加原参考画面上的七处对应点 |
| 01:15 | 五段实际运镜的动态分镜 |
| 01:18 | [最终漫游](../Pingdu.mp4)，片尾收束 |

这是一支制作过程短片，并非操作界面的全程录屏。重演使用原场景或生成该场景的几何脚本，动画顺序为叙事编排。校准数值来自[影像对位记录](../comparison.md)，仅表示参考图上所选点的投影偏差，并非实地测量精度。片中卫星图、航拍参考截屏来自初期的建模参考资料。

## 本机重剪

先从发行页下载[制作素材包](https://github.com/0204tt/Roam-No.1-High/releases/download/v1.0.0/Roam-No.1-High-v1.0.0-Production.zip)，把其中的 `Blender/` 合并到项目同名目录。配置 FFmpeg 到 PATH（或设置 FFMPEG 环境变量），再从 Blender/ 目录修改 making/titles.py 的字幕与图形，在终端依次执行：

    python making/finish_movie.py final
    python making/finish_movie.py mobile
    python making/qc.py

前两行会分别重新输出同名高清版和手机版。核验脚本完整解码音视频并检查帧数、时长、音频与章节。若重新生成分段素材，making/edit.py 需要自行提供参考图（refs/5460.webp 与 refs/5454.png）及 NVIDIA 编码器；已提供的分段视频可跳过这一步；分层重演的脚本仅在渲染时修改内存中的场景，不会另存覆盖校园工程。
