# CLI 规范

## 命令总览

当前仓的真实入口是：

- `python3 scripts/skill_lint.py`
- `python3 scripts/skill_validate.py`
- `python3 scripts/skill_eval.py`
- `python3 scripts/skill_init.py`
- 或对应的 `npm run ...` 包装命令

文中提到的 `skill lint / validate / eval / init` 是未来可以额外提供的统一 CLI 形态，不是当前已发布的 shell 命令名。

- `skill lint`：快速、确定性的结构与元数据检查
- `skill validate`：较重的启发式内容检查
- `skill eval`：`eval.yaml` 契约验证
- `skill init`：生成标准 Skill 骨架

## 输入模型

所有命令至少支持：

- `--path <skill_dir>`
- `--all`
- `--changed`

后续可扩展：

- `--profile`
- `--config`

说明：

- `--changed` 仅适用于 Git working tree
- 若当前目录不是 Git 仓库，请使用 `--all` 或 `--path`

## 输出模型

### 文本模式

- 每条问题一行
- 带 `rule_id`
- 带 `severity`
- 带文件路径
- 带修复建议

### JSON 模式

通过 `--format json` 输出结构化结果。

## Exit Code

- `0`：无 `error`
- `1`：存在 `error`
- `2`：参数或路径使用错误
- `3`：运行时异常

## 职责边界

### `lint`

- 目录结构
- frontmatter 字段
- 命名与路径
- 必需章节
- 低成本引用检查

### `validate`

- `description` 过宽
- 触发边界不清
- 执行顺序模糊
- 内容膨胀但未外置

### `eval`

- `eval.yaml` 结构
- task / grader 定义
- trials / threshold / defaults 契约

### `init`

- 生成标准目录
- 生成 `SKILL.md`
- 生成最小 fixtures / graders / eval 模板
