# Contributing

Thanks for considering a contribution to MaintainerPilot.

## Before opening a pull request

1. Search existing issues and pull requests.
2. For substantial changes, open an issue to discuss the approach.
3. Keep the tool read-only: do not add automatic issue closing, commenting, labeling, or merging without a separate, explicit design discussion and opt-in safeguards.
4. Add or update tests for behavior changes.
5. Update the README when user-facing behavior changes.

## Local development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check maintainer_pilot tests
```

## Pull request checklist

- [ ] Tests pass locally.
- [ ] New behavior has tests.
- [ ] Documentation is updated.
- [ ] No secrets or personal access tokens are committed.
- [ ] The change preserves read-only behavior.
