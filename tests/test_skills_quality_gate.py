from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        list(args),
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class SkillsQualityGateTests(unittest.TestCase):
    def test_skill_init_creates_full_scaffold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "demo-skill"
            result = run(
                "python3",
                "scripts/skill_init.py",
                "--path",
                str(skill_dir),
                "--purpose",
                "a structured review workflow",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((skill_dir / "SKILL.md").is_file())
            self.assertTrue((skill_dir / "references" / "overview.md").is_file())
            self.assertTrue((skill_dir / "assets" / "output-template.md").is_file())
            self.assertTrue((skill_dir / "eval.yaml").is_file())
            self.assertTrue((skill_dir / "fixtures" / "input.txt").is_file())
            self.assertTrue((skill_dir / "graders" / "check-output.sh").is_file())

    def test_generated_skill_passes_lint_validate_and_eval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "demo-skill"
            init_result = run(
                "python3",
                "scripts/skill_init.py",
                "--path",
                str(skill_dir),
                "--purpose",
                "a structured review workflow",
            )
            self.assertEqual(init_result.returncode, 0, init_result.stderr)

            lint_result = run("python3", "scripts/skill_lint.py", "--path", str(skill_dir))
            self.assertEqual(lint_result.returncode, 0, lint_result.stdout + lint_result.stderr)

            validate_result = run("python3", "scripts/skill_validate.py", "--path", str(skill_dir))
            self.assertEqual(validate_result.returncode, 0, validate_result.stdout + validate_result.stderr)

            eval_result = run("python3", "scripts/skill_eval.py", "--path", str(skill_dir))
            self.assertEqual(eval_result.returncode, 0, eval_result.stdout + eval_result.stderr)

    def test_skill_lint_reports_missing_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "broken-skill"
            skill_dir.mkdir(parents=True, exist_ok=True)
            (skill_dir / "SKILL.md").write_text("# Broken Skill\n", encoding="utf-8")

            result = run("python3", "scripts/skill_lint.py", "--path", str(skill_dir), "--format", "json")
            self.assertEqual(result.returncode, 1)
            payload = json.loads(result.stdout)
            rule_ids = {item["rule_id"] for item in payload["results"]}
            self.assertIn("META-001", rule_ids)

    def test_skill_eval_warns_when_eval_yaml_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "warn-skill"
            skill_dir.mkdir(parents=True, exist_ok=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: warn-skill\ndescription: Use when the user needs a structured workflow.\n---\n\n"
                "# Warn Skill\n\n## When To Use\n- Use it for structured work.\n\n"
                "## When Not To Use\n- Do not use it for unrelated work.\n\n"
                "## How To Execute\n1. Read input.\n2. Produce output.\n",
                encoding="utf-8",
            )

            result = run("python3", "scripts/skill_eval.py", "--path", str(skill_dir), "--format", "json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            rule_ids = {item["rule_id"] for item in payload["results"]}
            self.assertIn("EVAL-001", rule_ids)


if __name__ == "__main__":
    unittest.main()
