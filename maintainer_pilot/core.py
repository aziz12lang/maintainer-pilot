"""Read-only GitHub issue analysis and transparent triage heuristics."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

import requests

from maintainer_pilot.pull_requests import PullRequestCheck

API_ROOT = "https://api.github.com"
BUG_TERMS = ("bug", "error", "exception", "crash", "broken", "fails", "failure", "does not work")
FEATURE_TERMS = ("feature", "enhancement", "request", "would be nice", "add support")
DOC_TERMS = ("documentation", "docs", "typo", "readme", "guide", "tutorial")
QUESTION_TERMS = ("how do i", "how can i", "question", "help wanted", "why does")


@dataclass(frozen=True)
class TriageItem:
    number: int
    title: str
    url: str
    category: str
    priority: str
    reasons: tuple[str, ...]
    missing: tuple[str, ...]
    updated_at: str


def parse_repository(value: str) -> tuple[str, str]:
    """Accept OWNER/REPO or a github.com repository URL."""
    value = value.strip().rstrip("/")
    if value.startswith(("http://", "https://")):
        parsed = urlparse(value)
        if parsed.hostname not in {"github.com", "www.github.com"}:
            raise ValueError("Only github.com repository URLs are supported.")
        parts = [part for part in parsed.path.split("/") if part]
        if len(parts) < 2:
            raise ValueError("Repository URL must look like https://github.com/OWNER/REPO.")
        owner, repo = parts[0], parts[1]
    else:
        parts = value.split("/")
        if len(parts) != 2:
            raise ValueError("Repository must be OWNER/REPO.")
        owner, repo = parts
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", owner) or not re.fullmatch(r"[A-Za-z0-9_.-]+", repo):
        raise ValueError("Repository owner or name contains unsupported characters.")
    return owner, repo.removesuffix(".git")


def _contains(text: str, terms: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in terms)


def classify_issue(issue: dict[str, Any]) -> tuple[str, tuple[str, ...]]:
    """Classify an issue with simple, explainable keyword and label rules."""
    labels = {str(label.get("name", "")).lower() for label in issue.get("labels", [])}
    text = f"{issue.get('title', '')}\n{issue.get('body') or ''}"
    checks = [
        ("bug", bool(labels & {"bug", "type: bug"}) or _contains(text, BUG_TERMS)),
        ("feature", bool(labels & {"enhancement", "feature", "feature request"}) or _contains(text, FEATURE_TERMS)),
        ("documentation", bool(labels & {"documentation", "docs"}) or _contains(text, DOC_TERMS)),
        ("question", bool(labels & {"question", "support"}) or _contains(text, QUESTION_TERMS)),
    ]
    matches = [name for name, matched in checks if matched]
    if not matches:
        return "other", ("No matching label or keyword rule; manual review recommended.",)
    category = matches[0]
    return category, (f"Matched the {category} label/keyword rule.",)


def missing_bug_details(body: str | None) -> tuple[str, ...]:
    """Identify common missing sections; this does not judge whether a report is valid."""
    content = (body or "").lower()
    checks = {
        "steps to reproduce": ("steps to reproduce", "reproduction steps", "how to reproduce"),
        "expected behavior": ("expected behavior", "expected result"),
        "actual behavior": ("actual behavior", "actual result"),
        "environment/version": ("version", "environment", "operating system", "python version"),
    }
    return tuple(
        label for label, variants in checks.items()
        if not any(variant in content for variant in variants)
    )


def triage_issue(issue: dict[str, Any]) -> TriageItem:
    category, reasons = classify_issue(issue)
    body = issue.get("body") or ""
    missing = missing_bug_details(body) if category == "bug" else ()
    labels = {str(label.get("name", "")).lower() for label in issue.get("labels", [])}
    reasons_list = list(reasons)
    if labels & {"critical", "priority: critical", "priority: high", "security"}:
        priority = "HIGH"
        reasons_list.append("An explicit high/critical/security label is present.")
    elif category == "bug":
        priority = "MEDIUM"
        reasons_list.append("Bug reports receive medium review priority by default; severity requires maintainer assessment.")
    elif category in {"feature", "documentation"}:
        priority = "MEDIUM"
    else:
        priority = "LOW"
    if issue.get("comments", 0) >= 10 and priority == "LOW":
        reasons_list.append("The issue has substantial discussion; review context before closing.")
        priority = "MEDIUM"
    return TriageItem(
        number=int(issue["number"]),
        title=str(issue.get("title", "(untitled)")),
        url=str(issue.get("html_url", "")),
        category=category,
        priority=priority,
        reasons=tuple(reasons_list),
        missing=missing,
        updated_at=str(issue.get("updated_at", "")),
    )


def fetch_open_issues(owner: str, repo: str, limit: int = 100) -> list[dict[str, Any]]:
    """Fetch open issues (excluding pull requests) from the public GitHub API."""
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    response = requests.get(
        f"{API_ROOT}/repos/{owner}/{repo}/issues",
        params={"state": "open", "per_page": limit, "sort": "updated", "direction": "desc"},
        headers=headers,
        timeout=20,
    )
    if response.status_code == 404:
        raise RuntimeError("Repository not found or not publicly accessible.")
    if response.status_code == 403:
        raise RuntimeError("GitHub API rate limit or access restriction. Set GITHUB_TOKEN and retry.")
    response.raise_for_status()
    data = response.json()
    return [item for item in data if "pull_request" not in item]


def build_report(
    repository: str,
    items: list[TriageItem],
    pull_requests: list[PullRequestCheck] | None = None,
) -> str:
    """Render a stable Markdown report."""
    counts = {name: sum(item.category == name for item in items)
              for name in ("bug", "feature", "documentation", "question", "other")}
    lines = [
        f"# MaintainerPilot triage report: {repository}",
        "",
        "> Generated suggestions only. Review each issue manually; no repository changes were made.",
        "",
        f"- Open issues analyzed: **{len(items)}**",
        f"- High priority: **{sum(item.priority == 'HIGH' for item in items)}**",
        f"- Medium priority: **{sum(item.priority == 'MEDIUM' for item in items)}**",
        f"- Low priority: **{sum(item.priority == 'LOW' for item in items)}**",
        "",
        "## Category summary",
        "",
    ]
    lines.extend(f"- {name.title()}: {count}" for name, count in counts.items())
    lines.extend(["", "## Triage queue", ""])
    ordered = sorted(items, key=lambda item: ({"HIGH": 0, "MEDIUM": 1, "LOW": 2}[item.priority], item.number))
    if not ordered:
        lines.append("No open issues were returned by the GitHub API.")
    for item in ordered:
        lines.extend([
            f"### [{item.priority}] #{item.number} — {item.title}",
            "",
            f"- Category: **{item.category}**",
            f"- Updated: {item.updated_at or 'Unknown'}",
            f"- Link: {item.url}",
            f"- Why: {' '.join(item.reasons)}",
        ])
        if item.missing:
            lines.append(f"- Bug report sections not detected: {', '.join(item.missing)}")
        lines.append("")
    if pull_requests is not None:
        lines.extend(["", "## Pull request readiness", ""])
        lines.append(f"- Open pull requests checked: **{len(pull_requests)}**")
        lines.append("")
        if not pull_requests:
            lines.append("No open pull requests were returned by the GitHub API.")
        for pr in sorted(pull_requests, key=lambda item: (-item.age_days, item.number)):
            lines.extend([
                f"### PR #{pr.number} — {pr.title}",
                "",
                f"- Author: @{pr.author}",
                f"- Draft: {'Yes' if pr.draft else 'No'}",
                f"- Last updated: {pr.updated_at or 'Unknown'} ({pr.age_days} days ago)",
                f"- Link: {pr.url}",
                "- Review checklist:",
            ])
            lines.extend(f"  - {finding}" for finding in pr.findings)
            lines.append("")
    lines.extend([
        "---",
        "Generated by [MaintainerPilot](https://github.com/aziz12lang/maintainer-pilot).",
        "Classification is heuristic and may be wrong. Do not use it as an automatic moderation or security decision.",
        "",
    ])
    return "\n".join(lines)
