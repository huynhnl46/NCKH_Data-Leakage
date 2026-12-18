"""Giao diện dòng lệnh (CLI) của leakage_audit.

Mã thoát: 0 = PASS; 1 = WARNING hoặc NOT_CHECKABLE; 2 = FAIL; 3 = lỗi đầu vào hoặc
định dạng chưa hỗ trợ. NOT_CHECKABLE không trả 0 vì chưa kiểm tra được thì chưa coi là sạch.
"""

import argparse
import sys
from typing import List, Optional

import pandas as pd

from .audit import Status, audit

EXIT_CODES = {
    Status.PASS: 0,
    Status.WARNING: 1,
    Status.NOT_CHECKABLE: 1,
    Status.FAIL: 2,
}
FORMATS = ("text", "json", "html", "xlsx", "pdf")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="leakage-audit",
        description="Kiểm toán Data Leakage cho dữ liệu học tập dạng bảng.",
    )
    p.add_argument("--train", required=True, help="Đường dẫn CSV tập train")
    p.add_argument("--test", required=True, help="Đường dẫn CSV tập test")
    p.add_argument("--target", required=True, help="Tên cột nhãn")
    p.add_argument("--group-col", default=None, help="Cột mã sinh viên/nhóm (tùy chọn)")
    p.add_argument("--format", choices=FORMATS, default="text", help="Định dạng đầu ra")
    p.add_argument("--out", default=None, help="Tệp đầu ra (mặc định: in ra màn hình)")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        train = pd.read_csv(args.train)
        test = pd.read_csv(args.test)
        report = audit(train, test, target=args.target, group_col=args.group_col)

        output = None
        if args.format == "text":
            output = report.summary()
        elif args.format == "json":
            output = report.to_json()
        elif args.format == "html":
            path = args.out or "leakage_report.html"
            report.to_html(path)
            print(f"Đã ghi báo cáo: {path}")
        elif args.format == "xlsx":
            path = args.out or "leakage_report.xlsx"
            report.to_excel(path)
            print(f"Đã ghi báo cáo: {path}")
        else:
            raise NotImplementedError("Xuất PDF sẽ làm ở giai đoạn 6")
    except NotImplementedError as exc:
        print(f"Lỗi: định dạng chưa hỗ trợ ({exc})", file=sys.stderr)
        return 3
    except (OSError, ValueError, TypeError, pd.errors.ParserError) as exc:
        print(f"Lỗi đầu vào: {exc}", file=sys.stderr)
        return 3

    if output is not None:
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(output)
        else:
            print(output)
    return EXIT_CODES[report.overall_status]


if __name__ == "__main__":
    sys.exit(main())
