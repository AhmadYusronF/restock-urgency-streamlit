"""pytest verification suite for Restock Urgency Zero-Order Takagi-Sugeno engine (v2.0.0)."""

from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

from sugeno_engine import (
    ERR_INVALID_INPUT,
    ERR_ZERO_ALPHA,
    SugenoEngine,
    compute_rebuilt_rules_v2,
    evaluate_split,
    load_dataset,
    verify_checksums,
)

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "references"
V2_DIR = ROOT
RULES_V2 = V2_DIR / "rules_sugeno_v2.json"
VECTORS_V2 = V2_DIR / "test_vectors_v2.json"
SUMS_V2 = V2_DIR / "SHA256SUMS.txt"


def _load_engine_and_data():
    engine = SugenoEngine.from_json(RULES_V2)
    rows = load_dataset(REFS / "dataset_48_anonymized.csv")
    train_rows = [r for r in rows if r["split"] == "train"]
    test_rows = [r for r in rows if r["split"] == "test"]
    return engine, train_rows, test_rows


def test_repaired_v2_checksums_valid():
    res = verify_checksums(SUMS_V2, V2_DIR)
    assert res["ok"] is True, res["mismatches"]
    assert res["release_tag"] == "v2.0.0"
    assert len(res["checked"]) == 5


def test_coverage_metadata_and_r35_computed():
    engine, train_rows, _ = _load_engine_and_data()
    cm = engine.rule_pack["coverage_metadata"]
    assert cm["total_rules"] == 81
    assert cm["empirical_flag_rules"] == 31
    assert cm["solid_triggered_rules_train"] == 18
    assert cm["low_alpha_rules_train"] == 13
    assert cm["calibrated_flag_rules"] == 50

    mf_spec = json.loads((REFS / "fuzzy_membership_spec.json").read_text(encoding="utf-8"))
    with (REFS / "rule_base_81.csv").open(newline="", encoding="utf-8") as f:
        old_rules = list(csv.DictReader(f))
    rebuilt, _ = compute_rebuilt_rules_v2(mf_spec, old_rules, train_rows)
    r35 = next(r for r in rebuilt if r["rule_id"] == "R35")
    assert r35["source_flag"] == "empirical"
    assert math.isclose(r35["sum_alpha_train"], 0.2857142857, rel_tol=0, abs_tol=1e-6)
    assert math.isclose(r35["z_i"], 74.0, rel_tol=0, abs_tol=1e-6)


def test_s04_worked_example_v2():
    engine, _, _ = _load_engine_and_data()
    res = engine.infer({"X1": 55, "X2": 120, "X3": 7, "X4": 2})
    assert res.ok is True
    assert res.error_code is None
    assert math.isclose(res.sum_alpha, 1.5238095, rel_tol=0, abs_tol=1e-4)
    assert math.isclose(res.z_score_rounded, 69.57, rel_tol=0, abs_tol=0.01)
    assert res.category_id == "beli_bal"
    assert res.is_low_alpha is False
    assert {tr.rule_id for tr in res.triggered_rules} == {"R05", "R08", "R32", "R35"}


def test_test_split_metrics_mape_rmse_and_accuracy():
    engine, _, test_rows = _load_engine_and_data()
    ev = evaluate_split(engine, test_rows)
    assert ev["count"] == 15
    assert ev["category_hits"] == 15
    assert math.isclose(ev["mape"], 3.51, rel_tol=0, abs_tol=0.01)
    assert math.isclose(ev["rmse"], 2.04, rel_tol=0, abs_tol=0.01)


def test_vectors_v2_parity_15_of_15():
    engine = SugenoEngine.from_json(RULES_V2)
    vectors = json.loads(VECTORS_V2.read_text(encoding="utf-8"))
    assert len(vectors["golden_vectors"]) == 15
    for gv in vectors["golden_vectors"]:
        res = engine.infer(gv["inputs"])
        assert res.ok is True
        assert res.category_id == gv["expected_category_id"]
        assert abs(res.z_score - gv["expected_z_score"]) <= 0.05


def test_integer_only_validation_rejects_invalid_inputs():
    engine = SugenoEngine.from_json(RULES_V2)
    bad_cases = [
        {"X1": 55.5, "X2": 120, "X3": 7, "X4": 2},   # float
        {"X1": True, "X2": 120, "X3": 7, "X4": 2},   # bool
        {"X1": "55", "X2": 120, "X3": 7, "X4": 2},   # str
        {"X1": -1, "X2": 120, "X3": 7, "X4": 2},     # below min X1
        {"X1": 151, "X2": 120, "X3": 7, "X4": 2},    # above max X1
        {"X1": 55, "X2": 601, "X3": 7, "X4": 2},     # above max X2
        {"X1": 55, "X2": 120, "X3": 0, "X4": 2},     # below min X3
        {"X1": 55, "X2": 120, "X3": 11, "X4": 2},    # above max X3
        {"X1": 55, "X2": 120, "X3": 7, "X4": 4},     # above max X4
    ]
    for bad in bad_cases:
        res = engine.infer(bad)
        assert res.ok is False
        assert res.error_code == ERR_INVALID_INPUT
        assert res.z_score is None


def test_zero_alpha_returns_structured_error_no_silent_fallback():
    engine = SugenoEngine.from_json(RULES_V2)
    res = engine.infer({"X1": 75, "X2": 275, "X3": 6, "X4": 2}, rules_override=[])
    assert res.ok is False
    assert res.error_code == ERR_ZERO_ALPHA
    assert res.sum_alpha == 0.0
    assert res.z_score is None
    assert res.category_id is None


def test_sweep_x2_is_read_only_and_ephemeral():
    engine = SugenoEngine.from_json(RULES_V2)
    before = json.dumps(engine.rule_pack, sort_keys=True)
    points = engine.sweep_x2({"X1": 55, "X2": 120, "X3": 7, "X4": 2}, step=50)
    after = json.dumps(engine.rule_pack, sort_keys=True)
    assert len(points) == 13  # 0, 50, ..., 600
    assert before == after


def test_v2_artifacts_language_agnostic_and_no_banned_term():
    for path in (RULES_V2, VECTORS_V2, SUMS_V2):
        text = path.read_text(encoding="utf-8")
        assert re.search(r"kaos\s+cewe", text, re.IGNORECASE) is None, f"Banned term in {path.name}"
        assert re.search(r"\bTunda Beli\b|\bPertimbangkan\b|\bBeli Bal\b", text) is None, (
            f"UI display label leaked into {path.name}"
        )
