#!/usr/bin/env python3
"""Validate Agent Skill content with lightweight heuristic checks.

Usage:
  python3 scripts/skill_validate.py --all
  python3 scripts/skill_validate.py --changed
  python3 scripts/skill_validate.py --path path/to/skill
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path

from skill_lint import (
    EXECUTE_HEADING_RE,
    NOT_USE_HEADING_RE,
    REPO_ROOT,
    SKILL_FILE,
    USE_HEADING_RE,
    Issue,
    discover_changed_skill_dirs,
    discover_skill_dirs,
    normalize_skill_dir,
    parse_frontmatter,
    read_text,
    relpath,
)

TRIGGER_WORD_RE = re.compile(
    r"(?i)(use when|when the user|for |to |suitable for|applicable to|used for|"
    r"适用于|用于|当用户|需要|用于处理|用于生成|用于审核|用于创建|用于修复)"
)
NEGATIVE_GUIDANCE_RE = re.compile(
    r"(?i)(do not use|avoid using|not for|不适用|不要用于|不要使用|不适合)"
)
EXTERNALIZATION_RE = re.compile(r"(?i)(references/|assets/|scripts/|evals/|adapters/)")
ORDERED_STEP_RE = re.compile(r"(?im)^\s*(?:\d+[.)]|step\s+\d+|步骤\s*\d+)")
FLOW_MARKER_RE = re.compile(r"(?:->|→|↓|=>|1️⃣|2️⃣|3️⃣|4️⃣|5️⃣)")
HEADING_LINE_RE = re.compile(r"(?m)^\s{0,3}#{1,6}\s*(.+?)\s*$")

USE_KEYWORDS = ("when to use", "触发方式", "触发场景", "适用场景", "使用场景")
EXECUTE_KEYWORDS = ("how to execute", "完整流程", "执行流程", "操作流程", "步骤", "step by step")
NOT_USE_KEYWORDS = ("when not to use", "不适用", "不要使用", "何时不要使用")


def docs_ref() -> str:
    return "docs/VALIDATE-V1.md"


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


def extract_section(body: str, keywords: tuple[str, ...]) -> str:
    headings = list(HEADING_LINE_RE.finditer(body))
    lowered = tuple(keyword.lower() for keyword in keywords)
    for idx, heading in enumerate(headings):
        title = heading.group(1).strip()
        title_lower = title.lower()
        if not any(keyword in title_lower for keyword in lowered):
            continue
        start = heading.end()
        end = headings[idx + 1].start() if idx + 1 < len(headings) else len(body)
        return body[start:end].strip()
    return ""


def count_list_like_lines(text: str) -> int:
    return sum(
        1
        for line in text.splitlines()
        if re.match(r"^\s*(?:[-*]|\d+[.)]|✅|❌|✏️|•)", line.strip())
    )


def validate_skill_dir(skill_dir: Path) -> list[Issue]:
    issues: list[Issue] = []
    skill_path = skill_dir / SKILL_FILE
    if not skill_path.is_file():
        return issues

    frontmatter, body = parse_frontmatter(skill_path)
    if frontmatter is None:
        return issues

    text = read_text(skill_path)
    description = frontmatter.get("description", "").strip()
    use_section = extract_section(body, USE_KEYWORDS)
    execute_section = extract_section(body, EXECUTE_KEYWORDS)
    not_use_section = extract_section(body, NOT_USE_KEYWORDS)

    if description and not TRIGGER_WORD_RE.search(description):
        add_issue(
            issues,
            "VALIDATE-001",
            "warn",
            skill_path,
            "Description does not clearly express trigger situations or intended use cases.",
            "Rewrite the description to say when the skill should trigger and what concrete scenario it serves.",
        )

    if use_section:
        compact_len = len(re.sub(r"\s+", "", use_section))
        list_lines = count_list_like_lines(use_section)
        if compact_len < 60 and list_lines < 2:
            add_issue(
                issues,
                "VALIDATE-002",
                "warn",
                skill_path,
                "Usage section exists but is too thin to define clear trigger boundaries.",
                "Expand the usage section with concrete bullets, examples, or adjacent trigger scenarios.",
            )

    if execute_section and not (ORDERED_STEP_RE.search(execute_section) or FLOW_MARKER_RE.search(execute_section)):
        add_issue(
            issues,
            "VALIDATE-003",
            "warn",
            skill_path,
            "Execution section exists but does not show a clear ordered flow.",
            "Add numbered steps, flow markers, or explicit branching so the agent does not need to guess sequence.",
        )

    line_count = len(text.splitlines())
    if line_count > 250 and not EXTERNALIZATION_RE.search(text):
        add_issue(
            issues,
            "VALIDATE-004",
            "warn",
            skill_path,
            "Large SKILL.md does not appear to offload detail into references/, assets/, scripts/, or similar folders.",
            "Split bulky examples, templates, and deterministic operations into external files for progressive disclosure.",
        )

    if not_use_section:
        compact_len = len(re.sub(r"\s+", "", not_use_section))
        if compact_len < 30 and not NEGATIVE_GUIDANCE_RE.search(not_use_section):
            add_issue(
                issues,
                "VALIDATE-005",
                "warn",
                skill_path,
                "Negative-trigger guidance exists but is too thin to meaningfully reduce false positives.",
                "Add explicit 'do not use' examples or adjacent scenarios that should not trigger this skill.",
            )

    if use_section and execute_section:
        use_has_bullets = count_list_like_lines(use_section) >= 2 or bool(USE_HEADING_RE.search(body))
        exec_has_steps = bool(ORDERED_STEP_RE.search(execute_section) or FLOW_MARKER_RE.search(execute_section))
        if use_has_bullets and not exec_has_steps:
            add_issue(
                issues,
                "VALIDATE-006",
                "warn",
                skill_path,
                "Skill explains trigger scenarios but still leaves execution ordering ambiguous.",
                "Mirror the clarity of the usage section with an equally explicit execution procedure.",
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
    parser = argparse.ArgumentParser(description="Validate skill content with heuristic V1 checks.")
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
        issues.extend(validate_skill_dir(skill_dir))

    if args.format == "json":
        print(to_json(issues))
    elif issues:
        print(format_text(issues))

    return 1 if any(issue.severity == "error" for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
