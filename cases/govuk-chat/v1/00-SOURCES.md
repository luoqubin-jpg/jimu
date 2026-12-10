# GOV.UK Chat 公开案例

英国政府数字服务团队（GDS）开发了 GOV.UK Chat，从已发布的政府指南中检索相关片段并据此回答。它让用户能够打开来源，也会在问题含糊时追问，或在资料只能覆盖部分问题时给出部分回答。

截至 GDS 2026 年 3 月复盘，两轮试点有超过 1 万名用户、约 2.6 万个提问。团队报告的答案准确率从早期测评的 76% 提升到 90%，范围内问题的回答率为 88%。这三个数字是 GDS 对该系统的口径。案例包里的场景与测评是另行编写的练习材料。

- 核对试点规模、准确率口径与追问设计。[GDS 试点复盘](https://insidegovuk.blog.gov.uk/2026/03/16/5-things-we-learned-testing-gov-uk-chat-an-ai-assistant-for-government/)
- 查阅资料筛选、检索、问题分流、带出处的生成和评测。[GDS 工程复盘](https://insidegovuk.blog.gov.uk/2026/05/15/developing-gov-uk-chat-our-data-science-and-ai-engineering-journey/)
- 查阅手机界面的入口说明和可核查的回答体验。[GDS 移动端设计复盘](https://insidegovuk.blog.gov.uk/2026/08/19/designing-gov-uk-chat-for-the-gov-uk-app/)
- 阅读实际工程的公开部分。其 README 说明完整运行依赖私有配置包。[GDS 代码仓库](https://github.com/alphagov/govuk-chat)

迁移到赛场时，少量客户资料可以直接随提示词加载，先用卡片编号验证回答。后续资料规模扩大、需要独立搜索时，再按订单需要接入检索。文件中的卡片字段、四类处理结果和测试数据是本案例包的取舍。
