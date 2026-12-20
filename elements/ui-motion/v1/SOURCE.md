# 设计依据

2026-12-20 查阅。页面可能改版。下列转化为本库建议。

- [IBM Carbon · 动效](https://v10.carbondesignsystem.com/guidelines/motion/overview/)　系统区分频繁操作与少见的表达时刻，后者留在值得强调的节点。 点击立即有静态反馈。频繁操作短，叙事转场稍长，同一视区同时只有一处显著运动。

- [PORTO ROCHA · Vevo 动态识别](https://www.portorocha.com/vevo/)　动态系统通过模块的缩放给内容取景，静帧里也保留相同的大小关系。 取一种能说明主次变化的动作，例如选中场次的窗框向内收。出现、切换、回退沿同一条轴，静态终态也要成立。

- [W3C · C39 减少动画](https://www.w3.org/WAI/WCAG22/Techniques/css/C39.html)　按用户的减少动态效果偏好，有选择地引入或去除动画。 默认给内容终态，只有在允许动画时才叠加过渡。脚本创建的动画也要停止。
