# 积木案例库

## 用一句话选前端设计

**[下载仓库 ZIP](https://github.com/luoqubin-jpg/jimu/archive/refs/heads/main.zip)**　·　[设计室单文件](docs/前端设计室.html)　·　[给其他 AI 的入口](design/START.md)　·　[设计案例拆解](docs/前端设计拆解.md)　·　[验证记录](docs/前端设计验收.md)

GitHub 上点上面的 ZIP 下载，解压后用浏览器打开 `docs/前端设计室.html`。也可以只带这个文件。输入需求，点「按需求匹配」。试过示例后点「复制给 AI」或「下载方案包」。页面预览展示已有的设计手法。你的实际项目需要由接手的 AI 根据执行单和已有代码实现。

![前端设计室实拍，左边输入需求与选择方向，右边可切换画作并导出](docs/前端设计预览.png)

- 做新页面，先定功能和状态，再从 10 个可操作的原创示例中选一个方向。点击其他方向只换视觉建议。
- 改已有项目，写“只给按钮加按压反馈，保留原来的接口和布局”。仅导出对应积木。也能整理静态海报的版式与出稿检查。
- 想直接交给其他 AI，把库交给它后让它读 `AI-INDEX.json`、`AGENTS.md` 和 `design/START.md`。若只能上传一份文件，先用设计室按单生成 ZIP。ZIP 根目录的 `AGENTS.md` 就是这次的指令。保留在独立文件夹，不要覆盖目标工程的同名文件。
- 双击 `打开积木库.cmd` 选择 **11** 可直接生成方案包。命令行支持查看命中理由、换视觉方向、生成 Markdown 或 ZIP。

~~~powershell
python -B -X utf8 catalog.py design "做一个美术馆展览预约页，手机优先，没有照片"
python -B -X utf8 catalog.py design "只给地图加选中动效，保留路线" --json
python -B -X utf8 catalog.py design "独立音乐节页面，有场次和报名" --style poster --pack exports/music.zip
~~~

离线选择不调用第三方服务。方案包里有你的需求原话，交给外部 AI 前请自行去除隐私资料。更新条目后需重建库、根索引与设计室。执行 `python -B scripts/build_design_page.py` 可重新生成设计室，加 `--check` 可检查文件是否最新。

## 从 GitHub 开始

这个仓库提供可组装的案例和积木。让另一款 AI 先读 [AGENTS.md](AGENTS.md) 与 [AI-INDEX.json](AI-INDEX.json)。索引里有用途、标签、版本、执行说明和验收路径。

在仓库根目录运行：

```powershell
python catalog.py rebuild
python catalog.py check
python catalog.py menu
```

[里份游艺厅试玩入口](cases/old-street-hunt/v1/play/index.html) 可在下载或克隆后用浏览器打开。[武汉接待员案例](cases/wuhan-ai-reception/v1/LOAD.md) 提供业务流程、画报主题、版式及动效的拆解。引用的外部案例和第三方资源依各自来源和许可使用。

新增或升版后，运行 `python catalog.py rebuild`、`python scripts/build_ai_index.py`、`python scripts/build_design_page.py`，再用两者的 `--check` 选项校验，一并提交新旧版本与最新索引。真实订单等私有工作资料在本地管理。

双击 `打开积木库.cmd` 进入中文菜单。也可以在本目录运行 `python catalog.py menu`。使用 Python 3.10 或更高版本，运行依赖均来自 Python 标准库。搜索、查看、导出、版本管理和备份可离线完成。源网页与原站演示需要联网。

## 第一次使用

1. 选 `1 搜索`，输入 `展厅 手机`。多个词用空格隔开，结果同时匹配这些词。留空可列出全部当前版本。
2. 选 `2 查看详情`，输入 `street-exhibition-page`。可查看积木顺序、出处和本地目录。想看单块时输入 `active-tab-indicator`。
3. 选 `3 导出`，可以输入一个案例编号，也可以按所需顺序输入多个积木编号，例如 `editorial-photo-layout active-tab-indicator check-before-submit`。`exports/` 中会生成一份 `LOAD.txt` 和一份验收清单。把指令文件、真实订单和经允许使用的客户资料一起交给现场 AI，验收清单留给自己实测。

可从 `govuk-chat` 查看真实政务案例和虚构展厅样例。网页参考是可加载的设计与交互规格，演示链接保存在条目的 `PREVIEW.md`。视频案例附可编辑字幕和分镜样例。

## 新增和升版

1. 选 `4 新增积木`。输入英文编号、中文名称、分类和标签。填写新目录里的 `LOAD.md`、`CHECKS.md` 和 `element.json`。正文写适用范围、输入、规则和输出示例，元数据写指向来源的链接、复用范围和技术依赖。
2. 选 `5 新增案例`。输入案例信息和要组合的积木编号。未写版本号时，会把当前版本号登记到案例。用 `case.json` 调整顺序、`required`、交付物和来源。
3. 选 `6 升版`，输入条目编号，即可在原条目旁生成下一版本。修改新目录内的文件，重建索引后再让案例引用它。案例升版时可在菜单输入整套要引用的积木编号。案例同时保存所选积木的内容校验值，被引用的积木原地修改会被检测到。旧版仍可通过 `编号@1` 查看与导出。
4. 修改目录里的文件后，选 `7 重建索引`，再选 `8 检查`。数据库有完整性校验和引用校验。如果清单引用不存在的版本，重建会报出编号，上一份索引保留供查询。导出会核对相关文件和索引是否一致。
5. 选 `9 备份`，得到一个包含数据库、案例目录、积木目录和运行入口的 ZIP。解压到另一个目录即可查询，也可重建索引。真实订单另放 `orders/`，按你和客户约定的范围另行备份。

## 常用命令

```powershell
python catalog.py search '展厅 手机'
python catalog.py search --kind 动效 --type element
python catalog.py search --tag 导览 --all
python catalog.py show govuk-chat@1
python catalog.py export street-exhibition-page
python catalog.py export editorial-photo-layout active-tab-indicator check-before-submit
python catalog.py new-element faq-summary '常见问题摘要' --kind 问答规则 --tags 客服 导览
python catalog.py new-case venue-service '场馆在线接待' --kind 问答导览 --tags 展厅 --use knowledge-cards question-routing answer-with-source
python catalog.py revise faq-summary
python catalog.py revise venue-service --use knowledge-cards question-routing answer-with-source faq-summary@2
python catalog.py rebuild
python catalog.py check
python catalog.py backup
```

用 `python catalog.py <命令> --help` 查看参数。命令行新增或升版支持 `--from`，可以直接载入一份 UTF-8 Markdown。用 `--required-only` 导出案例时，仅纳入该案例标记为必需的积木。指定 `--out` 和 `--checks-out` 可自定义导出位置，建议放在 `exports/` 内以便整理。

## 存储结构

```text
catalog.sqlite                   可从 JSON 与 Markdown 重建的查询索引
schema.sql                       五张业务表的定义
cases/<编号>/v<版本>/case.json   交付物、积木顺序、固定版本和来源
elements/<编号>/v<版本>/element.json
                                 分类、标签、复用范围、技术依赖和来源
LOAD.md                          同一版本中的执行说明
CHECKS.md                        同一版本中的验收方法
orders/                          按订单存已确认资料与实际验收
exports/                         交给现场 AI 的指令和给自己看的验收清单
backups/                         便携备份
```

索引的五张表为 `cases`、`elements`、`sources`、`case_elements` 和 `test_cases`。相对路径使整个资料库可迁移。条目和正文以各版本目录中的文件为准，SQLite 用来查询和组装。请用新版本记录业务修改，原版本目录保留已交付内容。

维护时可运行 `python -B -m unittest discover -s tests -v`。修改 `schema.sql` 时先备份，再重建索引并运行检查。比赛现场能否携带与复用模板，以比赛通知为准。
