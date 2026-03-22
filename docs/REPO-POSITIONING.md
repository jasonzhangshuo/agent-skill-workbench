# 仓库命名与定位决策

## 最终建议

- 仓库名：`agent-skill-workbench`
- 对外标题：`Agent Skill Workbench`
- 副标题：`Author, lint, evaluate, and ship agent skills.`

## 它是什么

它应该被理解成：

- 一个面向 Agent Skill 作者的工作台
- 一套从创建、检查到评测、发布的最小工具链
- 一个可移植到不同 agent runtime 的通用基础设施仓库

## 它不是什么

它不是：

- 单一 `SKILL.md`
- 只做静态 lint 的小脚本
- 只做行为评测的 benchmark
- 只绑定某个平台的 marketplace

## 为什么是 `workbench`

- 比 `gate`、`guard`、`check` 更完整
- 比内部方案名更像产品
- 更能覆盖 `init + lint + validate + eval + ship` 整条链路
