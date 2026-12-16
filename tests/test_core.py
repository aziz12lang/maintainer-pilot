from maintainer_pilot.core import (
    build_report,
    classify_issue,
    missing_bug_details,
    parse_repository,
    triage_issue,
)


def test_parse_owner_repo():
    assert parse_repository("octocat/Hello-World") == ("octocat", "Hello-World")


def test_parse_github_url():
    assert parse_repository("https://github.com/psf/requests.git") == ("psf", "requests")


def test_reject_non_github_url():
    try:
        parse_repository("https://example.com/a/b")
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")


def test_bug_classification():
    issue = {"title": "Application crashes on startup", "body": "", "labels": []}
    category, reasons = classify_issue(issue)
    assert category == "bug"
    assert reasons


def test_label_takes_priority():
    issue = {"title": "Please improve this", "body": "", "labels": [{"name": "documentation"}]}
    assert classify_issue(issue)[0] == "documentation"


def test_missing_bug_sections():
    missing = missing_bug_details("Steps to reproduce: run command. Expected behavior: works.")
    assert "steps to reproduce" not in missing
    assert "expected behavior" not in missing
    assert "actual behavior" in missing


def test_triage_and_report():
    issue = {
        "number": 7,
        "title": "Crash on launch",
        "body": "Steps to reproduce: start app. Expected behavior: opens. Actual behavior: crash. Version 1.2",
        "html_url": "https://github.com/acme/demo/issues/7",
        "updated_at": "2026-01-01T00:00:00Z",
        "labels": [],
        "comments": 0,
    }
    item = triage_issue(issue)
    assert item.category == "bug"
    assert item.priority == "MEDIUM"
    report = build_report("acme/demo", [item])
    assert "# MaintainerPilot triage report: acme/demo" in report
    assert "#7" in report
