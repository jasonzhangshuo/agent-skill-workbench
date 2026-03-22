# Runtime Evals

后置行为评测子系统负责回答一个更现实的问题：**Skill 在真实 agent 执行中是否真的有效、稳定、没有明显回归。**

## 主要解决的问题

1. Skill 会不会被正确发现
2. Skill 被触发后会不会被正确使用
3. 多次运行下结果是否稳定
4. 后续修改是否导致行为退化

## 评测类型

- `smoke`：快速判断基本能不能跑
- `reliable`：得到更可信的通过率估计
- `regression`：检测相对历史版本是否退化

## 最小构成

- task
- workspace / fixtures
- graders
- trials

## 当前进度

当前仓只实现了“配置层 MVP”：

- 命令：`python3 scripts/skill_eval.py --all`
- 文档契约：`docs/EVAL-V1.md`
- 模板样例：`examples/eval.template.yaml`

目标是先把 `eval.yaml` 的基础结构固定下来，再接真实 runner。
