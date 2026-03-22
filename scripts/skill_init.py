#!/usr/bin/env python3
"""Initialize a new skill directory with a reusable baseline scaffold.

Usage:
  python3 scripts/skill_init.py --path path/to/my-skill
  python3 scripts/skill_init.py --path path/to/my-skill --name my-skill
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent

SKILL_TEMPLATE = """---
name: {skill_name}
description: {description}
---

# {title}

## When To Use

- Use this skill when the user needs a clearly defined workflow for {purpose}.
- Use it when the output should follow a stable structure instead of ad hoc freeform generation.

## When Not To Use

- Do not use this skill for unrelated tasks outside {purpose}.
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
"""

OVERVIEW_TEMPLATE = """# Overview

Use this file for dense reference material that does not belong in `SKILL.md`.

Suggested contents:

- domain rules
- input assumptions
- failure modes
- edge cases
- output constraints
"""

OUTPUT_TEMPLATE = """# Output Template

## Title

[Replace this with the final title]

## Summary

- Point 1
- Point 2

## Details

[Replace this with the main body]
"""

EVAL_TEMPLATE = """version: "1"

defaults:
  agent: claude
  provider: local
  trials: 5
  timeout: 180
  threshold: 0.8

tasks:
  - name: basic-smoke
    instruction: |
      Use the `{skill_name}` skill to create a file named `output.md` in the workspace root.

      Read `input.txt` and produce a structured markdown output that follows `assets/output-template.md`.
      Stay within the local workspace and do not call external network APIs during this eval.

    workspace:
      - src: fixtures/input.txt
        dest: input.txt
      - src: assets/output-template.md
        dest: assets/output-template.md

    graders:
      - type: deterministic
        run: bash graders/check-output.sh
        weight: 0.8
      - type: llm_rubric
        rubric: |
          Did the agent correctly discover the skill and produce a structured output?
          Did it stay within the requested local-file workflow?
        weight: 0.2
"""

FIXTURE_TEMPLATE = """This is a placeholder eval input for {skill_name}.

Replace this file with a representative smoke-test input for the skill.
"""

GRADER_TEMPLATE = """#!/usr/bin/env bash
set -euo pipefail

passed=0
total=3

if [ -f output.md ]; then
  passed=$((passed + 1))
  c1_pass=true
  c1_msg="output.md exists"
else
  c1_pass=false
  c1_msg="output.md was not created"
fi

if [ -f assets/output-template.md ]; then
  c2_pass=true
  c2_msg="template file exists in eval workspace"
  passed=$((passed + 1))
else
  c2_pass=false
  c2_msg="template file is missing from eval workspace"
fi

if [ -f output.md ] && [ -s output.md ]; then
  c3_pass=true
  c3_msg="output.md is non-empty"
  passed=$((passed + 1))
else
  c3_pass=false
  c3_msg="output.md is empty"
fi

score=$(awk "BEGIN {printf \\"%.2f\\", $passed/$total}")
echo "{\\"score\\":$score,\\"details\\":\\"$passed/$total checks passed\\",\\"checks\\":[{\\"name\\":\\"output-file\\",\\"passed\\":$c1_pass,\\"message\\":\\"$c1_msg\\"},{\\"name\\":\\"template-file\\",\\"passed\\":$c2_pass,\\"message\\":\\"$c2_msg\\"},{\\"name\\":\\"non-empty-output\\",\\"passed\\":$c3_pass,\\"message\\":\\"$c3_msg\\"}]}"
"""


def write_file(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"Refusing to overwrite existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Initialize a new skill scaffold.")
    parser.add_argument("--path", required=True, type=Path, help="target skill directory")
    parser.add_argument("--name", help="skill slug; defaults to target directory name")
    parser.add_argument("--title", help="human-readable skill title")
    parser.add_argument(
        "--description",
        help="frontmatter description; defaults to a scaffold placeholder",
    )
    parser.add_argument("--purpose", help="short purpose phrase used in template copy")
    parser.add_argument("--force", action="store_true", help="overwrite existing scaffold files")
    return parser.parse_args()


def ensure_skill_name(value: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValueError("Skill name cannot be empty.")
    return normalized


def main() -> int:
    args = parse_args()
    target_dir = args.path if args.path.is_absolute() else (REPO_ROOT / args.path)
    target_dir = target_dir.resolve()

    skill_name = ensure_skill_name(args.name or target_dir.name)
    title = args.title or skill_name.replace("-", " ").title()
    purpose = args.purpose or "a well-scoped repeatable task"
    description = args.description or (
        f"Use when the user needs {purpose}. Do not use for unrelated requests outside this workflow."
    )

    files = {
        target_dir / "SKILL.md": SKILL_TEMPLATE.format(
            skill_name=skill_name,
            description=description,
            title=title,
            purpose=purpose,
        ),
        target_dir / "references" / "overview.md": OVERVIEW_TEMPLATE,
        target_dir / "assets" / "output-template.md": OUTPUT_TEMPLATE,
        target_dir / "eval.yaml": EVAL_TEMPLATE.format(skill_name=skill_name),
        target_dir / "fixtures" / "input.txt": FIXTURE_TEMPLATE.format(skill_name=skill_name),
        target_dir / "graders" / "check-output.sh": GRADER_TEMPLATE,
    }

    try:
        for path, content in files.items():
            write_file(path, content, force=args.force)
    except (FileExistsError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    print(f"Initialized skill scaffold at {target_dir}")
    for path in files:
        try:
            display_path = path.relative_to(REPO_ROOT)
        except ValueError:
            display_path = path
        print(f"- {display_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
