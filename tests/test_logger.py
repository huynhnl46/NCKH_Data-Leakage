import csv

import pytest

from leakage_audit.logger import COLUMNS, make_run_id, save_log


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_creates_file_with_header_once(tmp_path):
    p = tmp_path / "out" / "results.csv"
    save_log({"run_id": "r1", "seed": 15}, log_file=p)
    save_log({"run_id": "r2", "seed": 23}, log_file=p)
    lines = p.read_text(encoding="utf-8").splitlines()
    assert lines[0].split(",") == COLUMNS
    assert len(lines) == 3  # 1 header + 2 dòng


def test_appends_and_keeps_old_rows(tmp_path):
    p = tmp_path / "results.csv"
    save_log({"run_id": "r1", "accuracy": 0.9}, log_file=p)
    save_log({"run_id": "r2", "accuracy": 0.8}, log_file=p)
    rows = read_rows(p)
    assert [r["run_id"] for r in rows] == ["r1", "r2"]
    assert rows[0]["accuracy"] == "0.9"


def test_columns_stay_aligned_regardless_of_key_order(tmp_path):
    p = tmp_path / "results.csv"
    save_log({"seed": 15, "run_id": "r1", "model": "rf"}, log_file=p)
    save_log({"model": "lr", "run_id": "r2", "seed": 23}, log_file=p)
    rows = read_rows(p)
    assert (rows[1]["run_id"], rows[1]["model"], rows[1]["seed"]) == ("r2", "lr", "23")


def test_unknown_column_raises(tmp_path):
    with pytest.raises(ValueError):
        save_log({"khong_co": 1}, log_file=tmp_path / "results.csv")


def test_defaults_and_failed_status(tmp_path):
    p = tmp_path / "results.csv"
    save_log({"run_id": "r1"}, log_file=p)
    save_log({"run_id": "r2", "status": "skipped", "note": "không có Group ID"}, log_file=p)
    rows = read_rows(p)
    assert rows[0]["status"] == "ok" and rows[0]["timestamp"] and rows[0]["git_commit"]
    assert rows[1]["status"] == "skipped" and rows[1]["note"] == "không có Group ID"
    assert rows[0]["accuracy"] == ""  # ô không truyền để trống


def test_make_run_id_format():
    rid = make_run_id()
    stamp, _, commit = rid.partition("_")
    assert len(stamp) == 15 and stamp[8] == "-"
    assert commit
