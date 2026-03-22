# Validate V1

`skill validate` 不替代 `skill lint`，而是补“结构没错但写法明显在漂”的问题。

## 规则目标

- 触发边界是否说清楚
- 执行流程是否足够明确
- 负向触发是否能减少误触发
- 是否出现内容膨胀但没有做渐进式拆分

## V1 规则

- `VALIDATE-001`：`description` 没有明显表达触发情境
- `VALIDATE-002`：使用场景章节存在，但内容过薄
- `VALIDATE-003`：执行章节存在，但没有明显顺序
- `VALIDATE-004`：`SKILL.md` 明显变大，但没有把细节拆到 `references/`、`assets/`、`scripts/`
- `VALIDATE-005`：负向触发章节存在，但不足以真正减少误触发
- `VALIDATE-006`：使用场景清楚，但执行顺序仍然模糊

## 与 `lint` 的边界

- `lint`：检查有没有章节、有没有 frontmatter、有没有坏路径
- `validate`：检查这些内容写得是否足够清晰、足够可执行
