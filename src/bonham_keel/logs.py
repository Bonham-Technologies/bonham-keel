"""Structured JSON logs for long-running processes (the worker, the API).

One JSON object per line: `ts`, `level`, `logger`, `message`, then each of the caller's
`fields` that the record carries (passed as `extra=`), then `exception` when there is one.
The product names its loggers through `Product.logger_name` and its fields by argument.
"""

import json
import logging
import sys
from collections.abc import Iterable
from datetime import UTC, datetime
from typing import TextIO

from bonham_keel.product import Product

# The fields every product logs; a product passes its own tuple to add more, in its own order.
DEFAULT_FIELDS: tuple[str, ...] = ("run_id", "stage", "state", "duration_ms")
# Loggers beside the product's own that get the handler: the job queue's.
DEFAULT_ALSO: tuple[str, ...] = ("procrastinate",)


class JsonFormatter(logging.Formatter):
    def __init__(self, fields: Iterable[str] = DEFAULT_FIELDS) -> None:
        super().__init__()
        self.fields = tuple(fields)

    def format(self, record: logging.LogRecord) -> str:
        data: dict[str, object] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname.lower(),
            "logger": record.name,
            "message": record.getMessage(),
        }
        for name in self.fields:
            if hasattr(record, name):
                data[name] = getattr(record, name)
        if record.exc_info:
            data["exception"] = self.formatException(record.exc_info)
        return json.dumps(data, ensure_ascii=False, default=str)


class JsonHandler(logging.StreamHandler[TextIO]):
    """The handler `configure_json_logging` attaches; it remembers the loggers it is on."""

    def __init__(self, stream: TextIO, fields: Iterable[str], loggers: tuple[str, ...]) -> None:
        super().__init__(stream)
        self.setFormatter(JsonFormatter(fields))
        self.loggers = loggers


def configure_json_logging(
    product: Product,
    level: int = logging.INFO,
    stream: TextIO | None = None,
    *,
    fields: Iterable[str] = DEFAULT_FIELDS,
    also: Iterable[str] = DEFAULT_ALSO,
) -> JsonHandler:
    """Attach one JSON handler to the product's logger and to `also` (the root logger is left
    alone). Idempotent: an earlier JSON handler is replaced. Returns the handler so the caller
    can detach it with remove_json_logging when it stops."""
    loggers = (product.logger_name, *also)
    handler = JsonHandler(stream or sys.stderr, fields, loggers)
    for name in loggers:
        logger = logging.getLogger(name)
        logger.handlers = [h for h in logger.handlers if not isinstance(h.formatter, JsonFormatter)]
        logger.addHandler(handler)
        logger.setLevel(level)
    return handler


def remove_json_logging(handler: JsonHandler) -> None:
    for name in handler.loggers:
        logging.getLogger(name).removeHandler(handler)
