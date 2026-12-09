# Contributing to bonham-keel

Thanks for helping! This package is shared by several products, so a change here reaches all of
them: keep pull requests small and say in the description which products it affects.

## Setup

Python 3.12 (3.13 is tested too) with [uv](https://docs.astral.sh/uv/).

```sh
uv sync
```

## Before you open a PR

```sh
make lint && make test && make build
```

- `make lint`: `ruff check` and `ruff format --check`.
- `make test`: pytest with 95% branch coverage and every warning an error.
- `make build`: the wheel and sdist, then an install of the wheel into a fresh environment with
  only the core dependencies and an import check.

CI runs the tests on Python 3.12 and 3.13, each against the lowest declared versions of the
direct dependencies and against the newest; the aggregate `ci-status` check must pass.

- The package names no product and reads no global or environment variable of its own: what a
  product would hard-code comes in through `Product` or a parameter.
- Where the products differ, the shared code takes the lead product's shape and the other keeps
  its behaviour through a parameter whose default is the lead's (R-CRL3-10 of the CRL-3 plan).
- Never change a record's name, field order or description without a minor release: the
  products generate JSON schemas from them.
- Never add a `DeprecationWarning` in a patch release: both products run with warnings as errors.
- Conventional-commit style titles (`feat:`, `fix:`, `docs:`, `chore:`) with the Jira key when
  there is one, and a line in `CHANGELOG.md` under "Unreleased".
- `main` is protected: open a pull request, wait for `ci-status`, and squash-merge.

## Developer Certificate of Origin

Every commit needs a `Signed-off-by: Name <email>` line with the same name and email as the
commit's author; `git commit -s` adds it from your git config. The sign-off certifies the
[Developer Certificate of Origin](https://developercertificate.org/). The DCO check on each
pull request enforces it for every contributor who is not a verified member of the
Bonham-Technologies organisation. `git commit --amend -s` signs off the last commit, and
`git rebase --signoff HEAD~N` the last N. Contributions are accepted under the Apache License 2.0
(see `LICENSE`).
