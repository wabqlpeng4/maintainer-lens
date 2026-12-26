#!/usr/bin/env python3
"""Maintainer Lens: a zero-dependency open-source readiness checker.

Point it at a local repository directory and it reports which of the
usual maintainer basics are present (README, license, contribution
guide, security policy, issue/PR templates, CI, tests, changelog),
with a score and concrete next steps for whatever is missing.

Usage:
    python3 maintainer_lens.py [PATH] [--json] [--min-score N]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Each check: (id, label, candidate paths/globs, weight, suggestion)
CHECKS = [
    ("readme", "README", ["README*", "readme*"], 20,
     "Add a README that says what the project does, how to install it, "
     "and shows a minimal example."),
    ("license", "License", ["LICENSE*", "LICENCE*", "COPYING*"], 15,
     "Add a license file (e.g. MIT or Apache-2.0) so others know how "
     "they may use the code."),
    ("contributing", "Contribution guide",
     ["CONTRIBUTING*", ".github/CONTRIBUTING*", "docs/CONTRIBUTING*"], 10,
     "Add CONTRIBUTING.md explaining how to set up, test, and submit "
     "changes."),
    ("code_of_conduct", "Code of conduct",
     ["CODE_OF_CONDUCT*", ".github/CODE_OF_CONDUCT*"], 5,
     "Add a short CODE_OF_CONDUCT.md so contributors know the ground "
     "rules."),
    ("security", "Security policy",
     ["SECURITY*", ".github/SECURITY*", "docs/SECURITY*"], 10,
     "Add SECURITY.md telling reporters how to disclose vulnerabilities "
     "privately."),
    ("issue_templates", "Issue templates",
     [".github/ISSUE_TEMPLATE/*", ".github/issue_template*"], 10,
     "Add .github/ISSUE_TEMPLATE/ forms so bug reports arrive with the "
     "details you need."),
    ("pr_template", "Pull request template",
     [".github/pull_request_template*",
      ".github/PULL_REQUEST_TEMPLATE*",
      "docs/pull_request_template*"], 5,
     "Add a pull request template with a short checklist."),
    ("ci", "CI workflow",
     [".github/workflows/*.yml", ".github/workflows/*.yaml",
      ".gitlab-ci.yml", ".circleci/config.yml"], 10,
     "Add a CI workflow that runs the test suite on every pull request."),
    ("tests", "Tests",
     ["tests/*", "test/*", "spec/*", "**/test_*.py", "**/*_test.go",
      "**/*.test.js", "**/*.test.ts"], 10,
     "Add automated tests and document how to run them."),
    ("changelog", "Changelog",
     ["CHANGELOG*", "HISTORY*", "NEWS*", "releases/*"], 5,
     "Keep a CHANGELOG.md so users can see what changed in each release."),
]


def _exists(root: Path, patterns: list[str]) -> bool:
    for pattern in patterns:
        if any(root.glob(pattern)):
            return True
    return False


def check_repo(root: str | Path) -> dict:
    """Score the repository at *root* and return a report dict."""
    root = Path(root)
    if not root.is_dir():
        raise NotADirectoryError(f"not a directory: {root}")

    results = []
    score = 0
    max_score = 0
    for check_id, label, patterns, weight, suggestion in CHECKS:
        present = _exists(root, patterns)
        max_score += weight
        if present:
            score += weight
        results.append({
            "id": check_id,
            "label": label,
            "present": present,
            "weight": weight,
            "suggestion": None if present else suggestion,
        })

    percent = round(100 * score / max_score) if max_score else 0
    if percent >= 90:
        grade = "maintainer-ready"
    elif percent >= 70:
        grade = "solid, a few gaps"
    elif percent >= 40:
        grade = "getting there"
    else:
        grade = "early days"

    return {
        "path": str(root),
        "score": score,
        "max_score": max_score,
        "percent": percent,
        "grade": grade,
        "checks": results,
        "missing": [r["id"] for r in results if not r["present"]],
    }


def format_report(report: dict) -> str:
    lines = [
        f"Maintainer Lens: {report['path']}",
        f"Score: {report['score']}/{report['max_score']} "
        f"({report['percent']}%) - {report['grade']}",
        "",
    ]
    for check in report["checks"]:
        mark = "ok " if check["present"] else "MISS"
        lines.append(f"[{mark}] {check['label']} ({check['weight']} pts)")
        if check["suggestion"]:
            lines.append(f"       -> {check['suggestion']}")
    if not report["missing"]:
        lines.append("")
        lines.append("Nothing missing. Nice work, maintainer.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check a local repository for open-source "
                    "maintainer basics.")
    parser.add_argument("path", nargs="?", default=".",
                        help="repository directory (default: current)")
    parser.add_argument("--json", action="store_true",
                        help="print the report as JSON")
    parser.add_argument("--min-score", type=int, default=0,
                        help="exit non-zero if the percent score is "
                             "below this value")
    args = parser.parse_args(argv)

    try:
        report = check_repo(args.path)
    except NotADirectoryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_report(report))

    return 1 if report["percent"] < args.min_score else 0


if __name__ == "__main__":
    raise SystemExit(main())
