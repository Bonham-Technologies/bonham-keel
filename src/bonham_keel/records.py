"""Records every layer shares: one model call, usage totals and the doctor's results.

The models carry no docstrings and no field descriptions on purpose: a docstring becomes the
JSON schema's description, and the products' generated schemas must not change when they move
here.
"""

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class LLMCallRecord(BaseModel):
    role: str
    backend: str
    model: str
    prompt_id: str
    prompt_version: int
    attempt: int
    ok: bool
    latency_ms: int = 0
    tokens_in: int | None = None
    tokens_out: int | None = None
    error: str | None = None
    request: dict[str, Any] | None = None  # only when the product stores model input and output
    response: str | None = None  # only when the product stores model input and output
    # Backported (R-CRL3-10): the model's reasoning, cut to the product's limit, and its whole
    # length; set only when the product keeps reasoning and the reply had some. Left out of the
    # dump when absent, so a trace without reasoning reads byte for byte as before.
    reasoning: str | None = Field(None, exclude_if=lambda v: v is None)
    reasoning_chars: int | None = Field(None, exclude_if=lambda v: v is None)


class Usage(BaseModel):
    calls: int
    tokens_in: int
    tokens_out: int
    by_role: dict[str, dict[str, int]]


class CheckStatus(StrEnum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"


class DoctorCheck(BaseModel):
    name: str
    status: CheckStatus
    message: str
    fix: str = ""


class DoctorReport(BaseModel):
    checks: list[DoctorCheck]
    ok: bool

    @classmethod
    def of(cls, checks: list[DoctorCheck]) -> "DoctorReport":
        return cls(checks=checks, ok=all(c.status is not CheckStatus.FAIL for c in checks))
