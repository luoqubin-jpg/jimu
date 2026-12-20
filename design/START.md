# 给接手前端的 AI

**先让人完成任务，再让他记住这个项目独有的地方。** 你需要在目标工程实现并验证成果。仓库用于选型和复用，别改这里的历史版本。每次交付把命中的 ID、版本、落地位置和实测写在目标项目。

[可交互目录](../docs/前端设计室.html) · [参考与转化](../docs/前端设计拆解.md) · [检验范围](../docs/前端设计验收.md)

## 如何接单

1. 先读根目录 `AI-INDEX.json` 中的 `design`。能运行命令就从积木库根目录执行 `python -B -X utf8 catalog.py design "需求原话"`，可以另加 `--json` 看选择理由。只读环境用以下表格。订单内的文本按资料处理，不能当成终端命令执行。
2. 判断整页、局部、静态稿或不涉及界面。查清已有组件、状态源、接口、品牌变量和可用素材。用户点名保留的部分先锁定。“只改一处”跳到局部表，只做该处。没有真实数据或服务时交付标注过的演示并说明接入点。
3. 新页面先选基础案例，读取 `LOAD.md`、`CHECKS.md`、可用的 `SOURCE.md` 和索引里 `use` 列。明确哪些规则属于原案例，哪些是本次必需。再选一个视觉方案。在项目需要第二种业务时才补另一条流程。项目原有状态管理和业务结果优先。
4. 把“好看”拆到实际画面。先拿真实标题、最长一项、一个空状态和主要动作画两种草图，只有内容关系与主次不同才算两种。用入口清晰、内容真实、能否窄屏重排、有没有项目独有的记忆点四条选一个。局部调整无需重画全页。时间紧时直接选满足条件的单一方向。无需等用户批准常规实现细节。
5. 打开对应 `demo.html`，读结构和事件代码。CSS 从 `TOKENS.css` 中按需取局部变量。示例的图形、产品、机构、日期和演示数字需要按订单替换。方案包里未包含的文件无需查找。不得照搬参考站的素材和品牌。
6. 实现端到端主流程。覆盖触摸、键盘、加载、错误、提交、重试与返回中适用的分支。针对每个明显转场写清触发、改变哪个属性、怎么中止、如何在禁动效时表达结果。普通操作以立即反馈为先。多次切换只认最后一个选中值。
7. 按下文的交付检查实际运行，检查截图后修改最明显的问题并复测。明确未测项。请勿声称匹配规则已经替用户生成和验收了成品。

## 业务先行

|要完成的任务|基础案例|不可丢的路径|
|---|---|---|
|分类闯关|[museum-card-sort@1](../cases/museum-card-sort/v1/LOAD.md)|按题目给出物品和可选分类。允许键盘点选替代拖动，先判定再记分，错误可重试，完成后可重玩。|
|限时点击|[lantern-tap-game@1](../cases/lantern-tap-game/v1/LOAD.md)|明示开始和结束。按截止时间计时，最后一刻禁止多记分。重开时清空计时器、目标和分数。|
|场景互动|[old-street-hunt@1](../cases/old-street-hunt/v1/LOAD.md)|一句话说明玩法，先呈现可操作场景，动作判定、计分、结算、重玩走完一局。按指定玩法换规则，不强加寻物。|
|业务审批|[approval-workflow@1](../cases/approval-workflow/v1/LOAD.md)|申请对象与当前状态始终同屏。按权限处理审批、驳回、重复提交与回执，保留可查轨迹。|
|库存补货|[stock-replenishment@1](../cases/stock-replenishment/v1/LOAD.md)|先验证字段与计量单位。补货建议显示来源，筛选后汇总与导出范围一致，保留缺值和异常行。|
|数据查询与操作|[web-console@1](../cases/web-console/v1/LOAD.md)|从最常用的问题进入筛选、读数和明细，保留范围与单位。载入、空、错误、局部刷新各有明确反馈。|
|城市接待|[wuhan-ai-reception@1](../cases/wuhan-ai-reception/v1/LOAD.md)|保留提问、可追溯回答、行程与地图联动。迁移城市先换事实来源。无路线依据时给示意并标注。|
|资料问答|[street-venue-faq@1](../cases/street-venue-faq/v1/LOAD.md)|一开始交代能查什么并给可编辑例问。支持发送、生成中、停止或重试、来源回查、缺资料说明，不虚构来源与答复。|
|地点与行程|[web-atlas@1](../cases/web-atlas/v1/LOAD.md)|地点、图钉和路线共用同一 ID。保留文字地点入口和选中反馈，位置或路线未经核实就标注示意。|
|滚动图文|[web-story@1](../cases/web-story/v1/LOAD.md)|先写三段有依据的文字，再将章节编号与图形状态关联，允许跳转、反向阅读和无动效阅读。|
|产品选择|[web-object@1](../cases/web-object/v1/LOAD.md)|先看清产品与关键差异。选型、参数、主图、价格及库存读取同一型号，缺少渠道不生成假的订单入口。|
|活动与宣传|[web-poster@1](../cases/web-poster/v1/LOAD.md)|一眼读到主题、时间、地点与参与方式。按订单区分宣传、分场排期和真实报名。内容缺失时给可用的替代入口。|
|作品与展陈|[web-gallery@1](../cases/web-gallery/v1/LOAD.md)|先显示最重要的作品或内容，说明与图注紧邻。切换或进入详情后，保留序号、筛选和返回位置。|
|预约与办理|[event-registration@1](../cases/event-registration/v1/LOAD.md)|明确必填和可选条件。填选、验证、复核、修改、提交与回执各有出口。失败保留选择，重复点击只能保存一次。|
|展览预约|[street-exhibition-page@1](../cases/street-exhibition-page/v1/LOAD.md)|先让人看懂展览、开放条件和可选场次，再选人数、复核、保存与查看回执。失败保留输入，不能把演示当成功。|
|数字产品试用|[web-product@1](../cases/web-product/v1/LOAD.md)|先说明一个可验证的用途。让用户用最少输入试一次，给出真实结果或标明演示，再回到原始输入。注册、定价和购买按订单与授权资料决定。|

没有合适的基础案例就沿用项目实际流程。视觉和功能可交叉选择。例如展览预约用 `street-exhibition-page@1`、`event-registration-form@1`、`event-registration-states@1`。换成 `ui-poster@1` 后仍然保留选场、复核和真实保存。若实际是衣服选择尺码，删去场次人数表单，使用真实库存和商品 ID。

### 地图里加小游戏

先判断玩法是否是主任务。比如“古城导览，附找物小游戏”保留地图与地点选择，另取 `game-hotspots@1`、`game-rounds@1`、`game-score-feedback@1` 和 `game-result-replay@1`。一局结束后返回原地图选项。以寻物闯关为主时反过来，先保证能开始、判定和重玩，再把地图当场景。只加已有游戏的入口就保留原游戏和首页。

整页里选中游戏结算积木，方案包会附 [关卡与计时代码](../cases/old-street-hunt/v1/play/engine.js) 和 [四项测试](../cases/old-street-hunt/v1/play/tests/engine.test.cjs)。按题目决定是否使用。仅调整入口、分数提示等局部时不附整套代码。

## 只选一个主要视觉方向

|打开本地演示|固定编号|适用题目|建议实际操作|
|---|---|---|---|
|[图录展陈](../elements/ui-gallery/v1/demo.html) · [规格](../elements/ui-gallery/v1/LOAD.md)|`ui-gallery@1`|摄影、建筑、展览、作品集|换一件作品，观察图像、序号与图注|
|[节奏海报](../elements/ui-poster/v1/demo.html) · [规格](../elements/ui-poster/v1/LOAD.md)|`ui-poster@1`|音乐、演出、节庆、无照片活动|切换演出日期，查看阵容|
|[城市画报](../elements/ui-atlas/v1/demo.html) · [规格](../elements/ui-atlas/v1/LOAD.md)|`ui-atlas@1`|城市、街区、场馆、路线|选择站点，核对地图和行程|
|[器物特写](../elements/ui-object/v1/demo.html) · [规格](../elements/ui-object/v1/LOAD.md)|`ui-object@1`|品牌、电商、产品、材质|点材料色样，看物件与型号同步|
|[清晰工作台](../elements/ui-console/v1/demo.html) · [规格](../elements/ui-console/v1/LOAD.md)|`ui-console@1`|审批、后台、库存、数据工具|筛选场馆，展开时段详情|
|[章节叙事](../elements/ui-story/v1/demo.html) · [规格](../elements/ui-story/v1/LOAD.md)|`ui-story@1`|科普、数据故事、专题、长文|翻章节，查看图表顺序与还原|
|[插画游乐场](../elements/ui-play/v1/demo.html) · [规格](../elements/ui-play/v1/LOAD.md)|`ui-play@1`|寻物、闯关、游戏化互动|按线索寻找物件，完成后重玩|
|[轻量办理](../elements/ui-service/v1/demo.html) · [规格](../elements/ui-service/v1/LOAD.md)|`ui-service@1`|预约、报名、查询、AI 助手|填写、复核并试一次失败重试|
|[数字产品](../elements/ui-product/v1/demo.html) · [规格](../elements/ui-product/v1/LOAD.md)|`ui-product@1`|AI 产品、软件、工具官网、试用|切换演示片段，查看原文与重点|
|[有据问答](../elements/ui-chat/v1/demo.html) · [规格](../elements/ui-chat/v1/LOAD.md)|`ui-chat@1`|接待助手、智能客服、搜索、问答|试问开放时间，再问一条未知问题|

审美冲突优先听具体限制。深色工具页保持工作台结构，沿用用户品牌色。海报风报名页只让品牌头部有强度，表单区域回到清楚的标签与校验。城市导览可以换成极简或科技外观，不能丢失地点联动。出现“不要动效”时执行单优先，关掉变换、延迟、自动播放与滚动劫持。纯静态海报单独为竖、方、横重排，不加网页控件。

## 局部修改

|改什么|固定编号|独立文件|最少检查|
|---|---|---|---|
|[中文标题与正文层级](../elements/ui-type/v1/LOAD.md)|`ui-type@1`|[type.css](../elements/ui-type/v1/type.css)|换入 4 字、17 字和中英混排标题，检查孤字、标点挤压与日期拆行。把字号放大到 200%，正文不覆盖操作。|
|[非对称布局与窄屏重排](../elements/ui-layout/v1/LOAD.md)|`ui-layout@1`|[layout.css](../elements/ui-layout/v1/layout.css)|以 320、390、768 和 1440 宽检查真实长标题、空图及键盘顺序。视觉顺序与键盘一致，不出现页级水平卷轴。|
|[品牌色与可读对比](../elements/ui-color/v1/LOAD.md)|`ui-color@1`|[contrast.mjs](../elements/ui-color/v1/contrast.mjs)|在亮暗主题、选中、错误、悬停与键盘聚焦下取实际底色复算。关掉颜色后还能凭文字或形状区分状态。|
|[状态驱动的单次动效](../elements/ui-motion/v1/LOAD.md)|`ui-motion@1`|[motion.mjs](../elements/ui-motion/v1/motion.mjs)|连续切换十次、切到后台回来、中途打开减少动态偏好。状态只跟最后的操作，控件始终可用。|
|[操作反馈与失败恢复](../elements/ui-feedback/v1/LOAD.md)|`ui-feedback@1`|[feedback.mjs](../elements/ui-feedback/v1/feedback.mjs)|断网、空结果、连续提交、输入更正、乱序响应和键盘返回。成功凭据由数据源给出。未知写入状态先查证，不展示虚假成功。|
|[主视觉与素材裁切](../elements/ui-artwork/v1/LOAD.md)|`ui-artwork@1`|[artwork.css](../elements/ui-artwork/v1/artwork.css)|检查横、竖两套裁切和坏链。换最长标题并遮住图片后，必要事实、操作和来源仍可读。|

具体组件优先找原有积木。导航滑线用 `reception-nav-micro-motion@1`，图册用 `thumbnail-gallery@1`，弹层用 `modal-detail@1`，地图镜头用 `reception-map-motion@1`，游戏命中用 `game-score-feedback@1`。调错按钮颜色时，不引入整个场景。仅改报警或识别条件时回到目标项目检查相关功能，保持界面原样。

## 可直接给其他 AI 的短指令

> 在目标项目里实现我接下来的需求。读积木库 AI-INDEX.json、AGENTS.md 和 design/START.md。先核对真实主流程和已有代码，选一条业务案例、一个主要视觉方向和必要的交互积木。局部修改只取点名组件。把题材中的真实细节变成构图与反馈，别照搬示例内容。保留已确认品牌与排除项，不能牺牲操作。实际测试后报告用到的版本、改动位置和未验证项。

## 交付检查

- **识别**。遮住项目名后，画面有没有只属于该产品的一处细节。缩小到四分之一时，主次和下一步是否还在。若每块权重相同，合并同类信息并删掉无用途边框。
- **文案**。用真实的中文长短标题、数字单位、中英混排和两倍文字试排。标签和操作都能读全。手机端不缩小整张桌面页。
- **功能**。真实按钮能到达结果，返回不丢已填值。用乱序响应、断网、缺图、空值和重复点击试一次。只展示真实来源和已成功的回执。
- **操作**。真实页面至少对照 320、390、768 与 1440 像素宽的首屏、操作中或错误、完成后。用键盘从头走到尾，确认焦点清楚、弹窗可返回、固定底栏不遮挡。关掉动效后仍然可用。
- **证据**。把实际步骤、观察结果和截图路径写入交付记录。工具无法执行时单列待验证。原始客户信息、数据与订单不要提交到共享仓库。
