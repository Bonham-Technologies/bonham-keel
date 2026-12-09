#!/usr/bin/env bash
# Install a built wheel into a fresh venv with only its core dependencies, then check that it
# imports, reports the wheel's version, and loads no optional extra.
# Usage: scripts/check_wheel.sh <python version> <wheel>
set -euo pipefail
# A caller's UV_PYTHON (setup-uv sets it) must not pick the interpreter: each uv call names it.

python=${1:?python version}
wheel=${2:?wheel}
venv=$(mktemp -d)
trap 'rm -rf "$venv"' EXIT

uv venv --quiet --no-project --python "$python" "$venv"
uv pip install --quiet --no-config --python "$venv/bin/python" "$wheel"
version=$(basename "$wheel" | cut -d- -f2)

# Run from the venv's directory so the checkout's own sources cannot be imported instead.
cd "$venv"
"$venv/bin/python" -I - "$version" <<'PY'
import sys

import bonham_keel
import bonham_keel.logs
import bonham_keel.product
import bonham_keel.records
import bonham_keel.text

assert bonham_keel.__version__ == sys.argv[1], (bonham_keel.__version__, sys.argv[1])
assert "site-packages" in bonham_keel.__file__, bonham_keel.__file__
extras = ("sqlalchemy", "fastapi", "boto3", "botocore", "procrastinate", "alembic", "psycopg")
loaded = sorted(m for m in sys.modules if m.split(".")[0] in extras)
assert not loaded, loaded
print(f"bonham_keel {bonham_keel.__version__} on Python {sys.version.split()[0]}: ok")
PY
# Only the core dependencies (and theirs) were installed.
uv pip list --quiet --format freeze --python "$venv/bin/python" | cut -d= -f1 | tr 'A-Z_' 'a-z-' >"$venv/installed"
for extra in sqlalchemy alembic psycopg procrastinate fastapi boto3 pytest; do
  if grep -qx "$extra" "$venv/installed"; then
    echo "check_wheel: $extra is installed with the core" >&2
    exit 1
  fi
done
# The wheel's metadata (its long description is the README) names no product either (R-CRL3-12).
meta=$(find "$venv" -path '*bonham_keel-*.dist-info/METADATA' | head -n 1)
if [ -z "$meta" ]; then
  echo "check_wheel: no METADATA found" >&2
  exit 1
fi
if grep -qiE 'corelata|coglossa' "$meta"; then
  echo "check_wheel: the wheel's METADATA names a product" >&2
  exit 1
fi
