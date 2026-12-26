import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "maintainer_lens", ROOT / "maintainer_lens.py")
ml = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ml)


def make_repo(base: Path, files: list[str]) -> Path:
    for name in files:
        path = base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("placeholder\n", encoding="utf-8")
    return base


class CheckRepoTests(unittest.TestCase):
    def test_empty_repo_scores_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = ml.check_repo(tmp)
        self.assertEqual(report["score"], 0)
        self.assertEqual(report["percent"], 0)
        self.assertEqual(len(report["missing"]), len(ml.CHECKS))

    def test_full_repo_scores_100(self):
        files = [
            "README.md", "LICENSE", "CONTRIBUTING.md",
            "CODE_OF_CONDUCT.md", "SECURITY.md",
            ".github/ISSUE_TEMPLATE/bug_report.md",
            ".github/pull_request_template.md",
            ".github/workflows/ci.yml",
            "tests/test_example.py", "CHANGELOG.md",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            report = ml.check_repo(make_repo(Path(tmp), files))
        self.assertEqual(report["percent"], 100)
        self.assertEqual(report["missing"], [])
        self.assertEqual(report["grade"], "maintainer-ready")

    def test_partial_repo_reports_suggestions(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = ml.check_repo(
                make_repo(Path(tmp), ["README.md", "LICENSE"]))
        self.assertIn("ci", report["missing"])
        ci = next(c for c in report["checks"] if c["id"] == "ci")
        self.assertFalse(ci["present"])
        self.assertTrue(ci["suggestion"])

    def test_missing_directory_raises(self):
        with self.assertRaises(NotADirectoryError):
            ml.check_repo("/nonexistent/path/for/maintainer-lens")

    def test_this_repository_is_maintainer_ready(self):
        report = ml.check_repo(ROOT)
        self.assertEqual(report["percent"], 100, report["missing"])


class CliTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(ROOT / "maintainer_lens.py"), *args],
            capture_output=True, text=True, check=False)

    def test_json_output(self):
        result = self.run_cli(str(ROOT), "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["percent"], 100)

    def test_min_score_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli(tmp, "--min-score", "50")
        self.assertEqual(result.returncode, 1)

    def test_bad_path_exit_code(self):
        result = self.run_cli("/nonexistent/path/for/maintainer-lens")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
