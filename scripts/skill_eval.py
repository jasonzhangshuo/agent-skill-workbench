#!/usr/bin/env python3
"""Validate skill eval configuration files.

This is a Runtime Evals MVP entrypoint. It validates the shape of `eval.yaml`
without implementing a full trial runner yet.

Usage:
  python3 scripts/skill_eval.py --all
  python3 scripts/skill_eval.py --changed
  python3 scripts/skill_eval.py --path path/to/skill
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path

from skill_lint import (
    REPO_ROOT,
    SKILL_FILE,
    Issue,
    discover_changed_skill_dirs,
    discover_skill_dirs,
    normalize_skill_dir,
    relpath,
)

EVAL_FILE = "eval.yaml"
ROOT_VERSION_RE = re.compile(r'(?m)^version:\s*["\']?([0-9][^"\']*)["\']?\s*$')
ROOT_DEFAULTS_RE = re.compile(r"(?m)^defaults:\s*$")
ROOT_TASKS_RE = re.compile(r"(?m)^tasks:\s*$")
TASK_ITEM_RE = re.compile(r"(?m)^(?P<indent>\s*)-\s+name:\s*(?P<name>.+?)\s*$")
TASK_INSTRUCTION_RE = re.compile(r"(?m)^\s*instruction:\s*(.+?)\s*$")
TASK_GRADERS_RE = re.compile(r"(?m)^\s*graders:\s*$")
GRADER_TYPE_RE = re.compile(r"(?m)^\s*(?:-\s+)?type:\s*(deterministic|llm_rubric)\s*$")
THRESHOLD_RE = re.compile(r"(?m)^\s*threshold:\s*([0-9.]+)\s*$")
TRIALS_RE = re.compile(r"(?m)^\s*trials:\s*([0-9]+)\s*$")


def docs_ref() -> str:
    return "docs/EVAL-V1.md"


def add_issue(
    issues: list[Issue],
    rule_id: str,
    severity: str,
    file_path: Path,
    message: str,
    suggestion: str,
) -> None:
    issues.append(
        Issue(
            rule_id=rule_id,
            severity=severity,
            file=relpath(file_path),
            message=message,
            suggestion=suggestion,
            docs_ref=docs_ref(),
        )
    )


def split_task_blocks(text: str) -> list[tuple[str, str]]:
    matches = list(TASK_ITEM_RE.finditer(text))
    blocks: list[tuple[str, str]] = []
    for idx, match in enumerate(matches):
        start = match.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        blocks.append((match.group("name").strip().strip("'\""), text[start:end]))
    return blocks


def validate_eval_file(skill_dir: Path) -> list[Issue]:
    issues: list[Issue] = []
    eval_path = skill_dir / EVAL_FILE

    if not eval_path.is_file():
        add_issue(
            issues,
            "EVAL-001",
            "warn",
            eval_path,
            "Missing eval.yaml for this skill.",
            "Add an eval.yaml file so the skill can participate in smoke, reliable, and regression checks later.",
        )
        return issues

    text = eval_path.read_text(encoding="utf-8", errors="replace")

    if not ROOT_VERSION_RE.search(text):
        add_issue(
            issues,
            "EVAL-002",
            "error",
            eval_path,
            "eval.yaml is missing a top-level version field.",
            'Add a top-level line such as `version: "1"`.',
        )

    if not ROOT_TASKS_RE.search(text):
        add_issue(
            issues,
            "EVAL-003",
            "error",
            eval_path,
            "eval.yaml is missing a top-level tasks section.",
            "Add a tasks: section with at least one task definition.",
        )
        return issues

    task_blocks = split_task_blocks(text)
    if not task_blocks:
        add_issue(
            issues,
            "EVAL-004",
            "error",
            eval_path,
            "tasks section exists but no `- name:` task entries were found.",
            "Define at least one task with `- name:` under tasks:.",
        )
        return issues

    if not ROOT_DEFAULTS_RE.search(text):
        add_issue(
            issues,
            "EVAL-005",
            "warn",
            eval_path,
            "eval.yaml does not define defaults:.",
            "Add defaults: for shared agent/provider/trials/threshold settings.",
        )

    if not THRESHOLD_RE.search(text):
        add_issue(
            issues,
            "EVAL-006",
            "warn",
            eval_path,
            "No threshold field was found in eval.yaml.",
            "Define a threshold so CI knows what pass rate is acceptable.",
        )

    if not TRIALS_RE.search(text):
        add_issue(
            issues,
            "EVAL-007",
            "warn",
            eval_path,
            "No trials field was found in eval.yaml.",
            "Set a default or per-task trials value for smoke/reliable/regression modes.",
        )

    found_deterministic = False
    found_llm_rubric = False

    for task_name, block in task_blocks:
        if not task_name:
            add_issue(
                issues,
                "EVAL-008",
                "error",
                eval_path,
                "A task entry is missing a non-empty name.",
                "Give every task a stable, descriptive name.",
            )

        if not TASK_INSTRUCTION_RE.search(block):
            add_issue(
                issues,
                "EVAL-009",
                "error",
                eval_path,
                f"Task `{task_name or '<unnamed>'}` is missing instruction.",
                "Add an instruction field so the agent knows what to do during evaluation.",
            )

        if not TASK_GRADERS_RE.search(block):
            add_issue(
                issues,
                "EVAL-010",
                "error",
                eval_path,
                f"Task `{task_name or '<unnamed>'}` is missing graders.",
                "Add at least one grader under the task.",
            )
            continue

        grader_types = set(GRADER_TYPE_RE.findall(block))
        if not grader_types:
            add_issue(
                issues,
                "EVAL-011",
                "error",
                eval_path,
                f"Task `{task_name or '<unnamed>'}` defines graders but no supported type field was found.",
                "Use supported grader types such as deterministic or llm_rubric.",
            )
        if "deterministic" in grader_types:
            found_deterministic = True
        if "llm_rubric" in grader_types:
            found_llm_rubric = True

    if task_blocks and not found_deterministic:
        add_issue(
            issues,
            "EVAL-012",
            "warn",
            eval_path,
            "No deterministic grader was found across tasks.",
            "Add at least one deterministic grader to validate outcomes, not just qualitative process.",
        )

    if task_blocks and not found_llm_rubric:
        add_issue(
            issues,
            "EVAL-013",
            "advisory",
            eval_path,
            "No llm_rubric grader was found across tasks.",
            "Consider adding a rubric grader later if process quality matters in addition to raw outcomes.",
        )

    return issues


def format_text(issues: list[Issue]) -> str:
    lines: list[str] = []
    for issue in issues:
        lines.append(f"[{issue.severity.upper()}] {issue.rule_id} {issue.file}: {issue.message}")
        lines.append(f"  suggestion: {issue.suggestion}")
        lines.append(f"  docs: {issue.docs_ref}")
    return "\n".join(lines)


def to_json(issues: list[Issue]) -> str:
    errors = sum(1 for issue in issues if issue.severity == "error")
    warnings = sum(1 for issue in issues if issue.severity == "warn")
    advisories = sum(1 for issue in issues if issue.severity == "advisory")
    payload = {
        "ok": errors == 0,
        "summary": {
            "errors": errors,
            "warnings": warnings,
            "advisories": advisories,
        },
        "results": [asdict(issue) for issue in issues],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate skill eval.yaml configuration.")
    parser.add_argument("paths", nargs="*", type=Path, help="skill directories or SKILL.md files")
    parser.add_argument("--path", action="append", dest="extra_paths", type=Path, help="extra skill directory")
    parser.add_argument("--all", action="store_true", help="scan all skill directories under the repository")
    parser.add_argument("--changed", action="store_true", help="scan only changed skill directories from git status")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="output format")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    raw_paths: list[Path] = []
    raw_paths.extend(args.paths)
    raw_paths.extend(args.extra_paths or [])

    selected_modes = sum(bool(mode) for mode in (args.all, args.changed))
    if selected_modes > 1:
        print("Use only one of --all or --changed.", file=sys.stderr)
        return 2

    if args.all:
        skill_dirs = discover_skill_dirs(REPO_ROOT)
    elif args.changed:
        try:
            skill_dirs = discover_changed_skill_dirs(REPO_ROOT)
        except RuntimeError as exc:
            print(str(exc), file=sys.stderr)
            return 3
    elif raw_paths:
        try:
            skill_dirs = [normalize_skill_dir(path) for path in raw_paths]
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
    else:
        print("Specify --all, --changed, or provide at least one --path/path argument.", file=sys.stderr)
        return 2

    deduped: list[Path] = []
    seen: set[Path] = set()
    for skill_dir in skill_dirs:
        if skill_dir in seen:
            continue
        seen.add(skill_dir)
        deduped.append(skill_dir)

    issues: list[Issue] = []
    for skill_dir in deduped:
        if not (skill_dir / SKILL_FILE).is_file():
            continue
        issues.extend(validate_eval_file(skill_dir))

    if args.format == "json":
        print(to_json(issues))
    elif issues:
        print(format_text(issues))

    return 1 if any(issue.severity == "error" for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
