import subprocess
import sys
import tomllib
from pathlib import Path

import bonham_keel

ROOT = Path(__file__).resolve().parent.parent


def test_version_matches_pyproject():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert bonham_keel.__version__ == project["version"]


def test_importing_the_package_loads_no_extra():
    # A fresh interpreter, so nothing the test run imported counts.
    code = (
        "import sys, bonham_keel, bonham_keel.product, bonham_keel.logs, bonham_keel.text, "
        "bonham_keel.records\n"
        "heavy = ('sqlalchemy', 'fastapi', 'boto3', 'botocore', 'procrastinate', 'alembic', "
        "'psycopg', 'starlette', 'pytest')\n"
        "print(','.join(sorted(m for m in sys.modules if m.split('.')[0] in heavy)))\n"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == ""


def test_the_package_source_names_no_product():
    # R-CRL3-12: the shared code names neither product; tests may use made-up names.
    forbidden = ("core" + "lata", "cog" + "lossa")
    for path in (ROOT / "src").rglob("*"):
        if path.is_file():
            text = path.read_text(errors="replace").casefold()
            assert not any(word in text for word in forbidden), path
