"""Chạy S0: python scripts/run_s0.py --config configs/s0.yaml
Cần cài gói trước: pip install -e .
"""
import argparse
import sys
from pathlib import Path

from leakage_audit.S0_baseline import load_config, run_all

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(ROOT / "configs" / "s0.yaml"))
    ap.add_argument("--root", default=str(ROOT), help="thư mục gốc để đọc data và ghi kết quả")
    a = ap.parse_args()
    runs, summary, problems = run_all(load_config(a.config), Path(a.root))
    print("\n=== TỔNG HỢP ===")
    if not summary.empty:
        cols = ["dataset", "model", "n_runs", "accuracy_mean", "f1_mean", "roc_auc_mean"]
        print(summary[cols].round(4).to_string(index=False))
    if problems:
        print("\n[CẢNH BÁO CHẤT LƯỢNG]")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("\nQC đạt. Đã ghi s0_runs.csv và table_s0_baseline.csv")


if __name__ == "__main__":
    main()