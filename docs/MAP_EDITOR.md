# 地图编辑器 / Map editor

## 中文

1. 在项目文件夹里运行 `npm run dev`，用 Chrome 或 Edge 打开 **http://127.0.0.1:5180/dev/edit.html?lang=zh**
2. 右下角小地图点一下，或用左上角"去某个地点…"，到要改的街区。
3. 改：

| 想做什么 | 怎么做 |
|---|---|
| 移动地图、缩放、转视角 | 拖空地（或 W A S D）、滚轮、右键拖动；"斜着看"按钮切换俯视和斜视 |
| 放一件东西 | 左边选种类，在地图上点。放之前按 Q / E 转方向，按 Esc 结束 |
| 花坛、草坪 | 沿边缘一个个点出形状，双击、回车或右键完成 |
| 栏杆、矮墙、矮柱、路锥 | 沿走向一个个点，同样方法完成 |
| 移动 | 直接拖。花坛和栏杆选中后可以拖蓝色方块改形状 |
| 转方向 | 选中后拖橙色圆点（按住 Shift 每次 15 度），或按 Q / E |
| 改大小、颜色、植物、树高 | 选中后在右边改 |
| 删除、复制、撤销、重做 | Delete、Ctrl+D、Ctrl+Z、Ctrl+Y |

4. 按"保存"（Ctrl+S）。"进游戏看"会先保存，再开一个游戏页面，车直接停在你正在改的街上。

原地图上的花坛、树、路灯、长椅也能移动、修改、删除。乘客上车点（蓝点）只能移动。
**不能改的**：道路、地形、房子、红绿灯、加油站和车库这些地点。

改动都存在 `public/city/edits.json`，原来的地图文件不动，重新生成地图也不会丢。交给别人时提交这一个文件就行。
保存时如果提示"文件在别处被改过"，说明刚拉过代码：先刷新页面再改。

## English

1. Run `npm run dev` in the project folder and open **http://127.0.0.1:5180/dev/edit.html?lang=en** in Chrome or Edge.
2. Click the small map (bottom right) or use "Go to a place…" to get to a block.
3. Edit:

| To | Do |
|---|---|
| move, zoom, turn the view | drag the ground (or W A S D), wheel, right drag; "Tilt view" changes between from above and aslant |
| put something down | pick a kind on the left and click on the map. Q / E turn it first, Esc ends |
| draw a bed or a lawn | click round its edge; double click, Enter or right click to finish |
| draw railings, walls, bollards, cones | click along the line, finish the same way |
| move | drag it. Beds and railings that are selected can be reshaped by their blue squares |
| turn | drag the orange dot (Shift: steps of 15°), or Q / E |
| change size, colour, plants, height | select it; the settings are on the right |
| remove, copy, undo, redo | Delete, Ctrl+D, Ctrl+Z, Ctrl+Y |

4. "Save" (Ctrl+S). "Open in game" saves, then opens the game with the car in the street you are working on.

Beds, trees, lamps and benches of the original map can be moved, changed and removed too. Pick-up places (blue dots) can only be moved.
**Not editable**: roads, terrain, buildings, traffic lights, and places such as fuel stations and garages.

Everything is kept in `public/city/edits.json`. The baked map is never touched, and baking it again loses nothing. Commit that one file to hand your work on.
"The file was changed elsewhere" means it was changed under the open page (a git pull): reload before you go on.

For programmers: `src/city/edits.ts` (format, how it is laid over the city), `src/city/editor.ts` (the page), `vite.config.ts` (saving; local dev server only).
