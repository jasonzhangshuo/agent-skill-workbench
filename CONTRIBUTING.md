# Contributing

Thanks for improving `Agent Skill Workbench`.

## Scope

Good contributions include:

- better lint and validate rules
- stronger `eval.yaml` contract checks
- clearer templates and examples
- smaller, safer portability improvements
- tests that cover regressions in scripts or scaffolds

## Before Opening a PR

Run:

```bash
npm run test:skills-quality
python3 scripts/skill_lint.py --path examples/demo-skill
python3 scripts/skill_validate.py --path examples/demo-skill
python3 scripts/skill_eval.py --path examples/demo-skill
```

Prerequisites:

- Python `3.11+`
- Git working tree if you use `--changed` flows or hooks

## Contribution Principles

- prefer deterministic checks before LLM-style review
- keep rules explainable and easy to debug
- avoid coupling the platform to one runtime or chat product
- add or update tests for behavior changes
- keep demo assets generic and dependency-light

## Pull Request Notes

When changing rule behavior, include:

- what changed
- why it changed
- what new false positives or false negatives it may affect
- what tests were added or updated

## Roadmap-Aligned Areas

High-value future work includes:

- runtime eval runner
- pass-rate and threshold support
- baseline/regression comparison
- profiles and adapters
- richer demo skills and fixtures
