# hooks 接入顺序

## 推荐前置顺序

1. `pre-commit`
2. 编辑器 hook
3. `pre-push`
4. CI

## `pre-commit`

优先接 `python3 scripts/skill_lint.py`。

最小样例：

- hook 文件：`.githooks/pre-commit`
- 命令入口：`python3 ./scripts/skill_lint.py --changed`
- 启用前先执行：`chmod +x .githooks/pre-commit .githooks/pre-push`
- 前提：仓库本身必须是 Git working tree

## 编辑器 hook

在 `pre-commit` 稳定之后，再补编辑器即时反馈。

适合：

- 单文件 `skill lint`
- 非阻塞 warning

## `pre-push`

补较重的 `python3 scripts/skill_validate.py`。

最小样例：

- hook 文件：`.githooks/pre-push`
- 命令入口：`python3 ./scripts/skill_validate.py --changed`

## CI

最后接测试和更重的 review / eval。

## 单一入口原则

无论接多少 hook，都不应把逻辑散落在 hook 脚本里。推荐模式：

1. hook 只收集上下文
2. hook 调统一 CLI
3. CLI 返回标准结果
