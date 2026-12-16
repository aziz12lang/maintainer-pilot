# Triage methodology

MaintainerPilot deliberately uses small, inspectable rules instead of opaque automated decisions.

## Issue categories

The first matching category in this order is selected: bug, feature request, documentation, question, other. Explicit GitHub labels and title/body keywords are considered. Because keyword matching can be ambiguous, the report includes the matched rule and should be reviewed by a maintainer.

## Priority suggestions

- **High:** an explicit `critical`, `priority: critical`, `priority: high`, or `security` label is present.
- **Medium:** bugs and feature/documentation requests receive a review suggestion at this level.
- **Low:** questions and uncategorized issues start here. Ten or more comments raise a low item to medium to prompt context review.

Priority is not a severity assessment. Missing details in a bug report do not lower its priority, and MaintainerPilot does not decide whether an issue is valid.

## Pull-request readiness

The optional pull-request check flags draft status, an empty description, no requested individual reviewers, and no update for at least 30 days. These are prompts, not merge blockers. Team review policies may differ, and requested teams are not currently counted as individual reviewers.

## Safety and privacy

The tool reads public GitHub issue and pull-request metadata. It does not submit comments, change labels, close issues, approve or merge pull requests, or write to the target repository. Do not provide tokens to third-party copies of the tool; use environment variables and keep tokens out of commits and logs.
