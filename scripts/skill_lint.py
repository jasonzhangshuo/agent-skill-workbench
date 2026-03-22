#!/usr/bin/env python3
"""Lint Agent Skill directories with deterministic V1 checks.

Usage:
  python3 scripts/skill_lint.py --all
  python3 scripts/skill_lint.py --path path/to/skill
  python3 scripts/skill_lint.py path/to/skill path/to/other-skill
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_FILE = "SKILL.md"
DEFAULT_MAX_SKILL_LINES = 500
DEFAULT_MAX_CODEBLOCK_LINES = 40
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TOP_LEVEL_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):\s*(.*)$")
CODE_FENCE_RE = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
LOCAL_PATH_RE = re.compile(
    r"^(?:\./|\.\./|assets/|references/|scripts/|docs/|evals/|adapters/|templates/|fixtures/|skills/).+"
)
FILE_WITH_KNOWN_EXT_RE = re.compile(
    r"^[A-Za-z0-9_\-./]+\.(?:md|txt|json|yaml|yml|py|sh|js|ts|tsx|jsx|html|css)$",
    re.IGNORECASE,
)
GENERIC_DESC_RE = re.compile(
    r"(?i)(万能|包打天下|所有场景|任何任务|一切任务|everything|anything|all tasks|all scenarios|universal)"
)
USE_HEADING_RE = re.compile(
    r"(?im)^\s{0,3}#{1,6}\s*(when to use|触发方式|触发场景|适用场景|使用场景)(?:\b|[:：（(]|$)"
)
EXECUTE_HEADING_RE = re.compile(
    r"(?im)^\s{0,3}#{1,6}\s*(how to execute|完整流程|执行流程|操作流程|步骤|step by step)(?:\b|[:：（(]|$)"
)
NOT_USE_HEADING_RE = re.compile(
    r"(?im)^\s{0,3}#{1,6}\s*(when not to use|不适用场景|不适用|不要使用|何时不要使用)(?:\b|[:：（(]|$)"
)


@dataclass
class Issue:
    rule_id: str
    severity: str
    file: str
    message: str
    suggestion: str
    docs_ref: str


def docs_ref_for(rule_id: str) -> str:
    if rule_id.startswith(("STRUCT-", "META-", "REF-", "CONTENT-")):
        return "docs/RULESET-V1.md"
    return "docs/CLI-SPEC.md"


def relpath(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def discover_skill_dirs(root: Path) -> list[Path]:
    return sorted(path.parent for path in root.rglob(SKILL_FILE))


def find_containing_skill_dir(path: Path) -> Path | None:
    candidate = path.resolve()
    current = candidate if candidate.is_dir() else candidate.parent

    while True:
        if (current / SKILL_FILE).is_file():
            return current
        if current == REPO_ROOT:
            return None
        if REPO_ROOT not in current.parents:
            return None
        current = current.parent


def discover_changed_skill_dirs(root: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            "--changed requires a git working tree. Use --all or --path instead."
        )

    skill_dirs: list[Path] = []
    for raw_line in result.stdout.splitlines():
        if not raw_line:
            continue
        raw_path = raw_line[3:]
        if " -> " in raw_path:
            raw_path = raw_path.split(" -> ", 1)[1]
        candidate = (root / raw_path).resolve()
        skill_dir = find_containing_skill_dir(candidate)
        if skill_dir is not None:
            skill_dirs.append(skill_dir)
    return sorted(skill_dirs)


def normalize_skill_dir(raw_path: Path) -> Path:
    path = raw_path if raw_path.is_absolute() else (REPO_ROOT / raw_path)
    path = path.resolve()
    if path.is_file():
        if path.name != SKILL_FILE:
            raise ValueError(f"file is not {SKILL_FILE}: {raw_path}")
        return path.parent
    return path


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def parse_frontmatter(skill_path: Path) -> tuple[dict[str, str] | None, str]:
    text = read_text(skill_path)
    if not text.startswith("---\n"):
        return None, text

    end = text.find("\n---", 4)
    if end == -1:
        return None, text

    block = text[4:end].splitlines()
    body = text[end + 4 :].lstrip("\n")
    data: dict[str, str] = {}
    for line in block:
        match = TOP_LEVEL_KEY_RE.match(line.strip())
        if not match:
            continue
        key, value = match.groups()
        data[key] = value.strip().strip("'\"")
    return data, body


def looks_like_local_path(candidate: str) -> bool:
    value = candidate.strip()
    if not value or " " in value:
        return False
    if value.startswith(("http://", "https://", "mailto:", "#", "/")):
        return False
    if value.startswith(("--", "$", "~")):
        return False
    if "/" in value:
        return bool(LOCAL_PATH_RE.match(value) or FILE_WITH_KNOWN_EXT_RE.match(value))
    return bool(FILE_WITH_KNOWN_EXT_RE.match(value))


def collect_referenced_paths(text: str) -> set[str]:
    paths: set[str] = set()

    for match in MARKDOWN_LINK_RE.findall(text):
        candidate = match.strip()
        if looks_like_local_path(candidate):
            paths.add(candidate)

    for match in INLINE_CODE_RE.findall(text):
        candidate = match.strip()
        if looks_like_local_path(candidate):
            paths.add(candidate)

    return paths


def has_required_section(body: str, heading_re: re.Pattern[str]) -> bool:
    return bool(heading_re.search(body))


def longest_codeblock_lines(body: str) -> int:
    longest = 0
    for block in CODE_FENCE_RE.findall(body):
        longest = max(longest, len(block.splitlines()))
    return longest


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
            docs_ref=docs_ref_for(rule_id),
        )
    )


def lint_skill_dir(skill_dir: Path) -> list[Issue]:
    issues: list[Issue] = []
    skill_path = skill_dir / SKILL_FILE

    if not skill_path.is_file():
        add_issue(
            issues,
            "STRUCT-001",
            "error",
            skill_dir / SKILL_FILE,
            f"Missing required {SKILL_FILE} in skill root.",
            f"Create {SKILL_FILE} in the skill directory.",
        )
        return issues

    frontmatter, body = parse_frontmatter(skill_path)
    text = read_text(skill_path)

    if frontmatter is None:
        add_issue(
            issues,
            "META-001",
            "error",
            skill_path,
            "Missing valid frontmatter block.",
            "Add a top-level frontmatter block delimited by --- lines.",
        )
        return issues

    name = frontmatter.get("name", "").strip()
    description = frontmatter.get("description", "").strip()

    if not name:
        add_issue(
            issues,
            "META-002",
            "error",
            skill_path,
            "Missing required frontmatter field: name.",
            "Add a non-empty name field to SKILL.md frontmatter.",
        )
    if not description:
        add_issue(
            issues,
            "META-003",
            "error",
            skill_path,
            "Missing required frontmatter field: description.",
            "Add a non-empty description field to SKILL.md frontmatter.",
        )

    if name and name != skill_dir.name:
        add_issue(
            issues,
            "META-004",
            "error",
            skill_path,
            f"Frontmatter name '{name}' does not match directory name '{skill_dir.name}'.",
            "Rename the directory or the frontmatter name so they match exactly.",
        )

    if name and not NAME_RE.match(name):
        add_issue(
            issues,
            "META-005",
            "error",
            skill_path,
            "Skill name should use lowercase letters, numbers, and single hyphens only.",
            "Rename the skill to a discoverable slug such as my-skill-name.",
        )

    for ref in sorted(collect_referenced_paths(text)):
        path_part = ref.split("#", 1)[0]
        target = (skill_dir / path_part).resolve()
        if not target.exists():
            add_issue(
                issues,
                "REF-001",
                "error",
                skill_path,
                f"Referenced local path does not exist: {ref}",
                "Fix the relative path or add the referenced file.",
            )

    if not has_required_section(body, USE_HEADING_RE):
        add_issue(
            issues,
            "CONTENT-001",
            "error",
            skill_path,
            "Missing required usage section such as 'When to use' or an equivalent heading.",
            "Add a dedicated section that explains when this skill should trigger.",
        )

    if not has_required_section(body, EXECUTE_HEADING_RE):
        add_issue(
            issues,
            "CONTENT-002",
            "error",
            skill_path,
            "Missing required execution section such as 'How to execute' or an equivalent heading.",
            "Add a dedicated section with a step-by-step execution flow.",
        )

    if not has_required_section(body, NOT_USE_HEADING_RE):
        add_issue(
            issues,
            "CONTENT-101",
            "warn",
            skill_path,
            "Missing a 'When not to use' section or equivalent negative trigger guidance.",
            "Add adjacent non-trigger scenarios to reduce false positives.",
        )

    line_count = len(text.splitlines())
    if line_count > DEFAULT_MAX_SKILL_LINES:
        add_issue(
            issues,
            "CONTENT-102",
            "warn",
            skill_path,
            f"SKILL.md is {line_count} lines, above the recommended {DEFAULT_MAX_SKILL_LINES}-line threshold.",
            "Move dense details into references/, assets/, or scripts/ for progressive disclosure.",
        )

    if description and GENERIC_DESC_RE.search(description):
        add_issue(
            issues,
            "CONTENT-103",
            "warn",
            skill_path,
            "Description looks overly broad and may trigger in unrelated scenarios.",
            "Rewrite the description to mention specific trigger situations and non-trigger neighbors.",
        )

    longest_codeblock = longest_codeblock_lines(body)
    if longest_codeblock > DEFAULT_MAX_CODEBLOCK_LINES:
        add_issue(
            issues,
            "CONTENT-104",
            "warn",
            skill_path,
            f"Longest code block is {longest_codeblock} lines, which is heavier than the recommended {DEFAULT_MAX_CODEBLOCK_LINES}-line limit.",
            "Move large code or template bodies into assets/ or references/ and point to them from SKILL.md.",
        )

    return issues


def format_text(issues: list[Issue]) -> str:
    lines: list[str] = []
    for issue in issues:
        lines.append(
            f"[{issue.severity.upper()}] {issue.rule_id} {issue.file}: {issue.message}"
        )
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
    parser = argparse.ArgumentParser(description="Lint skill directories with deterministic V1 checks.")
    parser.add_argument("paths", nargs="*", type=Path, help="skill directories or SKILL.md files")
    parser.add_argument("--path", action="append", dest="extra_paths", type=Path, help="extra skill directory")
    parser.add_argument("--all", action="store_true", help="scan all skill directories under the repository")
    parser.add_argument(
        "--changed",
        action="store_true",
        help="scan only skill directories touched in current git status",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="output format",
    )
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
        issues.extend(lint_skill_dir(skill_dir))

    if args.format == "json":
        print(to_json(issues))
    elif issues:
        print(format_text(issues))

    return 1 if any(issue.severity == "error" for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
