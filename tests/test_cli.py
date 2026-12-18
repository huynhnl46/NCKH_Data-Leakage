import json

import pandas as pd
import pytest

from leakage_audit.cli import main


@pytest.fixture
def csv_files(tmp_path):
    train = pd.DataFrame({"id": [1, 2, 3], "x": [1, 2, 3], "y": [0, 1, 1]})
    test = pd.DataFrame({"id": [4, 5], "x": [4, 5], "y": [0, 1]})
    tr, te = tmp_path / "train.csv", tmp_path / "test.csv"
    train.to_csv(tr, index=False)
    test.to_csv(te, index=False)
    return str(tr), str(te)


def test_text_output_and_exit_code(csv_files, capsys):
    tr, te = csv_files
    code = main(["--train", tr, "--test", te, "--target", "y"])
    out = capsys.readouterr().out
    assert "check_duplicates" in out
    # còn phép NOT_CHECKABLE nên không được trả 0
    assert code == 1


def test_json_output(csv_files, capsys):
    tr, te = csv_files
    main(["--train", tr, "--test", te, "--target", "y", "--format", "json"])
    data = json.loads(capsys.readouterr().out)
    assert len(data["results"]) == 4
    assert data["overall_status"] == "NOT_CHECKABLE"


def test_html_and_xlsx_formats_write_files(csv_files, tmp_path, capsys):
    tr, te = csv_files
    html, xlsx = tmp_path / "r.html", tmp_path / "r.xlsx"
    assert main(["--train", tr, "--test", te, "--target", "y", "--format", "html", "--out", str(html)]) == 1
    assert main(["--train", tr, "--test", te, "--target", "y", "--format", "xlsx", "--out", str(xlsx)]) == 1
    assert html.exists() and xlsx.exists()
    assert "Đã ghi báo cáo" in capsys.readouterr().out


def test_unsupported_format_returns_3(csv_files):
    tr, te = csv_files
    assert main(["--train", tr, "--test", te, "--target", "y", "--format", "pdf"]) == 3


def test_bad_input_returns_3(csv_files, tmp_path):
    tr, te = csv_files
    assert main(["--train", str(tmp_path / "missing.csv"), "--test", te, "--target", "y"]) == 3
    assert main(["--train", tr, "--test", te, "--target", "nope"]) == 3
