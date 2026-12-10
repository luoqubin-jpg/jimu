# 里份游艺厅

解压后双击 `index.html`。三款游戏的代码、插画和样式随包保存，浏览器运行时无需外部请求。换一套场景时，先编辑 `config.js` 中该游戏的数据，再调整 `theme.css`。测试所需的 Node.js 与导入所需的 Python，可按需要使用。

| 想做什么 | 对应位置 |
| --- | --- |
| 换寻物图片、线索和点击区域 | `config.js` 的 `hunt` 与 `assets/`。新画需要重标百分比坐标。 |
| 改归档题、分类和反馈 | `config.js` 的 `sort`。每题的 `answer` 指向类别编号。 |
| 改点灯时长和宫格 | `config.js` 的 `lights`。时长单位是毫秒。改灯数时同步设置样式网格列数。 |
| 调结算庆祝、配色和字体 | `theme.css` 的主题变量和 `.stage-result .seal`。 |
| 改计分、重复输入规则 | `engine.js` 的 `answer` 和 `tests/engine.test.cjs`。 |

把本目录给另一款 AI 后，先让它读 `AGENTS.md` 和 `AI-INDEX.json`。参考网站的玩法拆解见 `SOURCES.md`，人工验收见 `CHECKS.md`。

已有积木库可以运行 `python install_into_catalog.py "D:\白龙1\积木"` 收录案例与积木。导入使用现有库的索引重建入口，先校验编号冲突，再添加目录。重复导入只接受相同版本内容。

`node --test tests/engine.test.cjs` 验证纯规则。真实活动的品牌资料请按订单替换。演示只统计本局分数。