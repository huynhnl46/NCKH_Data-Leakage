"""leakage_audit: công cụ kiểm toán Data Leakage cho dữ liệu học tập dạng bảng."""

from ._version import __version__
from .audit import audit
from .checks import (
    check_duplicates,
    check_group_overlap,
    check_illegitimate_feature,
    check_preprocessing,
)
from .schema import SCHEMA_VERSION, AuditReport, CheckResult, Risk, Status

__all__ = [
    "audit",
    "AuditReport",
    "CheckResult",
    "Risk",
    "Status",
    "SCHEMA_VERSION",
    "check_preprocessing",
    "check_duplicates",
    "check_illegitimate_feature",
    "check_group_overlap",
]
