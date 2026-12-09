import pytest
from pydantic import ValidationError

from bonham_keel.product import Product

ACME = Product(
    name="acme",
    display_name="Acme",
    env_prefix="ACME_",
    backends_group="acme.backends",
    ingestors_group="acme.ingestors",
    queue_name="acme",
    logger_name="acme",
    header_prefix="X-Acme-",
)


def test_named_derives_the_usual_names():
    assert Product.named("acme", "Acme") == ACME


def test_named_takes_overrides_and_joins_words_in_the_header():
    p = Product.named("acme_lab", "Acme Lab", queue_name="lab", env_prefix="LAB_")
    assert p.queue_name == "lab"
    assert p.env_prefix == "LAB_"
    assert p.header_prefix == "X-Acme-Lab-"
    assert p.backends_group == "acme_lab.backends"


def test_env_and_header_helpers():
    assert ACME.env("CONFIG") == "ACME_CONFIG"
    assert ACME.header("Proxy-Secret") == "X-Acme-Proxy-Secret"


def test_frozen_and_hashable():
    with pytest.raises(ValidationError):
        ACME.name = "other"  # type: ignore[misc]
    assert hash(ACME) == hash(Product.named("acme", "Acme"))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "Acme"),
        ("name", "1acme"),
        ("name", "ac-me"),
        ("name", ""),
        ("display_name", ""),
        ("display_name", " Acme"),
        ("display_name", "Acme\n"),
        ("env_prefix", "ACME"),
        ("env_prefix", "acme_"),
        ("backends_group", "acme..backends"),
        ("ingestors_group", "acme ingestors"),
        ("queue_name", "a queue"),
        ("logger_name", "acme."),
        ("header_prefix", "X-Acme"),
        ("header_prefix", "X Acme-"),
    ],
)
def test_rejects_bad_names(field, value):
    with pytest.raises(ValidationError):
        Product(**(ACME.model_dump() | {field: value}))


def test_rejects_unknown_fields_and_non_strings():
    with pytest.raises(ValidationError):
        Product(**ACME.model_dump(), extra="x")
    with pytest.raises(ValidationError):
        Product(**(ACME.model_dump() | {"queue_name": 1}))
