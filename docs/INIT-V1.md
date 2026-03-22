# Init V1

`skill init` 的第一版目标：让一个新 Skill 从创建那一刻起，就自动带上最小可用的文档、评测和 grader 骨架。

## 当前范围

`skill init` V1 负责生成：

- `SKILL.md`
- `references/overview.md`
- `assets/output-template.md`
- `eval.yaml`
- `fixtures/input.txt`
- `graders/check-output.sh`

## 设计目的

- 默认生成符合 `skill lint` 的基础结构
- 默认生成能接 `skill eval` 的配置
- 默认带一个 deterministic grader 占位

## 当前限制

- 不自动生成平台特定 adapter
- 不自动生成复杂 rubric
- 不自动推断业务领域
- 不替你写真实 fixtures 和真实 grader 逻辑
