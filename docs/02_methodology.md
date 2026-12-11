# 02. Phương pháp và kiến trúc

## Sáu phương pháp
1. **Tổng quan tài liệu** về Data Leakage trong học máy và phân tích học tập.
2. **EDA và Data Dictionary**: phân phối, khóa định danh, dữ liệu thiếu, thời điểm khả dụng của từng biến.
3. **Thực nghiệm có đối chứng**: S0 sạch, S1–S4 cài cắm, nhánh khắc phục S1\*–S4\*, cùng tập seed.
4. **Phát triển phần mềm theo mô-đun**: `leakage_audit`, Pytest, Streamlit + Plotly.
5. **Đánh giá định lượng**: paired t-test hoặc Wilcoxon + Holm + CI 95% cho hiệu năng mô hình; Wilson CI 95% cho chỉ số phát hiện của công cụ.
6. **Kiểm chứng ngoài mẫu**: kiểm thử mù và case study.

## Quy trình kiểm toán 7 bước, 5 tầng
| Bước | Tầng | Nội dung |
|---|---|---|
| 1 | Bài toán | Xác định target, đơn vị dự đoán, thời điểm dự đoán, mục tiêu tổng quát hóa |
| 2 | Dữ liệu đầu vào | Cấu trúc bảng, khóa định danh, trùng lặp nội bộ, Data Dictionary |
| 3 | Chia tập | Độc lập train/validation/test: Duplicate Leakage, Group Leakage |
| 4 | Đặc trưng | Biến hậu nghiệm, biến đồng nhất nhãn, tương quan bất thường |
| 5 | Tiền xử lý | scaler/imputer/encoder chỉ fit trên train |
| 6 | Tổng hợp và báo cáo | 4 trạng thái, bằng chứng, khuyến nghị |
| 7 | Khắc phục và tái đánh giá | Sửa nguồn rò rỉ, chạy lại, so sánh trước/sau |

## Bốn trạng thái
| Trạng thái | Ý nghĩa |
|---|---|
| `PASS` | Không phát hiện dấu hiệu trong phạm vi kiểm tra; không phải bảo đảm dữ liệu sạch |
| `WARNING` | Dấu hiệu bất thường hoặc thiếu một phần ngữ cảnh; cần rà soát thủ công |
| `FAIL` | Vi phạm rõ ràng theo tiêu chí, kèm bằng chứng và hướng khắc phục |
| `NOT_CHECKABLE` | Thiếu thông tin bắt buộc (pipeline, Group ID, metadata); không được coi là `PASS` |

Trạng thái tổng của báo cáo lấy trạng thái xấu nhất theo thứ tự FAIL > WARNING > NOT_CHECKABLE > PASS.

## Kiến trúc
```mermaid
flowchart LR
  IN["train, test, target, group_col, metadata, pipeline"] --> A["audit()"]
  A --> C1[check_preprocessing]
  A --> C2[check_duplicates]
  A --> C3[check_illegitimate_feature]
  A --> C4[check_group_overlap]
  C1 & C2 & C3 & C4 --> R["AuditReport: Status, evidence, details, recommendation"]
  R --> X["HTML / Excel / PDF"]
  R --> CLI["CLI: leakage-audit"]
  R --> WEB["Streamlit"]
```

| Thành phần | Công nghệ |
|---|---|
| Xử lý dữ liệu | Python 3.10+, pandas, NumPy, SciPy |
| Học máy, pipeline | scikit-learn |
| Kiểm thử | Pytest |
| Web, trực quan hóa | Streamlit, Plotly |
| Báo cáo, mã nguồn | Jinja2 (HTML), openpyxl (Excel), reportlab hoặc WeasyPrint (PDF), Git/GitHub |
