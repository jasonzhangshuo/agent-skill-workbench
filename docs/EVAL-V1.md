# Eval V1

`skill eval` 的 V1 只做配置层契约检查，不做完整多 trial runner。

## 当前范围

V1 负责：

- 检查 Skill 是否有 `eval.yaml`
- 检查 `eval.yaml` 是否包含最小必要结构
- 检查 task 定义是否完整
- 检查 grader 类型是否合理

V1 不负责：

- 真正启动 agent 多次试跑
- 聚合 pass rate
- 执行 deterministic grader
- 调用 rubric grader

## 最小字段

一个可接受的 `eval.yaml` 至少应具备：

- `version`
- `tasks`
- 每个 task 的 `name`
- 每个 task 的 `instruction`
- 每个 task 的 `graders`

## V1 规则

- `EVAL-001`：缺少 `eval.yaml`
- `EVAL-002`：缺少顶层 `version`
- `EVAL-003`：缺少顶层 `tasks`
- `EVAL-004`：没有发现 `- name:` 任务条目
- `EVAL-005`：缺少 `defaults`
- `EVAL-006`：缺少 `threshold`
- `EVAL-007`：缺少 `trials`
- `EVAL-008`：任务缺少非空名称
- `EVAL-009`：任务缺少 `instruction`
- `EVAL-010`：任务缺少 `graders`
- `EVAL-011`：grader `type` 不可识别
- `EVAL-012`：全局没有 `deterministic` grader
- `EVAL-013`：全局没有 `llm_rubric` grader
