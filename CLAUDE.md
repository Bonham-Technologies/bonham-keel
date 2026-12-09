# CLAUDE.md

Guidance for Claude Code sessions working in this repository.

## What bonham-keel is

The shared base for Bonham's offline Python AI products (Corelata, Coglossa, and later ones of
that shape), distribution `bonham-keel`, import `bonham_keel`. Pre-1.0. The authority is the
CRL-3 plan in the Corelata repository
(`docs/superpowers/plans/2026-12-07-crl-3-shared-foundation-package.md`, rulings `R-CRL3-<n>`).
Jira project `CRL`, ticket CRL-3.

## Layout

| Path | Contents |
| --- | --- |
| `src/bonham_keel/` | the package: `product`, `logs`, `text`, `records` |
| `tests/` | pytest, 95% branch coverage |
| `scripts/check_wheel.sh` | installs a built wheel into a fresh venv with only the core deps and imports it |
| `.github/workflows/` | `ci.yml` (lint, tests 3.12/3.13 × lowest/newest, build, `ci-status`), `release.yml` (a `v*` tag publishes the GitHub release) |

## Commands

Verify: `make lint && make test && make build`.

## Conventions

- The package source never contains a product's name; tests use made-up ones such as `acme`.
- Everything a product would hard-code comes in through a `Product` or a parameter; the package
  reads no global and no environment variable of its own (R-CRL3-12).
- Where the products differ, the shared code takes Coglossa's shape; Corelata's backports are
  added with their tests and Corelata keeps its behaviour through a parameter whose default is
  Coglossa's (R-CRL3-10).
- `import bonham_keel` loads only the core dependencies; modules needing an extra are imported
  by name.
- Records keep their names, field order and (absent) docstrings: the products generate JSON
  schemas from them.
- The version lives in `pyproject.toml`, `src/bonham_keel/__init__.py` and `uv.lock`; the owner
  pushes `v<version>` after merging, and a release is never deleted or re-tagged (R-CRL3-5).
- Commits are signed off (`git commit -s`, DCO); conventional prefixes with the Jira key.
