import io
import json
import logging

import pytest

from bonham_keel.logs import (
    DEFAULT_FIELDS,
    JsonFormatter,
    configure_json_logging,
    remove_json_logging,
)
from bonham_keel.product import Product

ACME = Product.named("acme", "Acme")


@pytest.fixture
def stream():
    return io.StringIO()


def _lines(stream):
    return [json.loads(line) for line in stream.getvalue().splitlines()]


def test_json_lines_on_the_product_logger_and_the_queue(stream):
    first = configure_json_logging(ACME, stream=stream)
    handler = configure_json_logging(ACME, stream=stream)  # replaces, never doubles
    try:
        assert first not in logging.getLogger("acme").handlers
        assert handler.loggers == ("acme", "procrastinate")
        logging.getLogger("acme.worker").info("ran %s", "x", extra={"run_id": 7, "other": 1})
        logging.getLogger("procrastinate.worker").warning("q")
        logging.getLogger("unrelated").warning("not ours")
    finally:
        remove_json_logging(handler)
    assert handler not in logging.getLogger("acme").handlers
    assert handler not in logging.getLogger("procrastinate").handlers
    one, two = _lines(stream)
    assert list(one) == ["ts", "level", "logger", "message", "run_id"]
    assert one["level"] == "info"
    assert one["logger"] == "acme.worker"
    assert one["message"] == "ran x"
    assert one["run_id"] == 7
    assert two["logger"] == "procrastinate.worker"
    assert two["level"] == "warning"


def test_product_fields_come_in_the_callers_order(stream):
    fields = ("run_id", "item_id", "stage", "state", "duration_ms")
    handler = configure_json_logging(ACME, logging.DEBUG, stream, fields=fields, also=())
    try:
        assert handler.loggers == ("acme",)
        assert logging.getLogger("acme").level == logging.DEBUG
        extra = {"duration_ms": 3, "item_id": "c1", "run_id": "r", "stage": "s", "state": "ok"}
        logging.getLogger("acme").debug("done", extra=extra)
    finally:
        remove_json_logging(handler)
    (line,) = _lines(stream)
    assert list(line)[4:] == list(fields)


def test_exceptions_and_unserialisable_values(stream):
    handler = configure_json_logging(ACME, stream=stream)
    try:
        try:
            raise ValueError("boom")
        except ValueError:
            logging.getLogger("acme").exception("failed", extra={"stage": object()})
    finally:
        remove_json_logging(handler)
    (line,) = _lines(stream)
    assert "ValueError: boom" in line["exception"]
    assert line["stage"].startswith("<object object")


def test_defaults_to_stderr(capsys):
    handler = configure_json_logging(ACME)
    try:
        logging.getLogger("acme").info("é")
    finally:
        remove_json_logging(handler)
    assert json.loads(capsys.readouterr().err)["message"] == "é"


def test_formatter_defaults():
    assert JsonFormatter().fields == DEFAULT_FIELDS
