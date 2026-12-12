"""Ghi kết quả mỗi lượt chạy mô hình vào reports/results.csv để kiểm tra và tái lập.

Đây là nhật ký KẾT QUẢ thực nghiệm (mỗi lượt chạy một dòng), không phải log thực thi.
Chỉ thêm dòng mới, không sửa tay các dòng cũ.
"""

import csv
import subprocess
from datetime import datetime
from pathlib import Path

# Gốc repo: .../src/leakage_audit/logger.py -> parents[2]
# Nếu cài gói vào site-packages (không dùng `pip install -e .`), hãy truyền log_file= rõ ràng.
REPO_ROOT = Path(__file__).resolve().parents[2]
LOG_FILE = REPO_ROOT / "reports" / "results.csv"

COLUMNS = [
    "run_id", "timestamp", "git_commit", "dataset", "model", "scenario", "branch",
    "seed", "split_strategy", "n_train", "n_test", "accuracy", "precision", "recall",
    "f1", "roc_auc", "fit_seconds", "status", "note",
]


def _git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short=7", "HEAD"],
            cwd=REPO_ROOT, text=True, stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return "nogit"


def make_run_id() -> str:
    """Mã lần chạy: YYYYMMDD-HHMMSS_<7 ký tự đầu của git commit>."""
    return f"{datetime.now().strftime('%Y%m%d-%H%M%S')}_{_git_commit()}"


def save_log(result: dict, log_file=LOG_FILE) -> None:
    """Thêm một dòng vào results.csv (chỉ thêm, không sửa dòng cũ)."""
    unknown = set(result) - set(COLUMNS)
    if unknown:
        raise ValueError(f"Cột không có trong COLUMNS: {sorted(unknown)}")
    row = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "git_commit": _git_commit(),
        "status": "ok",
        **result,
    }
    log_file = Path(log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    is_new = not log_file.exists() or log_file.stat().st_size == 0
    with open(log_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        if is_new:
            writer.writeheader()
        writer.writerow(row)
