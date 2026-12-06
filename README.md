# NCKH_Data-Leakage

**Xây dựng và đánh giá quy trình kiểm toán rò rỉ dữ liệu (Data Leakage) trong mô hình học máy dự đoán kết quả học tập trên dữ liệu dạng bảng tại trường đại học.**

> Auditing data leakage in tabular educational ML: controlled experiments (S0–S4) and an automated Python audit tool.

**Trạng thái:** đang thực hiện (06/12/2026 – 24/02/2027). Các phần "dự kiến" bên dưới là thiết kế, chưa phải kết quả đã đạt được. Dự án chưa công bố kết quả thực nghiệm nào.

## 1. Giới thiệu

Data Leakage xảy ra khi thông tin không có sẵn tại thời điểm dự đoán thực tế, hoặc thông tin từ tập đánh giá, bị đưa vào quá trình huấn luyện hay đánh giá mô hình. Khi đó chỉ số như AUROC hay F1 có thể cao hơn năng lực dự đoán thật.

Dự án gồm ba phần:

1. **Quy trình kiểm toán** gồm 7 bước, kèm checklist cho 4 dạng Leakage.
2. **Thực nghiệm có kiểm soát** đo mức ảnh hưởng của từng dạng Leakage lên các chỉ số mô hình.
3. **Công cụ Python `leakage_audit`** hỗ trợ kiểm tra tự động và xuất báo cáo.

Dự án không đề xuất dạng Leakage mới. Đóng góp nằm ở việc hệ thống hóa, thực nghiệm có kiểm soát và đánh giá trong bối cảnh dữ liệu học tập dạng bảng.

## 2. Phạm vi: 4 dạng Leakage

| Dạng                   | Mô tả ngắn                                                 | Hàm kiểm tra                   |
| ---------------------- | ---------------------------------------------------------- | ------------------------------ |
| Preprocessing Leakage  | Scaler, imputer, encoder được fit trên cả train và test    | `check_preprocessing()`        |
| Duplicate Leakage      | Bản ghi trùng hoặc gần trùng ở cả train và test            | `check_duplicates()`           |
| Target/Feature Leakage | Biến chứa thông tin nhãn hoặc chỉ có sau thời điểm dự đoán | `check_illegitimate_feature()` |
| Group Leakage          | Cùng sinh viên/nhóm xuất hiện ở cả train và test           | `check_group_overlap()`        |

## 3. Thiết kế thực nghiệm

| Kịch bản | Nội dung                                                  |
| -------- | --------------------------------------------------------- |
| S0       | Baseline sạch (chia tập trước, tiền xử lý trong Pipeline) |
| S1       | Preprocessing Leakage                                     |
| S2       | Duplicate Leakage (tỷ lệ trùng xác định trước)            |
| S3       | Target/Feature Leakage                                    |
| S4       | Group Leakage (random split so với group split)           |

- Mô hình: Logistic Regression, Random Forest.
- Chỉ số: Accuracy, Precision, Recall, F1-score, ROC-AUC (khi phù hợp).
- 10 random seed cho mỗi điều kiện; kiểm định ghép cặp so với S0 (paired t-test hoặc Wilcoxon, điều chỉnh Holm), kèm khoảng tin cậy 95%.
- Quy mô lý thuyết tối đa: 3 dataset × 2 mô hình × 10 seed × 5 kịch bản = 300 lượt. Số lượt thực tế phụ thuộc kịch bản áp dụng được trên từng dataset.
- Dữ liệu mô phỏng (ví dụ Group ID giả lập) luôn được gắn nhãn và báo cáo riêng, không trình bày như dữ liệu thực.

## 4. Dữ liệu

Dữ liệu công khai từ [UCI Machine Learning Repository](https://archive.ics.uci.edu/):

| Dataset                                                   | Liên kết                                                                                                |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| Predict Students' Dropout and Academic Success            | https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success                   |
| Higher Education Students Performance Evaluation          | https://archive.ics.uci.edu/dataset/856/higher+education+students+performance+evaluation                |
| MathE: Assessing Mathematics Learning in Higher Education | https://archive.ics.uci.edu/dataset/1031/dataset+for+assessing+mathematics+learning+in+higher+education |

Mỗi dataset có một Data Card trong `docs/` ghi nguồn, ngày tải, giấy phép, số dòng/cột, biến mục tiêu và các biến bị loại. Giấy phép cần được xác nhận trực tiếp trên từng trang dataset. Không đưa lại dữ liệu gốc lên repository nếu giấy phép không cho phép.

## 5. Công cụ `leakage_audit` (dự kiến)

Mỗi phép kiểm tra trả về một trong bốn trạng thái:

| Trạng thái      | Ý nghĩa                                                                                           |
| --------------- | ------------------------------------------------------------------------------------------------- |
| `PASS`          | Không phát hiện dấu hiệu vi phạm trong phạm vi kiểm tra (không đồng nghĩa dữ liệu chắc chắn sạch) |
| `WARNING`       | Có dấu hiệu đáng ngờ hoặc thiếu thông tin, cần rà soát thủ công                                   |
| `FAIL`          | Phát hiện vi phạm theo tiêu chí đã định nghĩa                                                     |
| `NOT_CHECKABLE` | Không đủ dữ liệu, metadata, Group ID hoặc thông tin pipeline                                      |

Ví dụ giao diện sử dụng (bản thiết kế, chưa phải API cuối cùng):

```python
from leakage_audit import audit

report = audit(
    train=train_df,
    test=test_df,
    target="pass",
    group_col="student_id",      # tùy chọn
    pipeline=fitted_pipeline,    # tùy chọn
)
report.summary()
report.to_html("reports/leakage_report.html")
```

Đầu ra dự kiến: báo cáo HTML/Excel (trạng thái, bằng chứng, mức độ rủi ro, gợi ý khắc phục) và giao diện dòng lệnh (CLI).

**Giới hạn:** phát hiện Preprocessing Leakage cần pipeline hoặc log xử lý; Group Leakage cần Group ID đáng tin cậy; tính hợp lệ nghiệp vụ của biến cần người có chuyên môn xác nhận.

## 6. Đánh giá công cụ

- Tập dương tính: pipeline được cài lỗi có chủ ý (S1–S4), có nhãn chuẩn định trước.
- Tập âm tính: pipeline sạch theo S0.
- Chỉ số: Recall, Precision, False Positive Rate, runtime, tỷ lệ `NOT_CHECKABLE`, kèm khoảng tin cậy Wilson 95%.
- Ngưỡng phát hiện hiệu chỉnh trên tập riêng; dùng leave-one-dataset-out khi điều kiện cho phép.
- Mục tiêu đề xuất trước thực nghiệm: Recall ≥ 80%, FPR ≤ 20%. Đây là mục tiêu, không phải kết quả đã đạt.
- Lỗi do chính nhóm cài đặt có thể dễ phát hiện hơn lỗi thực tế, nên kết quả chỉ phản ánh điều kiện thử nghiệm có kiểm soát.

## 7. Cấu trúc thư mục

```text
NCKH_Data-Leakage/
├── data/
│   ├── raw/                  # dữ liệu gốc (không đưa lên nếu giấy phép không cho phép)
│   └── processed/
├── docs/
│   ├── 01_project_overview.md
│   ├── 02_methodology.md
│   ├── 03_data_card.md
│   ├── 04_data_leakage_checklist.md
│   ├── 05_experimental_design.md
│   └── 06_user_guide.md
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_baseline_S0.ipynb
│   ├── 03_scenario_S1.ipynb  # S1–S4: Preprocessing, Duplicate, Target/Feature, Group
│   ├── 04_scenario_S2.ipynb
│   ├── 05_scenario_S3.ipynb
│   ├── 06_scenario_S4.ipynb
│   └── 07_result_analysis.ipynb
├── reports/
│   └── figures/              # biểu đồ; results.csv và báo cáo HTML/Excel lưu tại reports/
├── src/leakage_audit/
│   ├── __init__.py
│   ├── checks.py             # 4 hàm kiểm tra
│   ├── metrics.py
│   ├── report.py
│   ├── scenarios.py          # tạo kịch bản S1–S4
│   └── utils.py
├── tests/
│   ├── test_checks.py
│   ├── test_metrics.py
│   └── test_scenarios.py
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## 8. Cài đặt và tái lập (sẽ cập nhật)

```bash
git clone <đường-dẫn-repository>
cd NCKH_Data-Leakage
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest                           # chạy unit test (cấu hình trong pytest.ini)
```

Seed, cấu hình và phiên bản thư viện được ghi lại cho từng lần chạy. Notebook phải chạy lại được từ đầu đến cuối. Lệnh tái lập một bước sẽ được bổ sung khi hoàn thiện.

## 9. Quy ước làm việc

- Mỗi thành viên làm trên nhánh riêng và hợp nhất qua pull request.
- Họp nhóm 30–45 phút mỗi tuần.
- Không đưa dữ liệu cá nhân hoặc dữ liệu có giấy phép hạn chế lên repository.
- Nếu thể lệ cuộc thi yêu cầu ẩn danh, kiểm tra README, notebook, metadata và lịch sử commit trước khi nộp.

## 10. Tài liệu tham khảo định hướng

- Kapoor, S., & Narayanan, A. (2023). Leakage and the Reproducibility Crisis in Machine-Learning-Based Science. _Patterns_, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
- scikit-learn. Common pitfalls and recommended practices. https://scikit-learn.org/stable/common_pitfalls.html
- scikit-learn. Pipeline and composite estimators. https://scikit-learn.org/stable/modules/compose.html

Danh mục đầy đủ nằm trong đề cương. Thông tin thư mục (tác giả, năm, DOI) cần được kiểm tra lại trước khi nộp.

## 11. Giấy phép

Chưa xác định. Cần chọn giấy phép mã nguồn (ví dụ MIT) và kiểm tra điều kiện của từng dataset trước khi công khai repository.
