import pytest

SKIP = "Kịch bản chưa cài đặt (tuần 5)"


@pytest.mark.skip(reason=SKIP)
def test_s1_preprocessing_leakage():
    """S1: tham số tiền xử lý được fit trên toàn bộ dữ liệu trước khi chia tập.

    TODO: kiểm tra kết quả khác pipeline đúng (S0) và có ghi chú ground truth.
    """


@pytest.mark.skip(reason=SKIP)
def test_s2_duplicate_leakage():
    """S2: bản ghi trùng giữa train và test theo tỷ lệ xác định trước.

    TODO: kiểm tra số bản ghi trùng đúng tỷ lệ yêu cầu.
    """


@pytest.mark.skip(reason=SKIP)
def test_s3_target_leakage():
    """S3: có biến chứa thông tin nhãn hoặc chỉ có sau thời điểm dự đoán.

    TODO: kiểm tra biến rò rỉ được thêm vào và được gắn nhãn ground truth.
    """


@pytest.mark.skip(reason=SKIP)
def test_s4_group_leakage():
    """S4: cùng Student ID/Group ID xuất hiện ở cả train và test.

    TODO: kiểm tra phần giao nhau của group_col giữa train và test khác rỗng.
    """
