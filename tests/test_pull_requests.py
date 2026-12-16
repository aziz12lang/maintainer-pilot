from datetime import datetime, timezone

import pytest

from maintainer_pilot.pull_requests import check_pull_request, fetch_open_pull_requests


def sample_pr(**overrides):
    pr = {
        "number": 12,
        "title": "Add export support",
        "html_url": "https://github.com/acme/demo/pull/12",
        "user": {"login": "octocat"},
        "draft": False,
        "body": "Adds CSV export. Tests included.",
        "updated_at": "2026-01-01T00:00:00Z",
        "requested_reviewers": [{"login": "maintainer"}],
    }
    pr.update(overrides)
    return pr


def test_ready_pull_request_has_no_basic_flags():
    now = datetime(2026, 1, 2, tzinfo=timezone.utc)
    result = check_pull_request(sample_pr(), now=now)
    assert result.number == 12
    assert result.author == "octocat"
    assert result.age_days == 1
    assert result.findings == (
        "No basic readiness flags detected; a human review is still required.",
    )


def test_incomplete_and_stale_pull_request_is_flagged():
    now = datetime(2026, 3, 5, tzinfo=timezone.utc)
    result = check_pull_request(
        sample_pr(draft=True, body="", requested_reviewers=[]),
        now=now,
    )
    assert result.draft is True
    assert result.age_days >= 30
    assert any("draft" in item.lower() for item in result.findings)
    assert any("description is empty" in item.lower() for item in result.findings)
    assert any("reviewers" in item.lower() for item in result.findings)
    assert any("days" in item.lower() for item in result.findings)


def test_invalid_limit_is_rejected():
    with pytest.raises(ValueError):
        fetch_open_pull_requests("octocat", "demo", limit=0)
