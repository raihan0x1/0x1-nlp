# Development

## Setup and tests

```bash
git clone https://github.com/raihan0x1/0x1-nlp.git
cd 0x1-nlp
pip install -e ".[dev]"
pytest
python examples/demo_features.py    # prints every step with sample text
```

For a pull request, add tests for new behavior and update the docs.

## Build

```bash
uv run --locked --extra dev python -m build
uv run --locked --extra dev twine check dist/*
```

## Release

On `main`, add release notes under `[Unreleased]` in `CHANGELOG.md`, or let the helper use commit subjects since the last release tag.

```bash
make release-version                 # defaults to patch
git diff
git add pyproject.toml uv.lock ox1nlp/__init__.py CHANGELOG.md
git commit -m "chore(release): bump version"
git push origin main
```

Use `make release-version BUMP=minor`, `BUMP=major`, or `BUMP=X.Y.Z` to choose a version. GitHub Actions tests and builds the new version, publishes it through PyPI Trusted Publishing, and creates the GitHub release. A version that is already on PyPI is skipped.
