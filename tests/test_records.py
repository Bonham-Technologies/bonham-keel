from typing import Any

import pytest
from pydantic import BaseModel

from bonham_keel.records import CheckStatus, DoctorCheck, DoctorReport, LLMCallRecord, Usage


# The lead product's LLMCallRecord before the backport (R-CRL3-10), field for field.
class LeadShape(BaseModel):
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
    request: dict[str, Any] | None = None
    response: str | None = None


BASE = {
    "role": "writer",
    "backend": "local",
    "model": "m-7b",
    "prompt_id": "writer",
    "prompt_version": 3,
    "attempt": 1,
    "ok": True,
}
FULL = BASE | {
    "latency_ms": 812,
    "tokens_in": 1200,
    "tokens_out": 340,
    "error": None,
    "request": {"messages": [{"role": "user", "content": "é  "}], "temperature": 0.2},
    "response": '{"text": "ok"}',
}


@pytest.mark.parametrize("values", [BASE, FULL], ids=["defaults", "full"])
def test_without_reasoning_the_dump_is_the_lead_shapes_byte_for_byte(values):
    record = LLMCallRecord(**values)
    lead = LeadShape(**values)
    assert record.model_dump_json() == lead.model_dump_json()
    assert record.model_dump_json(indent=2) == lead.model_dump_json(indent=2)
    assert list(record.model_dump()) == list(lead.model_dump())
    assert record.model_dump(mode="json") == lead.model_dump(mode="json")


def test_a_lead_trace_reads_back_unchanged():
    text = LeadShape(**FULL).model_dump_json()
    assert LLMCallRecord.model_validate_json(text).model_dump_json() == text


def test_reasoning_is_dumped_last_when_present():
    record = LLMCallRecord(**BASE, reasoning="thought", reasoning_chars=7)
    dumped = record.model_dump()
    assert list(dumped)[-2:] == ["reasoning", "reasoning_chars"]
    assert dumped["reasoning"] == "thought"
    assert dumped["reasoning_chars"] == 7
    assert LLMCallRecord.model_validate_json(record.model_dump_json()) == record


def test_each_reasoning_field_is_left_out_on_its_own():
    assert "reasoning" not in LLMCallRecord(**BASE, reasoning_chars=0).model_dump()
    assert "reasoning_chars" not in LLMCallRecord(**BASE, reasoning="").model_dump()


# The JSON schemas the products generate today; moving a class must not change them.
def _nullable(kind, title):
    return {"anyOf": [{"type": kind}, {"type": "null"}], "default": None, "title": title}


LLM_CALL_SCHEMA = {
    "properties": {
        "role": {"title": "Role", "type": "string"},
        "backend": {"title": "Backend", "type": "string"},
        "model": {"title": "Model", "type": "string"},
        "prompt_id": {"title": "Prompt Id", "type": "string"},
        "prompt_version": {"title": "Prompt Version", "type": "integer"},
        "attempt": {"title": "Attempt", "type": "integer"},
        "ok": {"title": "Ok", "type": "boolean"},
        "latency_ms": {"default": 0, "title": "Latency Ms", "type": "integer"},
        "tokens_in": _nullable("integer", "Tokens In"),
        "tokens_out": _nullable("integer", "Tokens Out"),
        "error": _nullable("string", "Error"),
        "request": {
            "anyOf": [{"additionalProperties": True, "type": "object"}, {"type": "null"}],
            "default": None,
            "title": "Request",
        },
        "response": _nullable("string", "Response"),
        "reasoning": _nullable("string", "Reasoning"),
        "reasoning_chars": _nullable("integer", "Reasoning Chars"),
    },
    "required": ["role", "backend", "model", "prompt_id", "prompt_version", "attempt", "ok"],
    "title": "LLMCallRecord",
    "type": "object",
}
USAGE_SCHEMA = {
    "properties": {
        "calls": {"title": "Calls", "type": "integer"},
        "tokens_in": {"title": "Tokens In", "type": "integer"},
        "tokens_out": {"title": "Tokens Out", "type": "integer"},
        "by_role": {
            "additionalProperties": {"additionalProperties": {"type": "integer"}, "type": "object"},
            "title": "By Role",
            "type": "object",
        },
    },
    "required": ["calls", "tokens_in", "tokens_out", "by_role"],
    "title": "Usage",
    "type": "object",
}
DOCTOR_SCHEMA = {
    "$defs": {
        "CheckStatus": {"enum": ["pass", "warn", "fail"], "title": "CheckStatus", "type": "string"},
        "DoctorCheck": {
            "properties": {
                "name": {"title": "Name", "type": "string"},
                "status": {"$ref": "#/$defs/CheckStatus"},
                "message": {"title": "Message", "type": "string"},
                "fix": {"default": "", "title": "Fix", "type": "string"},
            },
            "required": ["name", "status", "message"],
            "title": "DoctorCheck",
            "type": "object",
        },
    },
    "properties": {
        "checks": {"items": {"$ref": "#/$defs/DoctorCheck"}, "title": "Checks", "type": "array"},
        "ok": {"title": "Ok", "type": "boolean"},
    },
    "required": ["checks", "ok"],
    "title": "DoctorReport",
    "type": "object",
}


@pytest.mark.parametrize(
    ("model", "schema"),
    [(LLMCallRecord, LLM_CALL_SCHEMA), (Usage, USAGE_SCHEMA), (DoctorReport, DOCTOR_SCHEMA)],
)
def test_json_schemas_are_unchanged(model, schema):
    assert model.model_json_schema() == schema
    assert list(model.model_json_schema()["properties"]) == list(schema["properties"])


def test_usage_round_trips():
    usage = Usage(calls=2, tokens_in=10, tokens_out=4, by_role={"writer": {"calls": 2}})
    assert Usage.model_validate_json(usage.model_dump_json()) == usage


def test_doctor_report_is_ok_unless_a_check_fails():
    ok = DoctorCheck(name="db", status=CheckStatus.PASS, message="reachable")
    warn = DoctorCheck(name="disk", status="warn", message="low", fix="free space")
    fail = DoctorCheck(name="model", status=CheckStatus.FAIL, message="unreachable")
    assert DoctorReport.of([]).ok
    assert DoctorReport.of([ok, warn]).ok
    report = DoctorReport.of([ok, warn, fail])
    assert not report.ok
    assert report.checks == [ok, warn, fail]
    assert warn.status is CheckStatus.WARN
    assert ok.fix == ""
    assert report.model_dump(mode="json")["checks"][2]["status"] == "fail"
