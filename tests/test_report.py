import pandas as pd
import pytest
from openpyxl import load_workbook

from leakage_audit import AuditReport, CheckResult, Status, audit


@pytest.fixture
def report():
    train = pd.DataFrame({"id": [1, 2, 3], "x": [1, 2, 3], "y": [0, 1, 1]})
    test = pd.DataFrame({"id": [3, 4], "x": [3, 4], "y": [1, 0]})
    return audit(train, test, target="y")


def test_html_contains_status_and_disclaimer(report):
    html = report.to_html()
    assert "Trạng thái tổng" in html and report.overall_status.value in html
    for r in report.results:
        assert r.name in html
    assert "không có nghĩa dữ liệu chắc chắn" in html
    assert "NOT_CHECKABLE" in html


def test_html_without_path_does_not_write(report, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    report.to_html()
    assert list(tmp_path.iterdir()) == []


def test_html_escapes_user_controlled_text():
    evil = '<script>alert(1)</script>'
    r = CheckResult("check_x", "t", Status.WARNING, evidence=evil,
                    details={"col": evil}, recommendation=evil)
    html = AuditReport([r], inputs={"target": evil}).to_html()
    assert evil not in html
    assert "&lt;script&gt;" in html


def test_html_is_self_contained(report):
    html = report.to_html()
    assert "http://" not in html and "https://" not in html
    assert "<script" not in html


def test_excel_sheets_and_rows(report, tmp_path):
    p = tmp_path / "r.xlsx"
    report.to_excel(str(p))
    wb = load_workbook(p)
    assert wb.sheetnames == ["Tổng quan", "Kết quả", "Chi tiết"]
    ws = wb["Kết quả"]
    assert ws.max_row == 1 + len(report.results)
    names = [ws.cell(r, 1).value for r in range(2, ws.max_row + 1)]
    assert names == [r.name for r in report.results]
    assert wb["Tổng quan"]["B1"].value == report.overall_status.value
    assert ws.freeze_panes == "A2"


def test_excel_status_cell_is_colored(report, tmp_path):
    p = tmp_path / "r.xlsx"
    report.to_excel(str(p))
    ws = load_workbook(p)["Kết quả"]
    fills = {ws.cell(r, 3).value: ws.cell(r, 3).fill.fgColor.rgb for r in range(2, ws.max_row + 1)}
    assert fills["WARNING"].endswith("FFE9B3")
    assert fills["NOT_CHECKABLE"].endswith("DADFE3")


def test_excel_text_starting_with_equals_is_not_a_formula(tmp_path):
    r = CheckResult("check_x", "t", Status.WARNING, evidence="=1+1", recommendation="@SUM(A1)",
                    details={"k": "-2+3"})
    p = tmp_path / "r.xlsx"
    AuditReport([r]).to_excel(str(p))
    ws = load_workbook(p)["Kết quả"]
    assert ws.cell(2, 5).value == "=1+1" and ws.cell(2, 5).data_type == "s"
    assert ws.cell(2, 6).data_type == "s"
    assert load_workbook(p)["Chi tiết"].cell(2, 3).data_type == "s"
