# bonham-keel

The shared base for Bonham Technologies' offline Python AI products (a model-driven engine with
a database, a worker, an API and a web app, installed on an air-gapped network). Code those
products copied from each other moves here in small slices, so a fix lands once instead of
twice. It is not a base for every Bonham repository.

The plan that governs it is ticket CRL-3; the rulings this repository cites are named
`R-CRL3-<n>` there. The package itself never names a product: each one passes a `Product` in.

**Pre-1.0.** The API moves with every phase of that plan; see [Versioning](#versioning).

## What is in it

| Module | Contents |
| --- | --- |
| `bonham_keel.product` | `Product`: the frozen set of names a product passes in (name, display name, environment prefix, entry-point groups, queue, logger, header prefix) |
| `bonham_keel.logs` | JSON log lines for long-running processes; the product names its logger and its fields |
| `bonham_keel.text` | `clean_text`: text that XML 1.0 and Postgres accept |
| `bonham_keel.records` | `LLMCallRecord`, `Usage` and the doctor records (`CheckStatus`, `DoctorCheck`, `DoctorReport`) |

The package never names a product and reads no global or environment variable of its own:
each product builds one `Product` and passes it in.

```python
from bonham_keel.logs import configure_json_logging
from bonham_keel.product import Product

PRODUCT = Product.named("acme", "Acme")  # "ACME_", "acme.backends", "X-Acme-", ...
handler = configure_json_logging(
    PRODUCT, fields=("run_id", "item_id", "stage", "state", "duration_ms")
)
```

## Install

The core needs only pydantic, httpx, PyYAML and Jinja2. Everything else is an optional extra,
declared now and filled by later releases:

| Extra | Brings |
| --- | --- |
| `store` | SQLAlchemy, Alembic, psycopg |
| `worker` | procrastinate |
| `api` | FastAPI, python-multipart |
| `s3` | boto3 |
| `testing` | pytest, for the pytest plugin only |

Each release is also uploaded to PyPI as `bonham-keel`, through PyPI trusted publishing from the
release workflow, so the name is held and the files are the same ones. The products still pin an
exact release by a PEP 508 direct reference to the wheel attached to the GitHub release, in their
own `pyproject.toml` (R-CRL3-6), so no installer looks the name up on an index:

```toml
dependencies = [
  "bonham-keel[store,worker] @ https://github.com/Bonham-Technologies/bonham-keel/releases/download/v0.0.2/bonham_keel-0.0.2-py3-none-any.whl",
]

[tool.hatch.metadata]
allow-direct-references = true
```

The product's `uv.lock` records the wheel's SHA-256, so `uv sync --frozen` refuses a changed
file. An air-gapped install gets the wheel inside the product's offline bundle and never
fetches it. Each release also carries `SHA256SUMS` and a build provenance attestation:

```sh
gh attestation verify bonham_keel-0.0.2-py3-none-any.whl --repo Bonham-Technologies/bonham-keel
```

## Versioning

Semantic versioning, released from tags `v<version>` on `main` (R-CRL3-5). While the version is
`0.x`, a minor release may break the API and a patch release may not. `1.0.0` comes once both
products have shipped a release built on it. A release is never deleted or re-tagged: a bad one
is replaced by the next patch. Changes are listed in `CHANGELOG.md`.

## Development

Python 3.12 or 3.13 with [uv](https://docs.astral.sh/uv/). See `CONTRIBUTING.md`.

```sh
make lint && make test && make build
```

Licensed under the Apache License, Version 2.0 (`LICENSE`, `NOTICE`).
