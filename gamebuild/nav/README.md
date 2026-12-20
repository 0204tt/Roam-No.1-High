# 导航网格与西操场百米

运行时只需 Walk/nav.js 和 Walk/race.js。导航坐标与 Blender 世界一致，XY 分别向东和向北，Z 是高度，单位米；转换到 Three.js 为 (x,z,-y)。

## 更新地图

以下仅用于游戏工程开发。在 PDYZ 目录运行。提取脚本只读 Pingdu_Walk.blend，若更改建筑、树木或地形，需重烘焙。

    blender -b --factory-startup --python-exit-code 1 .\Blender\Pingdu_Walk.blend -P gamebuild/nav/extract.py
    cd gamebuild/nav
    g++ -O3 -std=c++17 bake.cpp -o bake.exe
    .\bake.exe
    python pack.py
    node test.cjs

先提取世界坐标的三角形、材料分类和树干尺寸；烘焙可站立顶面、阻挡面及高差，沿平面约 30 cm 膨胀玩家半径，剔除与南门不连通的封闭体；采样间距 12.5 cm，脚下高程量化为 2 cm，叠加平滑。运行时从 nav.js 内的 gzip 载荷恢复。不是实测或物理模拟：动态师生不参与静态碰撞，部分重复微小网格被合并，未制作完整室内和多层可行走空间。

## 百米

西侧百米线依据 src/sports.py 的 _oval 算得，起跑点在第六道中心 x=-190.71，y=342.420689，面向南。终点 y=242.420689。移动控制由主程序提供，Sprint.boost 叠加短时加速，倒计时及结算期间冻结移动。记录保存在浏览器本地存储；若存储不可用则保留会话内最佳。程序自行释放临时 UI、按键监听、几何和材质。用 node check.cjs 可以独立检查操场场景和冲刺流程，需已安装的本地 Chrome 和 gamebuild/node_modules 下的 playwright-core。
