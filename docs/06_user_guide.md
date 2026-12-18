# 06. Hướng dẫn sử dụng

> Công cụ đang phát triển. Các mục ghi "chưa có" sẽ được bổ sung theo kế hoạch.

## Cài đặt
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt    # đầy đủ (kể cả Web, PDF)
pip install -e .                   # cài gói leakage_audit và lệnh leakage-audit
pytest
```
Chỉ cần lõi: `pip install -e .`; thêm Web: `pip install -e ".[web]"`; thêm PDF: `pip install -e ".[pdf]"`.

## Dùng như thư viện
```python
from leakage_audit import audit

report = audit(train=train_df, test=test_df, target="pass",
               group_col="student_id",     # tùy chọn, cần cho Group Leakage
               pipeline=fitted_pipeline)   # tùy chọn, cần cho Preprocessing Leakage
print(report.summary())
print(report.to_dict())                    # JSON hóa được
```
Xuất báo cáo: `report.to_json(path)`, `report.to_html(path)`, `report.to_excel(path)` (PDF chưa có, giai đoạn 6). Schema chi tiết: `docs/08_report_schema.md`.

## Dùng dòng lệnh
```bash
leakage-audit --train train.csv --test test.csv --target pass --group-col student_id --format text
leakage-audit --train train.csv --test test.csv --target pass --format json --out report.json
```
Định dạng `--format`: `text`, `json`, `html`, `xlsx` (dùng `--out` để chọn tệp). `pdf` chưa có.
Mã thoát: `0` PASS; `1` WARNING hoặc NOT_CHECKABLE; `2` FAIL; `3` lỗi đầu vào hoặc định dạng chưa hỗ trợ.

## Giao diện Web
```bash
streamlit run app/streamlit_app.py
```
Hiện mới là khung 6 màn hình (chưa cài đặt chức năng).

## Đọc kết quả
`NOT_CHECKABLE` nghĩa là thiếu thông tin để kiểm tra, **không phải** sạch. `PASS` chỉ có nghĩa không phát hiện dấu hiệu trong phạm vi và thông tin đã cung cấp.
