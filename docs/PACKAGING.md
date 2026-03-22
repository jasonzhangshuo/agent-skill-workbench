# Skill 打包方案

目标不是只写一份规范说明，而是把“规则、模板、脚本、评测、平台接入说明”封装成一个可以复用的成熟仓库。

## 推荐结构

```text
agent-skill-workbench/
  README.md
  docs/
  scripts/
  examples/
  tests/
  .githooks/
  .github/workflows/
```

## 各部分职责

- `scripts/`：重复、确定性的逻辑
- `docs/`：规则、协议、路线与架构
- `examples/`：demo skill 与模板样例
- `.githooks/`：本地接入示例
- `.github/workflows/`：CI 示例

## 发布要求

一个可对外发布的版本至少应满足：

- 目录结构稳定
- 有可执行的本地检查命令
- 有 hooks 示例
- 有 CI 示例
- 有 demo skill
- 有版本与兼容性说明
