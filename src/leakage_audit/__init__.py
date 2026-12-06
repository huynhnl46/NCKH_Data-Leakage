"""leakage_audit: công cụ kiểm toán Data Leakage cho dữ liệu học tập dạng bảng."""

from .checks import (
    check_duplicates,
    check_group_overlap,
    check_illegitimate_feature,
    check_preprocessing,
)

__version__ = "0.1.0"

__all__ = [
    "check_preprocessing",
    "check_duplicates",
    "check_illegitimate_feature",
    "check_group_overlap",
]
