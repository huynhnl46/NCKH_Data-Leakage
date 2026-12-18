"""Schema đầu ra của kiểm toán: Status, Risk, CheckResult, AuditReport.

Nguyên tắc thiết kế
- Một nguồn dữ liệu duy nhất: ``AuditReport.to_dict()``. HTML, Excel, JSON (và PDF sau này)
  đều được sinh từ dict này, nên nội dung các định dạng luôn khớp nhau.
- ``schema_version`` tăng khi thay đổi làm hỏng tương thích (đổi tên/xóa trường).
- Báo cáo KHÔNG chứa dòng dữ liệu thô: chỉ có tên cột, số lượng, tỷ lệ, mã băm.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

from ._version import __version__

SCHEMA_VERSION = "1.0"


class Status(str, Enum):
    """Bốn trạng thái kết quả của một phép kiểm tra."""

    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"
    NOT_CHECKABLE = "NOT_CHECKABLE"


class Risk(str, Enum):
    """Mức độ rủi ro. UNKNOWN dành cho NOT_CHECKABLE (chưa kiểm tra được thì chưa biết)."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    UNKNOWN = "unknown"


# Thứ tự từ xấu đến tốt, dùng để tính trạng thái tổng và để hiển thị.
STATUS_ORDER = (Status.FAIL, Status.WARNING, Status.NOT_CHECKABLE, Status.PASS)

DEFAULT_RISK = {
    Status.PASS: Risk.LOW,
    Status.WARNING: Risk.MEDIUM,
    Status.FAIL: Risk.HIGH,
    Status.NOT_CHECKABLE: Risk.UNKNOWN,
}

STATUS_MEANING = {
    Status.PASS: "Không phát hiện dấu hiệu vi phạm trong phạm vi kiểm tra. "
    "Không phải bảo đảm dữ liệu chắc chắn sạch.",
    Status.WARNING: "Có dấu hiệu bất thường hoặc thiếu một phần ngữ cảnh; cần rà soát thủ công.",
    Status.FAIL: "Vi phạm rõ ràng theo tiêu chí kiểm tra, kèm bằng chứng và hướng khắc phục.",
    Status.NOT_CHECKABLE: "Thiếu thông tin bắt buộc (pipeline, Group ID, metadata) để kiểm tra. "
    "Không được coi là PASS.",
}


def to_jsonable(obj: Any) -> Any:
    """Chuyển giá trị (kể cả kiểu NumPy, Enum, Path) sang kiểu JSON được."""
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return to_jsonable(obj.tolist())
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, Path):
        return str(obj)
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    return str(obj)


@dataclass
class CheckResult:
    """Kết quả của một phép kiểm tra."""

    name: str  # tên hàm kiểm tra, ví dụ "check_duplicates"
    leakage_type: str  # Preprocessing / Duplicate / Target/Feature / Group
    status: Status
    evidence: str = ""  # bằng chứng hoặc lý do (kể cả lý do NOT_CHECKABLE), cho người đọc
    risk: Any = ""  # Risk; để trống thì tự suy ra từ status
    recommendation: str = ""  # gợi ý khắc phục
    details: Dict[str, Any] = field(default_factory=dict)  # số liệu máy đọc được
    missing_inputs: List[str] = field(default_factory=list)  # đầu vào còn thiếu (NOT_CHECKABLE)

    def __post_init__(self) -> None:
        self.status = Status(self.status)
        self.risk = Risk(self.risk) if self.risk else DEFAULT_RISK[self.status]

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "leakage_type": self.leakage_type,
            "status": self.status.value,
            "risk": self.risk.value,
            "evidence": self.evidence,
            "recommendation": self.recommendation,
            "details": to_jsonable(self.details),
            "missing_inputs": list(self.missing_inputs),
        }


@dataclass
class AuditReport:
    """Báo cáo tổng hợp kết quả của audit()."""

    results: List[CheckResult] = field(default_factory=list)
    inputs: Dict[str, Any] = field(default_factory=dict)  # tóm tắt đầu vào, không chứa dữ liệu thô
    generated_at: str = field(
        default_factory=lambda: datetime.now().isoformat(timespec="seconds")
    )
    tool_version: str = __version__
    schema_version: str = SCHEMA_VERSION

    @property
    def overall_status(self) -> Status:
        """Trạng thái tổng: FAIL > WARNING > NOT_CHECKABLE > PASS.

        NOT_CHECKABLE đứng trên PASS vì chưa kiểm tra được thì chưa thể coi là sạch.
        """
        statuses = {r.status for r in self.results}
        for s in STATUS_ORDER[:-1]:
            if s in statuses:
                return s
        return Status.PASS

    @property
    def counts(self) -> Dict[str, int]:
        return {s.value: sum(r.status == s for r in self.results) for s in STATUS_ORDER}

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
            "schema_version": self.schema_version,
            "tool_version": self.tool_version,
            "generated_at": self.generated_at,
            "inputs": to_jsonable(self.inputs),
            "overall_status": self.overall_status.value,
            "counts": self.counts,
            "results": [r.to_dict() for r in self.results],
        }

    # Các hàm xuất nạp report.py khi cần, để tránh import vòng.
    def to_json(self, path: Optional[str] = None) -> str:
        import json

        text = json.dumps(self.to_dict(), ensure_ascii=False, indent=2)
        if path is not None:
            Path(path).write_text(text, encoding="utf-8")
        return text

    def to_html(self, path: Optional[str] = None) -> str:
        """Trả về HTML; nếu có path thì ghi ra tệp."""
        from .report import render_html

        html = render_html(self.to_dict())
        if path is not None:
            Path(path).write_text(html, encoding="utf-8")
        return html

    def to_excel(self, path: str) -> None:
        from .report import write_excel

        write_excel(self.to_dict(), path)
