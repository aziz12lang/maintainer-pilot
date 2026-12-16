"""Command-line interface for MaintainerPilot."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from maintainer_pilot.core import build_report, fetch_open_issues, parse_repository, triage_issue


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="maintainer-pilot",
        description="Read-only GitHub issue triage assistant for open-source maintainers.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    analyze = subparsers.add_parser("analyze", help="Analyze open issues in a GitHub repository.")
    analyze.add_argument("repository", help="OWNER/REPO or a GitHub repository URL.")
    analyze.add_argument("--limit", type=int, default=100, help="Maximum issues to inspect (1-100).")
    analyze.add_argument("--output", default="maintainer-pilot-report.md", help="Markdown report path.")
    return parser


def main() -> None:
    args = make_parser().parse_args()
    try:
        owner, repo = parse_repository(args.repository)
        issues = fetch_open_issues(owner, repo, args.limit)
        items = [triage_issue(issue) for issue in issues]
        report = build_report(f"{owner}/{repo}", items)
        output = Path(args.output)
        output.write_text(report, encoding="utf-8")
        print(f"Analyzed {len(items)} open issues from {owner}/{repo}.")
        print(f"Report saved to: {output.resolve()}")
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
