## Summary

- explain the user-facing or maintainer-facing change
- explain why this change belongs in the core workbench

## Validation

- [ ] `python3 -m unittest tests.test_skills_quality_gate`
- [ ] `python3 scripts/skill_lint.py --path examples/demo-skill`
- [ ] `python3 scripts/skill_validate.py --path examples/demo-skill`
- [ ] `python3 scripts/skill_eval.py --path examples/demo-skill`

## Notes

- mention rule changes, false positive tradeoffs, or compatibility concerns
