# Changelog

All notable changes to MaintainerPilot are documented here.

## [0.1.0] - Unreleased

### Added
- Read-only GitHub open-issue retrieval.
- Explainable heuristic issue categorization.
- Bug-report completeness checks.
- Priority suggestions with human-review caveats.
- Markdown triage report generation.
- Command-line interface.
- Unit tests and GitHub Actions CI.
- Contribution and issue-reporting templates.

### Notes
- This is an early development release.
- Classification is heuristic and may be incorrect.
- No repository writes or automated moderation are performed.


## Unreleased

- Add optional open pull-request readiness checks for draft status, missing descriptions, reviewer requests, and inactivity.
- Add automated tests for pull-request checks.
- Handle GitHub HTTP request failures cleanly in the CLI.
