import json

import numpy as np
import pandas as pd
import pytest

from leakage_audit import SCHEMA_VERSION, AuditReport, CheckResult, Risk, Status, audit

TOP_KEYS = {"schema_version", "tool_version", "generated_at", "inputs",
            "overall_status", "counts", "results"}
RESULT_KEYS = {"name", "leakage_type", "status", "risk", "evidence",
               "recommendation", "details", "missing_inputs"}


@pytest.fixture
def report():
    train = pd.DataFrame({"id": [1, 2, 3], "x": [1, 2, 3], "y": [0, 1, 1]})
    test = pd.DataFrame({"id": [4, 5], "x": [4, 5], "y": [0, 1]})
    return audit(train, test, target="y")


def test_default_risk_follows_status():
    assert CheckResult("x", "t", Status.PASS).risk == Risk.LOW
    assert CheckResult("x", "t", Status.WARNING).risk == Risk.MEDIUM
    assert CheckResult("x", "t", Status.FAIL).risk == Risk.HIGH
    assert CheckResult("x", "t", Status.NOT_CHECKABLE).risk == Risk.UNKNOWN


def test_explicit_risk_is_kept_and_status_accepts_string():
    r = CheckResult("x", "t", "FAIL", risk="medium")
    assert r.status == Status.FAIL and r.risk == Risk.MEDIUM


def test_invalid_status_is_rejected():
    with pytest.raises(ValueError):
        CheckResult("x", "t", "OK")


def test_schema_contract_keys(report):
    d = report.to_dict()
    assert set(d) == TOP_KEYS
    assert d["schema_version"] == SCHEMA_VERSION
    for r in d["results"]:
        assert set(r) == RESULT_KEYS


def test_counts_sum_to_number_of_results(report):
    d = report.to_dict()
    assert sum(d["counts"].values()) == len(d["results"]) == 4
    assert list(d["counts"]) == ["FAIL", "WARNING", "NOT_CHECKABLE", "PASS"]


def test_to_dict_is_json_serializable_even_with_numpy_values():
    r = CheckResult("x", "t", Status.WARNING,
                    details={"n": np.int64(3), "rate": np.float64(0.5), "arr": np.array([1, 2])})
    text = json.dumps(AuditReport([r]).to_dict())
    assert '"n": 3' in text and '"arr": [1, 2]' in text


def test_not_checkable_results_list_missing_inputs(report):
    by = {r.name: r for r in report.results}
    assert by["check_preprocessing"].missing_inputs == ["pipeline"]
    assert by["check_group_overlap"].missing_inputs == ["group_col"]
    assert by["check_preprocessing"].recommendation


def test_inputs_summary_has_no_raw_data(report):
    d = report.to_dict()
    assert set(d["inputs"]) == {"n_train", "n_test", "n_columns", "target", "group_col", "has_pipeline"}
    assert d["inputs"]["n_train"] == 3 and d["inputs"]["has_pipeline"] is False


def test_to_json_writes_file(report, tmp_path):
    p = tmp_path / "r.json"
    text = report.to_json(str(p))
    assert json.loads(p.read_text(encoding="utf-8")) == json.loads(text)
