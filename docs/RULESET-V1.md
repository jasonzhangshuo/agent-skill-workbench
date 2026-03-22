# V1 最小规则集

## `error` 规则

- `STRUCT-001`：Skill 根目录缺失 `SKILL.md`
- `META-001`：`SKILL.md` 缺失 frontmatter
- `META-002`：frontmatter 缺失 `name`
- `META-003`：frontmatter 缺失 `description`
- `META-004`：`name` 与目录名不一致
- `META-005`：`name` 不符合推荐命名规则
- `REF-001`：`SKILL.md` 中引用的相对路径不存在
- `CONTENT-001`：缺失 `When To Use`
- `CONTENT-002`：缺失 `How To Execute`

## `warn` 规则

- `CONTENT-101`：缺失 `When Not To Use`
- `CONTENT-102`：`SKILL.md` 超过推荐行数阈值
- `CONTENT-103`：`description` 明显过宽
- `CONTENT-104`：`SKILL.md` 中存在大段代码块或模板正文

## 推荐阈值

- `SKILL.md` 推荐不超过 `500` 行
- 单个代码块超过 `40` 行给 `warn`

## V1 原则

- 每条规则都有稳定 `rule_id`
- 每条规则都有修复建议
- 能静态判断的先不要做成 LLM 检查
