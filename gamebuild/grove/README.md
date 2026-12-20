# 秋林 WebGL 导出

游戏实际只用 `../../Walk/grove.js`，其余是开发文件。

## 采样与形态
- 位置、颜色与缩放从 `Pingdu_Walk.blend` 读取，9,012 棵实例，17 个原始树木网格（共用近景和背景）。X、Y 量化间距 5 厘米。
- 在约 5–22 米内改用实枝叶，滞后 2 米避免边界反复切换。树皮和主枝沿原面直接采样，按真实叶序抽取代表性叶片，针叶与阔叶分开绘制遮罩，渲染时依据高度只为树干刷白，冠层有轻风位移。
- 远景用 Cycles 从侧面及正上方渲染透明冠层，实例化两道垂直切面和一个俯视冠层，按原色着色，彼此交叉可投射实时阴影。简化远景在近距交界仍会有一定轮廓变化。
- 场景叠加少量独立的树叶翻转飘落粒子。展开完整林木需支持 DecompressionStream 的较新 Chromium。
- 变更增删树的位置：在 PDYZ 文件夹中运行以下两步，原型网格不变时无需重新渲染图集。勿重复执行已用过的 refine.py。

      blender -b --factory-startup .\Blender\Pingdu_Walk.blend -P gamebuild/grove/inspect_tree.py
      python gamebuild/grove/build.py

## 检查
- `node gamebuild/grove/shadows.cjs` 仅使用本地空场地和临时平面地面测试树木、光照、阴影与三种机位，不代表游戏最终画面。
- 使用脚本：`const wind=await window.makeGrove(scene);`，每帧 `wind(camera,elapsedSeconds,deltaSeconds)`。坐标系采用 Three.js Y 轴向上，游戏世界位置为 [Blender X, Blender Z, -Blender Y]。
