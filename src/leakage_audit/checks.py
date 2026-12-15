"""Bốn hàm kiểm tra tương ứng với bốn dạng Data Leakage trong đề cương."""


def check_preprocessing(train, test, pipeline=None):
    """Preprocessing Leakage: scaler/imputer/encoder có bị fit trên cả train và test không.

    Cần pipeline hoặc log xử lý; nếu thiếu thông tin thì kết quả phải là NOT_CHECKABLE.
    """
    raise NotImplementedError("Chưa cài đặt check_preprocessing")


def check_duplicates(train, test):
    """Duplicate Leakage: kiểm tra bản ghi trùng giữa train và test."""
    duplicated = train.merge(test, how="inner")
    return len(duplicated)


def check_illegitimate_feature(df, target):
    """Target/Feature Leakage: kiểm tra các đặc trưng có khả năng tiết lộ target."""
    raise NotImplementedError("Chưa cài đặt check_illegitimate_feature")


def check_group_overlap(train, test, group_col):
    """Group Leakage: kiểm tra mã sinh viên/nhóm trùng giữa train và test."""
    raise NotImplementedError("Chưa cài đặt check_group_overlap")
