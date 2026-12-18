import pandas as pd
import pytest

from leakage_audit import AuditReport, Status, audit


@pytest.fixture
def frames():
    train = pd.DataFrame(
        {"student_id": [1, 2, 3], "score": [10, 20, 30], "pass": [0, 1, 1]}
    )
    test = pd.DataFrame({"student_id": [4, 5], "score": [15, 25], "pass": [0, 1]})
    return train, test


def test_status_values():
    assert {s.value for s in Status} == {"PASS", "WARNING", "FAIL", "NOT_CHECKABLE"}


def test_audit_returns_four_results_in_order(frames):
    train, test = frames
    report = audit(train, test, target="pass")
    assert isinstance(report, AuditReport)
    assert [r.name for r in report.results] == [
        "check_preprocessing",
        "check_duplicates",
        "check_illegitimate_feature",
        "check_group_overlap",
    ]


def test_missing_pipeline_and_group_are_not_checkable(frames):
    train, test = frames
    report = audit(train, test, target="pass")
    by_name = {r.name: r for r in report.results}
    assert by_name["check_preprocessing"].status == Status.NOT_CHECKABLE
    assert by_name["check_group_overlap"].status == Status.NOT_CHECKABLE


def test_no_duplicates_gives_pass(frames):
    train, test = frames
    report = audit(train, test, target="pass")
    dup = next(r for r in report.results if r.name == "check_duplicates")
    assert dup.status == Status.PASS


def test_duplicates_give_warning(frames):
    train, test = frames
    test = pd.concat([test, train.iloc[[0]]], ignore_index=True)
    report = audit(train, test, target="pass")
    dup = next(r for r in report.results if r.name == "check_duplicates")
    assert dup.status == Status.WARNING


def test_unimplemented_checks_never_pass(frames):
    train, test = frames
    report = audit(
        train, test, target="pass", group_col="student_id", pipeline=object()
    )
    by_name = {r.name: r for r in report.results}
    for name in (
        "check_preprocessing",
        "check_illegitimate_feature",
        "check_group_overlap",
    ):
        assert by_name[name].status == Status.NOT_CHECKABLE
    assert report.overall_status != Status.PASS


def test_overall_status_priority():
    from leakage_audit import CheckResult

    def r(s):
        return CheckResult("x", "t", s)

    assert AuditReport([r(Status.PASS), r(Status.PASS)]).overall_status == Status.PASS
    assert (
        AuditReport([r(Status.PASS), r(Status.NOT_CHECKABLE)]).overall_status
        == Status.NOT_CHECKABLE
    )
    assert (
        AuditReport([r(Status.NOT_CHECKABLE), r(Status.WARNING)]).overall_status
        == Status.WARNING
    )
    assert (
        AuditReport([r(Status.WARNING), r(Status.FAIL)]).overall_status == Status.FAIL
    )


def test_summary_and_to_dict(frames):
    train, test = frames
    report = audit(train, test, target="pass")
    assert "check_duplicates" in report.summary()
    d = report.to_dict()
    assert d["overall_status"] == report.overall_status.value
    assert len(d["results"]) == 4


def test_invalid_inputs(frames):
    train, test = frames
    with pytest.raises(ValueError):
        audit(train, test, target="missing")
    with pytest.raises(ValueError):
        audit(train, test.drop(columns=["score"]), target="pass")
    with pytest.raises(ValueError):
        audit(train, test, target="pass", group_col="missing")
    with pytest.raises(TypeError):
        audit([1, 2], test, target="pass")


def test_report_exports_work(frames, tmp_path):
    train, test = frames
    report = audit(train, test, target="pass")
    html = report.to_html(str(tmp_path / "r.html"))
    assert (tmp_path / "r.html").exists() and "check_duplicates" in html
    report.to_excel(str(tmp_path / "r.xlsx"))
    assert (tmp_path / "r.xlsx").exists()


def test_duplicate_details_are_machine_readable(frames):
    train, test = frames
    test = pd.concat([test, train.iloc[[0]]], ignore_index=True)
    report = audit(train, test, target="pass")
    dup = next(r for r in report.results if r.name == "check_duplicates")
    assert dup.details["n_duplicates"] == 1
    assert dup.details["duplicate_rate_test"] == pytest.approx(1 / 3)
    assert report.to_dict()["results"][1]["details"]["n_duplicates"] == 1
