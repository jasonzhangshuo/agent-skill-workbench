# MVP 范围

第一阶段真正要落地的最小闭环，是一个可被多个项目复用的 **Authoring Guard MVP**。

## MVP 目标

1. 识别一个 Skill 目录是否结构合格
2. 校验关键元数据是否可发现、可触发
3. 发现常见的引用失效和必需章节缺失
4. 能在本地命令、`pre-commit`、编辑器 hook 中复用

## 本阶段包含

- `python3 scripts/skill_lint.py`
- 基础结构检查
- frontmatter 检查
- 引用完整性检查
- 文本和 JSON 输出

当前 MVP 的真实入口是 Python 脚本和 `npm run` 包装命令；统一 `skill ...` CLI 仍属于后续可选包装层。

## 本阶段不包含

- 多 trial 行为评测框架
- grader 执行器
- pass rate threshold
- regression baseline
- 深度语义理解
