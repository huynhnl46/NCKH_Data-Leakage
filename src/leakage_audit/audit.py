"""Giao diện audit(): chạy 4 phép kiểm tra Data Leakage và gom kết quả thành báo cáo.

Đây là KHUNG (tuần 1). Quy ước quan trọng:
- Phép kiểm tra nào chưa cài đặt, hoặc thiếu thông tin đầu vào, được ghi là
  NOT_CHECKABLE và nêu lý do trong ``evidence``. Không bao giờ tự động ghi PASS.
- PASS chỉ có nghĩa là không phát hiện dấu hiệu trong phạm vi và thông tin được cung cấp.
"""

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, List, Optional

import pandas as pd

from .checks import (
    check_duplicates,
    check_group_overlap,
    check_illegitimate_feature,
    check_preprocessing,
)


class Status(str, Enum):
    """Bốn trạng thái kết quả của một phép kiểm tra."""

    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"
    NOT_CHECKABLE = "NOT_CHECKABLE"


@dataclass
class CheckResult:
    """Kết quả của một phép kiểm tra."""

    name: str  # tên hàm kiểm tra, ví dụ "check_duplicates"
    leakage_type: str  # Preprocessing / Duplicate / Target/Feature / Group
    status: Status
    evidence: str = ""  # bằng chứng hoặc lý do (kể cả lý do NOT_CHECKABLE)
    risk: str = ""  # mức độ rủi ro (sẽ định nghĩa ở các tuần sau)
    recommendation: str = ""  # gợi ý khắc phục
    details: dict = field(default_factory=dict)  # số liệu máy đọc được (JSON hóa được)


@dataclass
class AuditReport:
    """Báo cáo tổng hợp kết quả của audit()."""

    results: List[CheckResult] = field(default_factory=list)

    @property
    def overall_status(self) -> Status:
        """Trạng thái tổng: FAIL > WARNING > NOT_CHECKABLE > PASS.

        NOT_CHECKABLE đứng trên PASS vì chưa kiểm tra được thì chưa thể coi là sạch.
        """
        statuses = {r.status for r in self.results}
        for s in (Status.FAIL, Status.WARNING, Status.NOT_CHECKABLE):
            if s in statuses:
                return s
        return Status.PASS

    def summary(self) -> str:
        """Bảng tóm tắt dạng văn bản."""
        lines = [f"{'Phép kiểm tra':<28}{'Dạng':<16}{'Trạng thái':<15}Bằng chứng"]
        for r in self.results:
            lines.append(
                f"{r.name:<28}{r.leakage_type:<16}{r.status.value:<15}{r.evidence}"
            )
        lines.append(f"Tổng: {self.overall_status.value}")
        return "\n".join(lines)

    def __str__(self) -> str:
        return self.summary()

    def to_dict(self) -> dict:
        return {
            "overall_status": self.overall_status.value,
            "results": [
                {**asdict(r), "status": r.status.value} for r in self.results
            ],
        }

    def to_html(self, path: str) -> None:
        raise NotImplementedError("Báo cáo HTML sẽ làm ở tuần 8")

    def to_excel(self, path: str) -> None:
        raise NotImplementedError("Báo cáo Excel sẽ làm ở tuần 8")


def _not_implemented(name: str, leakage_type: str) -> CheckResult:
    return CheckResult(
        name=name,
        leakage_type=leakage_type,
        status=Status.NOT_CHECKABLE,
        evidence="Phép kiểm tra chưa được cài đặt",
    )


def _run_unimplemented(name: str, leakage_type: str, fn, *args) -> CheckResult:
    """Gọi hàm kiểm tra. Hiện các hàm chưa cài đặt nên luôn trả NOT_CHECKABLE.

    TODO: khi một hàm kiểm tra được cài đặt, chuyển kết quả của nó thành CheckResult
    (PASS/WARNING/FAIL kèm bằng chứng) thay vì NOT_CHECKABLE.
    """
    try:
        fn(*args)
    except NotImplementedError:
        pass
    return _not_implemented(name, leakage_type)


def _validate_inputs(train, test, target, group_col) -> None:
    if not isinstance(train, pd.DataFrame) or not isinstance(test, pd.DataFrame):
        raise TypeError("train và test phải là pandas.DataFrame")
    if set(train.columns) != set(test.columns):
        raise ValueError("train và test phải có cùng tập cột")
    if target not in train.columns:
        raise ValueError(f"Không tìm thấy cột target '{target}'")
    if group_col is not None and group_col not in train.columns:
        raise ValueError(f"Không tìm thấy cột nhóm '{group_col}'")


def audit(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target: str,
    group_col: Optional[str] = None,
    pipeline: Optional[Any] = None,
) -> AuditReport:
    """Chạy 4 phép kiểm tra Data Leakage và trả về AuditReport.

    Tham số
    -------
    train, test : DataFrame có cùng tập cột, gồm cả cột target.
    target : tên cột nhãn.
    group_col : (tùy chọn) cột mã sinh viên/nhóm, cần cho Group Leakage.
    pipeline : (tùy chọn) pipeline đã fit, cần cho Preprocessing Leakage.
    """
    _validate_inputs(train, test, target, group_col)
    results: List[CheckResult] = []

    # 1. Preprocessing Leakage: cần pipeline
    if pipeline is None:
        results.append(
            CheckResult(
                "check_preprocessing",
                "Preprocessing",
                Status.NOT_CHECKABLE,
                "Không có pipeline hoặc log tiền xử lý",
            )
        )
    else:
        results.append(
            _run_unimplemented(
                "check_preprocessing",
                "Preprocessing",
                check_preprocessing,
                train,
                test,
                pipeline,
            )
        )

    # 2. Duplicate Leakage: đã có bản đầu, đếm bản ghi trùng
    n_dup = check_duplicates(train, test)
    if n_dup == 0:
        results.append(
            CheckResult(
                "check_duplicates",
                "Duplicate",
                Status.PASS,
                "Không có bản ghi trùng giữa train và test",
                details={"n_duplicates": 0, "duplicate_rate_test": 0.0},
            )
        )
    else:
        # Ngưỡng tạm thời: dữ liệu bảng có thể trùng ngẫu nhiên, nên dùng WARNING.
        # Sẽ hiệu chỉnh ngưỡng trên tập hiệu chỉnh riêng ở tuần 8.
        results.append(
            CheckResult(
                "check_duplicates",
                "Duplicate",
                Status.WARNING,
                f"{n_dup} bản ghi trùng giữa train và test",
                recommendation="Kiểm tra và xử lý trùng lặp trước khi chia tập",
                details={
                    "n_duplicates": int(n_dup),
                    "duplicate_rate_test": float(n_dup) / len(test) if len(test) else 0.0,
                },
            )
        )

    # 3. Target/Feature Leakage
    results.append(
        _run_unimplemented(
            "check_illegitimate_feature",
            "Target/Feature",
            check_illegitimate_feature,
            train,
            target,
        )
    )

    # 4. Group Leakage: cần group_col
    if group_col is None:
        results.append(
            CheckResult(
                "check_group_overlap",
                "Group",
                Status.NOT_CHECKABLE,
                "Không có group_col (mã sinh viên/nhóm)",
            )
        )
    else:
        results.append(
            _run_unimplemented(
                "check_group_overlap",
                "Group",
                check_group_overlap,
                train,
                test,
                group_col,
            )
        )

    return AuditReport(results=results)
