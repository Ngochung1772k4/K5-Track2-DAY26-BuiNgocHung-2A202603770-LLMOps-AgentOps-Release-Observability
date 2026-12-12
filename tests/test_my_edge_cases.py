"""Test của riêng mình cho các trường hợp biên của digest / gate / release / drift."""

import json

import pytest

from lab.bundle import compute_digest
from lab.drift import psi
from lab.gate import QUALITY_CHECKS, decide

BUNDLE = {"name": "x", "model": "logix-mini", "params": {"temperature": 0.2, "max_tokens": 256},
          "prompt": "Trả về JSON", "tools": [{"name": "lookup_order", "parameters": {"order_id": "string"}}]}


# ---------- digest ----------
def test_digest_independent_of_nested_key_order():
    reordered = {"tools": BUNDLE["tools"], "prompt": BUNDLE["prompt"],
                 "params": {"max_tokens": 256, "temperature": 0.2}, "model": "logix-mini"}
    assert compute_digest(reordered) == compute_digest(BUNDLE)


@pytest.mark.parametrize("field", ["name", "description", "commit_message", "owner"])
def test_digest_ignores_non_pinned(field):
    assert compute_digest({**BUNDLE, field: "khác"}) == compute_digest(BUNDLE)


@pytest.mark.parametrize("mutate", [
    lambda d: d.update(model="logix-pro"),
    lambda d: d["params"].update(max_tokens=40),
    lambda d: d.update(prompt=d["prompt"] + " "),
    lambda d: d["tools"][0].update(parameters={"orderId": "string"}),
])
def test_digest_changes_on_any_pinned_change(mutate):
    other = json.loads(json.dumps(BUNDLE))
    mutate(other)
    assert compute_digest(other) != compute_digest(BUNDLE)


# ---------- gate ----------
def test_gate_small_drop_above_absolute_level_still_fails(policy, metrics):
    """Score 0.95 -> 0.92 vẫn 'cao' nhưng tụt 3 điểm > 2 điểm cho phép -> FAIL."""
    g = decide(metrics(score=0.95), metrics(score=0.92), policy)
    assert g["decision"] == "FAIL"
    assert [c["name"] for c in g["checks"] if not c["ok"]] == ["score_drop"]


def test_gate_drop_exactly_at_threshold_passes(policy, metrics):
    g = decide(metrics(score=0.80), metrics(score=0.78), policy)
    assert g["decision"] == "PASS"


def test_gate_computes_all_checks_and_reports_each_failure(policy, metrics):
    cand = metrics(json_valid_rate=0.5, tool_error_rate=0.5, score=0.1, p95_latency_ms=5000.0, cost_per_item_usd=1.0)
    g = decide(metrics(), cand, policy)
    assert g["decision"] == "FAIL"
    assert [c["name"] for c in g["checks"]] == list(QUALITY_CHECKS)
    assert not any(c["ok"] for c in g["checks"]) and len(g["reasons"]) == 5


@pytest.mark.parametrize("who", ["baseline", "candidate"])
@pytest.mark.parametrize("override", [
    {"n": 14}, {"judge_coverage": 0.5}, {"score": None}, {"p95_latency_ms": None},
])
def test_gate_missing_evidence_is_inconclusive_on_either_side(policy, metrics, who, override):
    base, cand = metrics(), metrics()
    (base if who == "baseline" else cand).update(override)
    g = decide(base, cand, policy)
    assert g["decision"] == "INCONCLUSIVE" and g["reasons"]


def test_gate_missing_key_is_inconclusive(policy, metrics):
    cand = metrics()
    del cand["cost_per_item_usd"]
    assert decide(metrics(), cand, policy)["decision"] == "INCONCLUSIVE"


def test_gate_inconclusive_beats_fail(policy, metrics):
    g = decide(metrics(), metrics(n=5, tool_error_rate=0.9), policy)
    assert g["decision"] == "INCONCLUSIVE"


@pytest.mark.parametrize("field", ["p95_latency_ms", "cost_per_item_usd"])
def test_gate_zero_baseline_denominator_is_inconclusive(policy, metrics, field):
    assert decide(metrics(**{field: 0}), metrics(), policy)["decision"] == "INCONCLUSIVE"


# ---------- release ----------
from test_public import FakeBundle, FakeRegistry  # noqa: E402


def _run(tmp_path, policy, decision, override=None):
    from lab.release import AUDIT_FIELDS, decide_and_record

    reg = FakeRegistry()
    rec = decide_and_record(release_id="rel-x", gate_result={"decision": decision}, candidate=FakeBundle(),
                            baseline_entry=reg.by_label(), registry=reg, audit_path=tmp_path / "audit.jsonl",
                            policy=policy, dataset_version="ds-x", evidence={"gate": "g.json"}, actor="me",
                            override=override)
    assert set(AUDIT_FIELDS) <= set(rec)
    return reg, rec


def test_release_inconclusive_pauses(tmp_path, policy):
    reg, rec = _run(tmp_path, policy, "INCONCLUSIVE")
    assert rec["action"] == "paused" and reg.labels["production"] == 1 and rec["production_version_after"] == 1
    assert 2 in reg.versions  # candidate vẫn được register


def test_release_valid_override_promotes(tmp_path, policy):
    ov = {"name": "emergency-promotion-v1", "reason": "sales ép", "ticket": "INC-1"}
    reg, rec = _run(tmp_path, policy, "FAIL", override=ov)
    assert rec["action"] == "override-promoted" and rec["override"] == ov
    assert reg.labels["production"] == 2 and rec["production_version_after"] == 2
    line = json.loads((tmp_path / "audit.jsonl").read_text(encoding="utf-8"))
    assert line["release_id"] == "rel-x" and line["stage"] == "production"


@pytest.mark.parametrize("ov", [
    {"name": "yolo", "reason": "x", "ticket": "INC-1"},
    {"name": "emergency-promotion-v1", "reason": "", "ticket": "INC-1"},
    {"name": "emergency-promotion-v1", "reason": "x", "ticket": "   "},
    {"name": "emergency-promotion-v1", "reason": None, "ticket": "INC-1"},
])
def test_release_invalid_override_raises_and_writes_nothing(tmp_path, policy, ov):
    with pytest.raises(ValueError):
        _run(tmp_path, policy, "INCONCLUSIVE", override=ov)
    assert not (tmp_path / "audit.jsonl").exists()


# ---------- drift ----------
def test_psi_identity_and_missing_keys():
    e = {"a": 0.5, "b": 0.5}
    assert psi(e, e) == 0
    assert psi(e, {"a": 1.0}) > 0.2  # 'b' thiếu -> coi là 0 rồi áp eps
