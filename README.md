# Agent Skill Workbench

`Agent Skill Workbench` is a lightweight toolkit for making agent skills easier to author, review, and release.

> Author, lint, evaluate, and ship agent skills.

It focuses on two complementary systems:

- `Authoring Guard`: front-loaded checks for structure, metadata, references, and content quality
- `Runtime Evals`: config-driven checks for smoke, regression, and future behavioral evaluation workflows

## What You Get

- `skill_init.py` to scaffold a new skill
- `skill_lint.py` for deterministic structural checks
- `skill_validate.py` for lightweight heuristic content checks
- `skill_eval.py` for `eval.yaml` contract validation
- Git hook examples for `pre-commit` and `pre-push`
- a generic `examples/demo-skill/`
- tests and a baseline GitHub Actions workflow

## Prerequisites

- Python `3.11+`
- Git, if you want to use `--changed` modes or install the hook examples

## Why This Exists

Most skill repositories break down in one of two ways:

- they have prompts and examples, but no quality gate
- they have eval ideas, but no front-loaded authoring workflow

This repository is designed to bridge both sides:

- write skills with a stable structure
- catch obvious mistakes before commit
- keep a path open for runtime evaluation and regression

## What Makes It Different

- portable by default: no dependency on a specific chat product
- deterministic first: static checks before heavier review
- release-minded: includes hooks, tests, CI, and a demo skill
- built for real author workflows, not just one-off linting

## Quick Start

```bash
python3 scripts/skill_init.py --path examples/my-skill
python3 scripts/skill_lint.py --path examples/my-skill
python3 scripts/skill_validate.py --path examples/my-skill
python3 scripts/skill_eval.py --path examples/my-skill
```

If you are not inside a Git working tree, use `--all` or `--path`.

## Try The Demo Skill

```bash
python3 scripts/skill_lint.py --path examples/demo-skill
python3 scripts/skill_validate.py --path examples/demo-skill
python3 scripts/skill_eval.py --path examples/demo-skill
python3 -m unittest tests.test_skills_quality_gate
```

## Enable Hooks

```bash
chmod +x .githooks/pre-commit .githooks/pre-push
git config core.hooksPath .githooks
```

## Project Structure

```text
docs/
scripts/
examples/
tests/
.githooks/
.github/workflows/
```

## Current Scope

Implemented today:

- skill scaffolding
- static lint checks
- heuristic validation checks
- eval config validation
- tests
- baseline CI

Not fully implemented yet:

- multi-trial runtime runner
- grader aggregation
- pass-rate thresholds
- regression baselines
- richer adapter/profile system

## Roadmap Snapshot

- stronger profiles and rule packs
- runtime smoke runner
- regression thresholds and baselines
- richer adapters for editor and CI environments

## Publish Intent

This repository is designed to be portable:

- it does not require Feishu
- it does not require OpenClaw runtime setup
- it does not assume a single editor or agent host

## Contributing

See `CONTRIBUTING.md`.

## License

MIT
