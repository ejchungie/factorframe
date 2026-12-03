# factorframe: notes for coding agents

Public package (MIT). Start with [README.md](README.md) (what it does, quickstart) and
[CODEMAP.md](CODEMAP.md) (every file, where to change what).

## Rules
- **Branches:** `main` (releases), `ai_dev` (agents), `dev` (maintainer). Agents commit only on `ai_dev`;
  merges into `main` use `git merge --no-ff` and happen only on the maintainer's OK.
- **Docs move with code:** a commit that adds, moves, renames or splits a file updates CODEMAP.md; a
  change to a public class or function updates its docstring and, if users see it, the README.
- **Keep it small:** plain functions and dataclasses over deep class trees; files under 300 lines; no
  file, network or database access inside the package.
- **Releases:** SemVer tags `vX.Y.Z` with a CHANGELOG entry; a tag on `main` publishes to PyPI
  (`.github/workflows/publish.yml`). Breaking changes to schemas or public signatures bump the minor
  version while in 0.x.
- **Before every commit:** `pytest` passes (the 5 known `xfail` tests stay `xfail` until fixed), and the
  pre-commit checks pass (gitleaks, nbstripout, and the maintainer's local content check).
- Never commit data files, `.env` files or credentials.

## Facts
- Python 3.13+, Poetry build (`pyproject.toml`), source in `src/factorframe`.
- Tests: `pytest` from the repo root, about 6 s, no network.
