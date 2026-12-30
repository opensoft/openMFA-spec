"""Structural checks for the agent test and check records. Signatures are verified in the code leg."""
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ["agent-check-result-level-1", "agent-check-result-level-2", "agent-check-result-unknown"]
EXAMPLES = ["test-answer", "agent-baseline", "baseline-lock", *RESULTS]


def validator(name):
    contract = "agent-check-result" if name.startswith("agent-check-result") else name
    schema = json.loads((ROOT / "contracts" / f"{contract}-v0.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def example(name):
    return json.loads((Path(__file__).parent / "examples" / f"{name}.json").read_text())


def rejects(name, value):
    assert list(validator(name).iter_errors(value)), "unexpectedly accepted"


@pytest.mark.parametrize("name", EXAMPLES)
def test_exact_fields(name):
    value = example(name)
    validator(name).validate(value)
    for field in value:
        rejects(name, {k: v for k, v in value.items() if k != field})
    for extra in ("score", "grade", "answer", "question", "mfa", "permission"):
        rejects(name, {**value, extra: "x"})
    rejects(name, {**value, "profile": "openmfa.verification-receipt.v0"})
    rejects(name, {**value, "alg": "none"})


@pytest.mark.parametrize("name,field", [
    ("test-answer", "agent_ref"), ("test-answer", "answer_digest"), ("agent-baseline", "request_ref"),
    ("agent-baseline", "sealed"), ("baseline-lock", "locked_key"), (RESULTS[1], "service"),
    (RESULTS[1], "agent_number"), (RESULTS[1], "signature"),
])
def test_no_trailing_newline(name, field):
    rejects(name, {**example(name), field: example(name)[field] + "\n"})


def test_a_refusal_has_no_result():
    for name in RESULTS:
        rejects(name, {**example(name), "outcome": "refused"})


def test_level_1_cannot_claim_level_2():
    level_1, level_2 = example(RESULTS[0]), example(RESULTS[1])
    rejects(RESULTS[0], {**level_1, "level": 2})
    rejects(RESULTS[0], {**level_1, "checks": level_2["checks"]})
    rejects(RESULTS[0], {**level_1, "not_checked": level_2["not_checked"]})
    rejects(RESULTS[0], {**level_1, "outcome": "unknown"})


def test_level_1_says_the_registry_stated_an_active_id():
    level_1 = example(RESULTS[0])
    active = {"check": "id-active", "outcome": "passed", "source": "registry"}
    assert active in level_1["checks"]
    rejects(RESULTS[0], {**level_1, "checks": [c for c in level_1["checks"] if c != active]})
    rejects(RESULTS[0], {**level_1, "not_checked": ["current-status", *level_1["not_checked"]]})


def test_unknown_and_passed_cannot_be_swapped():
    rejects(RESULTS[2], {**example(RESULTS[2]), "outcome": "passed"})
    rejects(RESULTS[1], {**example(RESULTS[1]), "outcome": "unknown"})


def test_the_registrys_word_is_not_shown_as_openmfas_own():
    value = example(RESULTS[1])
    checks = [{**check, "source": "openmfa"} for check in value["checks"]]
    rejects(RESULTS[1], {**value, "checks": checks})


@pytest.mark.parametrize("service", ["https://app.example", "App.example", "app", "app.example."])
def test_service_is_a_plain_domain_name(service):
    rejects(RESULTS[1], {**example(RESULTS[1]), "service": service})


@pytest.mark.parametrize("agent", ["10427", "example-0001", "request:", "example-works/W-17"])
def test_agent_reference_is_a_number_or_a_request(agent):
    rejects("test-answer", {**example("test-answer"), "agent_ref": agent})
