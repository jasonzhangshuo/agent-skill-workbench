---
name: demo-skill
description: Use when the user needs a repeatable local-file workflow that turns input into a structured markdown output. Do not use for unrelated requests outside this workflow.
---

# Demo Skill

## When To Use

- Use this skill when the user needs a clearly defined workflow for a structured file-based synthesis task.
- Use it when the output should follow a stable structure instead of ad hoc freeform generation.

## When Not To Use

- Do not use this skill for unrelated tasks outside a structured file-based synthesis task.
- Do not use it when a lightweight one-off answer is enough and no structured workflow is needed.

## How To Execute

1. Read the relevant input files or user context.
2. Decide whether the request matches this skill's trigger conditions.
3. Produce the required output in the exact structure requested by the task.
4. Validate the result before returning it to the user.

## References

- Read `references/overview.md` for the domain-specific checklist and output expectations.

## Assets

- Use `assets/output-template.md` when the task requires a structured markdown deliverable.
