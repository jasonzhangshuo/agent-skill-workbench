# 规则分类与失败策略

## Severity

### `error`

必须阻塞提交或发布的问题，例如：

- `SKILL.md` 缺失
- frontmatter 缺关键字段
- `name` 与目录名不一致
- 引用的本地路径不存在
- 必需章节缺失

### `warn`

不一定阻塞，但必须提示，例如：

- `description` 过宽
- 未写 `When Not To Use`
- `SKILL.md` 过长
- 执行流程顺序不清

### `advisory`

长期优化建议，例如：

- 缺少评测样例
- 缺少平台适配说明
- 可进一步拆分大文件

## hooks / CI 分工

### hooks

- 结构类 `error`
- 元数据类 `error`
- 快速内容类 `warn`

### CI

- eval 契约检查
- 更重的语义一致性检查
- 回归与阈值控制
