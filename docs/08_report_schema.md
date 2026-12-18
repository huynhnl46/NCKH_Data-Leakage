# 08. Schema đầu ra và báo cáo

Nguồn dữ liệu duy nhất là `AuditReport.to_dict()`. HTML, Excel và JSON đều sinh từ dict này nên luôn khớp nhau (PDF sẽ thêm ở giai đoạn 6). Mã: `src/leakage_audit/schema.py` (schema) và `report.py` (xuất báo cáo).

## 1. Báo cáo (`AuditReport.to_dict()`)

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `schema_version` | str | Phiên bản schema (hiện `"1.0"`); tăng khi đổi tên/xóa trường |
| `tool_version` | str | Phiên bản `leakage_audit` |
| `generated_at` | str | Thời điểm tạo (ISO 8601) |
| `inputs` | dict | Tóm tắt đầu vào: `n_train`, `n_test`, `n_columns`, `target`, `group_col`, `has_pipeline`. **Không chứa dòng dữ liệu thô** |
| `overall_status` | str | Trạng thái tổng: FAIL > WARNING > NOT_CHECKABLE > PASS |
| `counts` | dict | Số phép kiểm tra theo từng trạng thái |
| `results` | list | Danh sách kết quả từng phép kiểm tra (mục 2) |

## 2. Kết quả một phép kiểm tra (`CheckResult`)

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `name` | str | Tên hàm: `check_preprocessing`, `check_duplicates`, `check_illegitimate_feature`, `check_group_overlap` |
| `leakage_type` | str | Preprocessing, Duplicate, Target/Feature, Group |
| `status` | str | `PASS` / `WARNING` / `FAIL` / `NOT_CHECKABLE` |
| `risk` | str | `low` / `medium` / `high` / `unknown`. Bỏ trống thì tự suy ra: PASS→low, WARNING→medium, FAIL→high, NOT_CHECKABLE→unknown |
| `evidence` | str | Bằng chứng hoặc lý do, dành cho người đọc (kể cả lý do NOT_CHECKABLE) |
| `recommendation` | str | Gợi ý khắc phục hoặc việc cần làm tiếp |
| `details` | dict | Số liệu máy đọc được (JSON hóa được; kiểu NumPy tự chuyển) |
| `missing_inputs` | list[str] | Đầu vào còn thiếu khi NOT_CHECKABLE, ví dụ `["pipeline"]`, `["group_col"]` |

Ví dụ:

```json
{
  "schema_version": "1.0", "tool_version": "0.1.0", "generated_at": "2026-12-18T11:58:33",
  "inputs": {"n_train": 3539, "n_test": 885, "n_columns": 37, "target": "Target",
             "group_col": null, "has_pipeline": false},
  "overall_status": "WARNING",
  "counts": {"FAIL": 0, "WARNING": 1, "NOT_CHECKABLE": 3, "PASS": 0},
  "results": [
    {"name": "check_duplicates", "leakage_type": "Duplicate", "status": "WARNING", "risk": "medium",
     "evidence": "12 bản ghi trùng giữa train và test",
     "recommendation": "Kiểm tra và xử lý trùng lặp trước khi chia tập",
     "details": {"n_duplicates": 12, "duplicate_rate_test": 0.024}, "missing_inputs": []}
  ]
}
```

## 3. Quy tắc trạng thái (đề xuất, ngưỡng số là tạm thời)

Ngưỡng sẽ hiệu chỉnh trên tập hiệu chỉnh riêng (`CALIB_SEEDS`), không dùng tập đánh giá cuối.

| Hàm | NOT_CHECKABLE | PASS | WARNING | FAIL |
|---|---|---|---|---|
| `check_preprocessing` | Không có pipeline/log, hoặc dữ liệu thô không có dấu hiệu để kết luận | Tham số đã fit khớp với train | Không phân biệt được train với train+test | Tham số khớp train+test mà không khớp train |
| `check_duplicates` | Hai bảng không có cột chung | Không có bản ghi trùng | Có bản ghi trùng đặc trưng (hiện dùng, vì dữ liệu bảng có thể trùng ngẫu nhiên) | Trùng cả khóa định danh *(chưa cài đặt)* |
| `check_illegitimate_feature` | Thiếu cả metadata lẫn dữ liệu để xét | Không biến nào bị gắn cờ | Tên biến hoặc sức dự đoán đơn biến bất thường | Biến đánh dấu "không có sẵn tại thời điểm dự đoán" vẫn được dùng, hoặc trùng hẳn nhãn |
| `check_group_overlap` | Không có `group_col`; hoặc `group_col` không có giá trị lặp | Giao của Group ID rỗng | Group ID thiếu (NaN) nhiều | Giao của Group ID khác rỗng khi cần tổng quát hóa sang nhóm mới |

Quy ước bắt buộc: phép kiểm tra chưa cài đặt hoặc thiếu thông tin ghi `NOT_CHECKABLE` kèm `evidence` hoặc `missing_inputs`, **không bao giờ tự ghi PASS**.

## 4. Báo cáo HTML (`report.to_html(path=None)`)

Trang tự chứa (CSS nhúng, không tải tài nguyên ngoài, không JavaScript), sinh từ `templates/report.html.j2` bằng Jinja2 với `autoescape` bật, nên nội dung do người dùng kiểm soát (tên cột, bằng chứng) được thoát ký tự HTML. Gồm: tiêu đề và phiên bản; trạng thái tổng và số lượng theo trạng thái; khung "Cách đọc kết quả"; bảng đầu vào; bảng kết quả từng phép kiểm tra; phần chi tiết gập mở (`details`); bảng ý nghĩa các trạng thái. Có CSS in để dùng cho xuất PDF sau này.

## 5. Báo cáo Excel (`report.to_excel(path)`)

| Sheet | Nội dung |
|---|---|
| Tổng quan | Trạng thái tổng, thời điểm, phiên bản, số lượng theo trạng thái, tóm tắt đầu vào, lưu ý cách đọc |
| Kết quả | Mỗi phép kiểm tra một dòng: phép kiểm tra, dạng, trạng thái (tô màu), rủi ro, bằng chứng, khuyến nghị, đầu vào còn thiếu |
| Chi tiết | Mỗi khóa của `details` một dòng: phép kiểm tra, khóa, giá trị |

Chuỗi bắt đầu bằng `=`, `+`, `-`, `@` được lưu dưới dạng văn bản để không bị Excel hiểu là công thức (chống công thức độc hại từ dữ liệu người dùng).

## 6. Dùng

```python
report = audit(train, test, target="pass")
report.to_dict()            # dict theo schema
report.to_json("r.json")    # JSON
report.to_html("r.html")    # HTML
report.to_excel("r.xlsx")   # Excel
```

```bash
leakage-audit --train train.csv --test test.csv --target pass --format html --out report.html
leakage-audit --train train.csv --test test.csv --target pass --format xlsx --out report.xlsx
```

## 7. Còn lại (giai đoạn sau)

- Xuất PDF (giai đoạn 6; chọn `reportlab` hoặc WeasyPrint, thử trên cả 4 máy).
- Điền `details` và `recommendation` thật khi 3 hàm kiểm tra còn lại được cài đặt.
- Hiệu chỉnh ngưỡng trạng thái; chốt thêm trường nếu nhóm cần (ví dụ danh sách chỉ số dòng vi phạm có che ID).
