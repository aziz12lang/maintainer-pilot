# MaintainerPilot

**A local-first, open-source assistant for GitHub repository maintainers.**

MaintainerPilot helps maintainers understand repository health without handing control to an automated bot. It reads public GitHub issues and pull requests, identifies likely issue categories, detects missing bug-report information, and generates a prioritized Markdown triage report.

> MaintainerPilot is advisory: it never posts comments, changes labels, closes issues, merges pull requests, or modifies a repository.

## Features

- Fetch public issues and, optionally, open pull requests using GitHub's public REST API.
- Classify issues into bug, feature request, documentation, question, or other.
- Flag incomplete bug reports (missing reproduction steps, expected/actual behavior, or environment).
- Prioritize reports using transparent, explainable rules.
- Generate a Markdown report suitable for maintainers and project meetings.
- Check pull-request readiness: draft status, missing descriptions, unrequested reviewers, and inactivity.
- Work without an API key for public repositories; optionally use `GITHUB_TOKEN` to increase API limits.
- Local-first: repository data is processed on your machine.

## Quick start

Requires Python 3.10+.

```bash
python -m pip install -e .
maintainer-pilot analyze pallets/flask --output report.md
```

You can also use a full repository URL:

```bash
maintainer-pilot analyze https://github.com/psf/requests --limit 50
```

Set `GITHUB_TOKEN` if you have one (never commit it):

```bash
export GITHUB_TOKEN=your_token
```

Windows PowerShell:

```powershell
$env:GITHUB_TOKEN = "your_token"
```

## Example output

```text
Repository: pallets/flask
Open issues analyzed: 24

Priority  Category       Issue
HIGH      bug            #1234 - Example crash on startup
MEDIUM    feature        #1235 - Add a configuration option
LOW       documentation  #1236 - Clarify installation guide
```

The actual report includes links, classification reasons, and missing-information checks. Add `--include-prs` to append the pull-request checklist.

## Commands

- `maintainer-pilot analyze OWNER/REPO`: analyze open issues and write a report.
- `maintainer-pilot analyze OWNER/REPO --limit 50`: control the maximum number of issues.
- `maintainer-pilot analyze OWNER/REPO --output triage.md`: choose the report path.
- `maintainer-pilot analyze OWNER/REPO --include-prs`: include a pull-request readiness checklist.

## Triage methodology

The category and priority rules are documented in [the triage methodology](docs/triage-methodology.md).

## Responsible use

- Results are heuristic suggestions, not authoritative decisions.
- Always review a report before acting on an issue.
- The tool only performs read requests against GitHub.
- Respect GitHub API rate limits and repository policies.
- Do not put access tokens in command-line arguments, source files, screenshots, or commits.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

Contributions are welcome. Please open an issue to discuss substantial changes before submitting a pull request.

## Roadmap

- [ ] Configurable project-specific triage rules
- [ ] Duplicate-issue similarity suggestions
- [x] Pull request review-readiness checklist
- [x] Scheduled smoke test against a real public repository
- [ ] Export formats beyond Markdown
- [ ] Additional language support

## License

MIT. See [LICENSE](LICENSE).
