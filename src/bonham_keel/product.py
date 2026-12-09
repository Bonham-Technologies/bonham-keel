"""The product a caller is (R-CRL3-12): every name the shared code would otherwise hard-code.

Each product builds one `Product` at import time and passes it in. The package reads no global
and no environment variable of its own.
"""

from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, StringConstraints

_DOTTED = r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$"

Name = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]*$", max_length=64)]
DisplayName = Annotated[str, StringConstraints(pattern=r"^\S(.*\S)?$", max_length=64)]
EnvPrefix = Annotated[str, StringConstraints(pattern=r"^[A-Z][A-Z0-9_]*_$", max_length=64)]
Dotted = Annotated[str, StringConstraints(pattern=_DOTTED, max_length=128)]
QueueName = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_.-]+$", max_length=64)]
# An HTTP header name up to and including its last hyphen, such as "X-Acme-".
HeaderPrefix = Annotated[
    str, StringConstraints(pattern=r"^[A-Za-z0-9]+(-[A-Za-z0-9]+)*-$", max_length=64)
]


class Product(BaseModel):
    """Who is calling: built once by the product and passed to the shared code."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    name: Name  # the import, command and distribution stem, such as "acme"
    display_name: DisplayName  # as people read it, such as "Acme"
    env_prefix: EnvPrefix  # every environment variable the product reads, such as "ACME_"
    backends_group: Dotted  # entry-point group of model backends, such as "acme.backends"
    ingestors_group: Dotted  # entry-point group of source ingestors, such as "acme.ingestors"
    queue_name: QueueName  # the worker's job queue
    logger_name: Dotted  # the root of the product's loggers
    header_prefix: HeaderPrefix  # the product's own HTTP headers, such as "X-Acme-"

    @classmethod
    def named(cls, name: str, display_name: str, **overrides: str) -> Self:
        """A `Product` whose other names follow from `name` by the usual convention ("acme":
        "ACME_", "acme.backends", "acme.ingestors", queue and logger "acme", "X-Acme-");
        `overrides` replaces any of them."""
        words = name.split("_")
        derived = {
            "env_prefix": f"{name.upper()}_",
            "backends_group": f"{name}.backends",
            "ingestors_group": f"{name}.ingestors",
            "queue_name": name,
            "logger_name": name,
            "header_prefix": "X-" + "-".join(w.capitalize() for w in words) + "-",
        }
        return cls(name=name, display_name=display_name, **(derived | overrides))

    def env(self, suffix: str) -> str:
        """The product's environment variable `suffix`: "CONFIG" is "ACME_CONFIG"."""
        return self.env_prefix + suffix

    def header(self, suffix: str) -> str:
        """The product's HTTP header `suffix`: "Proxy-Secret" is "X-Acme-Proxy-Secret"."""
        return self.header_prefix + suffix
