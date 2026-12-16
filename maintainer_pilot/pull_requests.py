"""Read-only pull-request readiness checks."""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import requests

API_ROOT = "https://api.github.com"


@dataclass(frozen=True)
class PullRequestCheck:
    number: int
    title: str
    url: str
    author: str
    draft: bool
    updated_at: str
    age_days: int
    findings: tuple[str, ...]


def fetch_open_pull_requests(owner: str, repo: str, limit: int = 100) -> list[dict[str, Any]]:
    """Fetch open pull requests from GitHub without changing repository state."""
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    response = requests.get(
        f"{API_ROOT}/repos/{owner}/{repo}/pulls",
        params={"state": "open", "per_page": limit, "sort": "updated", "direction": "desc"},
        headers=headers,
        timeout=20,
    )
    if response.status_code == 404:
        raise RuntimeError("Repository not found or not publicly accessible.")
    if response.status_code == 403:
        raise RuntimeError("GitHub API rate limit or access restriction. Set GITHUB_TOKEN and retry.")
    response.raise_for_status()
    return response.json()


def check_pull_request(pr: dict[str, Any], now: datetime | None = None) -> PullRequestCheck:
    """Create a transparent checklist; findings are prompts for human review, not blockers."""
    current = now or datetime.now(timezone.utc)
    updated = str(pr.get("updated_at") or "")
    age_days = 0
    if updated:
        try:
            parsed = datetime.fromisoformat(updated.replace("Z", "+00:00"))
            age_days = max(0, (current - parsed).days)
        except ValueError:
            age_days = 0

    findings: list[str] = []
    if pr.get("draft"):
        findings.append("Still marked as draft; confirm whether it is ready for review.")
    if not (pr.get("body") or "").strip():
        findings.append("Description is empty; add context, motivation, and testing notes.")
    if not pr.get("requested_reviewers"):
        findings.append("No individual reviewers are currently requested.")
    if age_days >= 30:
        findings.append(f"Not updated for {age_days} days; check whether it is still active.")
    if not findings:
        findings.append("No basic readiness flags detected; a human review is still required.")

    user = pr.get("user") or {}
    return PullRequestCheck(
        number=int(pr["number"]),
        title=str(pr.get("title") or "(untitled)"),
        url=str(pr.get("html_url") or ""),
        author=str(user.get("login") or "unknown"),
        draft=bool(pr.get("draft")),
        updated_at=updated,
        age_days=age_days,
        findings=tuple(findings),
    )
