# 0x1-nlp

Python package (`ox1nlp`) for Indonesian natural language preprocessing (`>=3.10`, MIT).

## Commands
- Test: `.venv/bin/pytest` (or `uv run pytest`)
- Build wheel/sdist: `uv run python -m build`
- Bump release version: `make release-version BUMP=patch` (`scripts/release_version.py` + `uv lock`)

## Map
- `ox1nlp/` — public preprocessing modules, typed interfaces (`py.typed`), and bundled `datasets/*.{csv,json}`
- `tests/` — `pytest` suite (`test_*.py`)
- `scripts/` — release automation
- [CODING_STANDARDS.md](CODING_STANDARDS.md) — review-time judgement standards
- [docs/agents/tracker.md](docs/agents/tracker.md) — GitHub Issues workflow (`raihan0x1/0x1-nlp`)

## Repo Rules
- Keep package data paths in sync with `pyproject.toml` (`[tool.setuptools.package-data]`) whenever adding or renaming files under `ox1nlp/datasets/`.
- Preserve Python `>=3.10` compatibility and `py.typed` type annotations across public APIs.
