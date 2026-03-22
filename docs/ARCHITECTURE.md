# Architecture

## Two Systems

`Agent Skill Workbench` 由两个互补子系统组成：

- `Authoring Guard`
- `Runtime Evals`

前者回答“这个 skill 写得对不对”，后者回答“这个 skill 跑起来行不行”。

## Authoring Guard

负责前置质量控制：

- 模板约束
- 结构检查
- 元数据检查
- hooks
- 本地 CLI
- CI 静态验证

## Runtime Evals

负责后置行为验证：

- smoke 评测
- reliable 评测
- regression 评测
- deterministic grader
- rubric grader

## 推荐生命周期

当前仓的可用入口是 `python3 scripts/...` 和 `npm run ...`；`skill ...` 作为未来可能包装出的统一 CLI，不是当前态默认入口。

1. `python3 scripts/skill_init.py`
2. `python3 scripts/skill_lint.py`
3. `python3 scripts/skill_validate.py`
4. `pre-commit`
5. `pre-push`
6. `python3 scripts/skill_eval.py`
7. CI / release

## 设计原则

- 越前置越好
- 能静态判断的先静态判断
- 行为质量必须通过 eval 验证
- 核心规则与平台 adapter 分离
