# NCKH_Data-Leakage

**Xây dựng và đánh giá quy trình kiểm toán rò rỉ dữ liệu (Data Leakage) trong mô hình học máy dự đoán kết quả học tập trên dữ liệu dạng bảng tại trường đại học.**

> *Auditing data leakage in tabular educational ML: controlled experiments (S0–S4) and an automated Python audit tool.*

| | |
|---|---|
| **Trạng thái** | Đang thực hiện, hiện ở tuần 1 (khởi động). Khung repository đã dựng; phần lớn mã nguồn, notebook và tài liệu còn là khung. |
| **Thời gian** | 06/12/2026 – 24/02/2027 (13 tuần, tuần 10 nghỉ Tết) |
| **Ngôn ngữ** | Python (pandas, NumPy, scikit-learn) |
| **Kết quả thực nghiệm** | Chưa có. Mọi con số về hiệu năng trong tài liệu này (nếu có) là mục tiêu, không phải kết quả đã đạt. |

## Mục lục

1. [Giới thiệu](#1-giới-thiệu)
2. [Mục tiêu, câu hỏi và giả thuyết nghiên cứu](#2-mục-tiêu-câu-hỏi-và-giả-thuyết-nghiên-cứu)
3. [Phạm vi: 4 dạng Data Leakage](#3-phạm-vi-4-dạng-data-leakage)
4. [Dữ liệu](#4-dữ-liệu)
5. [Quy trình kiểm toán đề xuất](#5-quy-trình-kiểm-toán-đề-xuất)
6. [Thiết kế thực nghiệm](#6-thiết-kế-thực-nghiệm)
7. [Công cụ `leakage_audit`](#7-công-cụ-leakage_audit)
8. [Đánh giá công cụ](#8-đánh-giá-công-cụ)
9. [Cấu trúc repository](#9-cấu-trúc-repository)
10. [Cài đặt và chạy](#10-cài-đặt-và-chạy)
11. [Tiến độ và lộ trình](#11-tiến-độ-và-lộ-trình)
12. [Nhóm thực hiện và quy ước làm việc](#12-nhóm-thực-hiện-và-quy-ước-làm-việc)
13. [Đạo đức, tái lập và giấy phép](#13-đạo-đức-tái-lập-và-giấy-phép)
14. [Tài liệu tham khảo](#14-tài-liệu-tham-khảo)

---

## 1. Giới thiệu

**Data Leakage** (rò rỉ dữ liệu) xảy ra khi thông tin không có sẵn tại thời điểm dự đoán thực tế, hoặc thông tin từ tập đánh giá, bị đưa vào quá trình huấn luyện hay đánh giá mô hình. Khi đó các chỉ số như Accuracy, F1 hay ROC-AUC có thể cao hơn năng lực dự đoán thật, và mô hình không còn hiệu quả khi triển khai.

Trong giáo dục, học máy ngày càng được dùng để dự đoán kết quả học tập và phát hiện sớm sinh viên có nguy cơ bỏ học. Một mô hình đạt chỉ số cao chưa chắc đã dự đoán tốt trong thực tế nếu quá trình xây dựng hoặc đánh giá có Leakage. Ví dụ: dùng điểm cuối kỳ để dự đoán kết quả đạt/không đạt của chính kỳ đó, hoặc để cùng một sinh viên xuất hiện ở cả tập train và test.

Dự án gồm ba phần:

1. **Quy trình và checklist kiểm toán** cho 4 dạng Leakage trong dữ liệu học tập dạng bảng.
2. **Thực nghiệm có kiểm soát** đo mức ảnh hưởng của từng dạng Leakage lên các chỉ số đánh giá mô hình.
3. **Công cụ Python `leakage_audit`** hỗ trợ kiểm tra tự động và xuất báo cáo.

Dự án không đề xuất dạng Leakage mới. Đóng góp nằm ở việc áp dụng khung phân loại Leakage đã có (Kapoor & Narayanan, 2023) vào dữ liệu học tập dạng bảng, đo định lượng ảnh hưởng, và đánh giá khả năng phát hiện của một công cụ kiểm toán.

## 2. Mục tiêu, câu hỏi và giả thuyết nghiên cứu

**Mục tiêu tổng quát:** xây dựng quy trình và công cụ kiểm toán Data Leakage cho bài toán dự đoán kết quả học tập trên dữ liệu dạng bảng, đồng thời đánh giá mức độ ảnh hưởng của các dạng Leakage đến hiệu năng mô hình.

**Câu hỏi nghiên cứu**

- **RQ1:** Bốn dạng Data Leakage được chọn biểu hiện như thế nào trong quy trình xây dựng mô hình dự đoán kết quả học tập trên dữ liệu dạng bảng?
- **RQ2:** Mỗi dạng Leakage ảnh hưởng như thế nào đến các chỉ số đánh giá so với quy trình huấn luyện và đánh giá đúng?
- **RQ3:** Quy trình và công cụ kiểm toán đề xuất phát hiện các tình huống Leakage có kiểm soát với mức độ chính xác và giới hạn ra sao?

**Giả thuyết** (cần được kiểm chứng bằng thực nghiệm, không phải kết luận có sẵn)

- **H1:** Leakage có thể làm sai lệch chỉ số so với quy trình chuẩn, nhưng mức độ khác nhau theo dạng Leakage và theo bộ dữ liệu.
- **H2:** Quy trình kết hợp kiểm tra dữ liệu, thông tin nhóm và quy tắc thời điểm dự đoán có thể phát hiện phần lớn tình huống Leakage được thiết kế và có đủ thông tin đầu vào.
- **H3:** Công cụ tự động giảm thời gian rà soát các lỗi kiểm tra được bằng dữ liệu, nhưng không thay thế hoàn toàn việc xem xét ngữ cảnh nghiệp vụ và lịch sử pipeline.

Nếu kết quả không phù hợp với giả thuyết, nhóm vẫn báo cáo trung thực và phân tích nguyên nhân.

## 3. Phạm vi: 4 dạng Data Leakage

| Dạng | Mô tả | Ví dụ trong dữ liệu học tập | Cách kiểm tra dự kiến | Hàm |
|---|---|---|---|---|
| **Preprocessing Leakage** | Tham số tiền xử lý được học từ cả train và test | Fit `StandardScaler`/`Imputer` trên toàn bộ dữ liệu rồi mới chia tập | Kiểm tra pipeline/cấu hình hoặc tái hiện đối chứng; cần metadata hoặc mã nguồn | `check_preprocessing()` |
| **Duplicate Leakage** | Bản ghi giống hoặc gần giống xuất hiện ở cả train và test | Một bản ghi sinh viên/học phần lặp ở hai tập | Hash bản ghi, kiểm tra khóa định danh, phát hiện bản ghi trùng/gần trùng | `check_duplicates()` |
| **Target/Feature Leakage** | Biến đầu vào chứa trực tiếp/gián tiếp nhãn, hoặc chỉ có sau thời điểm dự đoán | Dùng trạng thái tốt nghiệp để dự đoán tốt nghiệp; dùng điểm cuối kỳ để dự đoán kết quả trước khi có điểm | Tương quan bất thường, tên biến, từ điển dữ liệu, thời điểm khả dụng; cần chuyên gia xác nhận | `check_illegitimate_feature()` |
| **Group Leakage** | Cùng một cá nhân/nhóm có mặt ở cả train và test khi cần đánh giá trên nhóm mới | Nhiều bản ghi của cùng Student ID ở cả hai tập | Giao nhau của Group ID giữa train/test; đối chiếu random split với group split | `check_group_overlap()` |

**Ngoài phạm vi:** dữ liệu hình ảnh, văn bản, dữ liệu hành vi chi tiết từ LMS, dữ liệu nội bộ chưa được cấp phép. Dự án không xây dựng mô hình triển khai cho một trường cụ thể và không khẳng định dữ liệu công khai đại diện cho dữ liệu nội bộ của trường tại Việt Nam.

## 4. Dữ liệu

Dữ liệu công khai từ [UCI Machine Learning Repository](https://archive.ics.uci.edu/). Dự kiến dùng **3 bộ dữ liệu chính** và **1 bộ dự phòng**.

| # | Dataset | UCI ID | Quy mô | Nhãn mục tiêu | Vai trò | Giấy phép (theo trang UCI) |
|---|---|---|---|---|---|---|
| 1 | [Predict Students' Dropout and Academic Success](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success) | 697 | 4.424 sinh viên, 36 thuộc tính | Dropout / Enrolled / Graduate | **Chính** | CC BY 4.0 |
| 2 | [Higher Education Students Performance Evaluation](https://archive.ics.uci.edu/dataset/856/higher+education+students+performance+evaluation) | 856 | 145 mẫu, 31 thuộc tính | Nhãn đánh giá kết quả (xác nhận tên cột khi tải) | **Bổ sung** (cỡ mẫu nhỏ) | CC BY 4.0 |
| 3 | [MathE: Assessing Mathematics Learning in Higher Education](https://archive.ics.uci.edu/dataset/1031/dataset+for+assessing+mathematics+learning+in+higher+education) | 1031 | 9.546 bản ghi câu trả lời, có Student ID | Type of Answer (đúng/sai) | **Chính** cho Group Leakage theo Student ID | CC BY 4.0 |
| 4 | [Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance) | 320 | 649 bản ghi (môn Bồ Đào Nha) và 395 bản ghi (môn Toán), hai tệp riêng | G3 hoặc nhãn đạt/không đạt tạo từ G3 | **Dự phòng**: chỉ dùng nếu một trong ba bộ trên không đạt tiêu chí | CC BY 4.0 |

**Lưu ý khi dùng từng dataset**

- **Predict Students' Dropout (697):** phải xác định rõ thời điểm dự đoán và không dùng biến chỉ xuất hiện sau thời điểm đó. Cần kiểm tra bộ dữ liệu có mã sinh viên hay không.
- **Higher Education Students Performance Evaluation (856):** cỡ mẫu nhỏ, không dùng làm bằng chứng duy nhất. Cần xác nhận mô tả biến và nhãn.
- **MathE (1031):** là dữ liệu trả lời câu hỏi, không đồng nhất với dự đoán kết quả học tập tổng thể. Cần định nghĩa rõ nhãn đúng/sai và kiểm tra phiên bản dataset.
- **Student Performance (320):** nếu dự đoán G3 thì G1 và G2 chỉ được dùng khi thời điểm dự đoán là sau khi hai điểm này đã có; nếu dự đoán trước khi kỳ học diễn ra thì không dùng G1, G2. Tuyệt đối không đưa G3 vào tập đặc trưng để dự đoán chính G3. Hai tệp môn học có thể có hồ sơ trùng nhau, cần kiểm tra trước khi ghép.

**Dữ liệu mô phỏng.** Nếu một dataset không có mã sinh viên hoặc nhóm đáng tin cậy, Group Leakage trên dataset đó chỉ được mô phỏng có kiểm soát theo quy tắc công bố rõ, và **luôn được báo cáo riêng**, không được mô tả là phát hiện Group Leakage thực tế. Quy tắc tương tự áp dụng cho mọi dữ liệu thời gian hoặc nhóm do nhóm tạo ra.

**Tiêu chí chọn dữ liệu:** có nhãn mục tiêu rõ ràng; đủ số mẫu và thuộc tính cho các mô hình cơ bản; có mô tả biến và thời điểm thu thập nếu có; có ID/Group ID, hoặc có thể thiết kế thí nghiệm mô phỏng được công bố rõ; giấy phép phù hợp.

**Data Card.** Mỗi dataset có một Data Card trong [`docs/03_data_card.md`](docs/03_data_card.md): nguồn và ngày tải, tác giả, giấy phép, số dòng/cột, biến mục tiêu, biến đầu vào, biến bị loại và lý do, các vấn đề về thiếu dữ liệu, trùng lặp, nhóm và thời gian. Giấy phép cần được xác nhận trực tiếp trên trang của từng dataset khi tải.

**Cách tải.** Tải thủ công từ trang UCI vào `data/raw/` (thư mục này không được đưa lên Git), hoặc dùng gói tùy chọn `ucimlrepo` (không nằm trong `requirements.txt`):

```python
from ucimlrepo import fetch_ucirepo   # pip install ucimlrepo
data = fetch_ucirepo(id=697)          # 697, 856, 1031, 320
X, y = data.data.features, data.data.targets
```

## 5. Quy trình kiểm toán đề xuất

1. **Xác định bài toán:** nhãn, đơn vị dự đoán, thời điểm dự đoán, mục tiêu tổng quát hóa.
2. **Khảo sát dữ liệu:** kiểu dữ liệu, giá trị thiếu, khóa định danh, bản ghi trùng, ý nghĩa và thời điểm của biến.
3. **Kiểm tra chia tập:** chiến lược random split hay group split có phù hợp với mục tiêu đánh giá.
4. **Kiểm tra tiền xử lý:** mọi bước học tham số chỉ fit trên train; ưu tiên `Pipeline`/`ColumnTransformer`.
5. **Kiểm tra feature:** rà soát biến mục tiêu, biến hậu nghiệm và biến không khả dụng tại thời điểm dự đoán.
6. **Chạy công cụ:** thực thi các phép kiểm tra, ghi trạng thái, bằng chứng và giới hạn.
7. **Khắc phục và đánh giá lại:** loại bỏ hoặc xử lý nguồn Leakage, chạy lại quy trình sạch và lưu nhật ký.

Checklist chi tiết sẽ nằm ở [`docs/04_data_leakage_checklist.md`](docs/04_data_leakage_checklist.md).

## 6. Thiết kế thực nghiệm

### Kịch bản

| Kịch bản | Mô tả | Mục đích |
|---|---|---|
| **S0** Baseline sạch | Chia train/test trước; fit tiền xử lý trên train; không trùng lặp; chỉ dùng feature hợp lệ; group split khi phù hợp | Mốc đối chứng |
| **S1** Preprocessing Leakage | Fit scaler/imputer/encoder trên toàn bộ dữ liệu trước khi chia tập | Đo ảnh hưởng của tiền xử lý dùng thông tin test |
| **S2** Duplicate Leakage | Chủ động đưa bản ghi từ train sang test theo các tỷ lệ xác định trước | Đo ảnh hưởng của bản ghi trùng giữa hai tập |
| **S3** Target/Feature Leakage | Bổ sung hoặc giữ lại biến chứa thông tin về nhãn hoặc chỉ có sau thời điểm dự đoán | Đo mức tăng hiệu năng giả tạo do feature không hợp lệ |
| **S4** Group Leakage | Random split khiến cùng Student ID/Group ID ở cả train và test; đối chiếu với group split | Đo ảnh hưởng của chia tập không độc lập theo nhóm |

### Cấu hình

- **Mô hình:** Logistic Regression và Random Forest.
- **Chỉ số:** Accuracy, Precision, Recall, F1-score, ROC-AUC (khi phù hợp với bài toán).
- **Số lần chạy:** 10 random seed cho mỗi điều kiện.
- **Quy mô lý thuyết tối đa:** 3 dataset × 2 mô hình × 10 seed × 5 kịch bản = **300 lượt**. Số lượt thực tế sẽ ít hơn nếu có kịch bản không áp dụng được (ví dụ dataset không có Group ID thì S4 chỉ chạy dạng mô phỏng, báo cáo riêng).

### Kiểm soát và thống kê

- Giữ nguyên tiền xử lý, mô hình, tham số và chiến lược đánh giá giữa các kịch bản, trừ yếu tố Leakage được chủ động thay đổi.
- Dùng cùng seed tương ứng để so sánh ghép cặp giữa S0 và các kịch bản lỗi.
- Lưu cấu hình, phiên bản thư viện, seed, kết quả và log cho từng lần chạy.
- Báo cáo trung bình, độ lệch chuẩn, khoảng tin cậy 95%; với dữ liệu nhỏ cân nhắc repeated stratified CV.
- So sánh ghép cặp với S0 bằng paired t-test (nếu đáp ứng giả định) hoặc Wilcoxon signed-rank test; điều chỉnh Holm khi so sánh nhiều lần; báo cáo kích thước ảnh hưởng, không chỉ p-value.
- Không diễn giải mọi mức tăng metric là bằng chứng Leakage nếu chưa kiểm tra cơ chế gây ra mức tăng đó.

## 7. Công cụ `leakage_audit`

### Trạng thái kiểm tra

| Trạng thái | Ý nghĩa |
|---|---|
| `PASS` | Không phát hiện dấu hiệu vi phạm trong phạm vi kiểm tra. **Không có nghĩa** dữ liệu chắc chắn không có Leakage. |
| `WARNING` | Có dấu hiệu đáng ngờ hoặc thiếu thông tin để kết luận; cần rà soát thủ công. |
| `FAIL` | Phát hiện vi phạm theo tiêu chí kiểm tra đã định nghĩa. |
| `NOT_CHECKABLE` | Không đủ dữ liệu, metadata, Group ID hoặc thông tin pipeline để kiểm tra. Không được tự động coi là `PASS`. |

### Giao diện sử dụng (bản thiết kế, chưa phải API cuối cùng)

```python
from leakage_audit import audit

report = audit(
    train=train_df,
    test=test_df,
    target="pass",
    group_col="student_id",     # tùy chọn
    pipeline=fitted_pipeline,   # tùy chọn
)
report.summary()
report.to_html("reports/leakage_report.html")
```

Đầu ra dự kiến: báo cáo HTML/Excel (trạng thái từng phép kiểm tra, bằng chứng, mức độ rủi ro, gợi ý khắc phục) và giao diện dòng lệnh (CLI) cho demo và kiểm thử.

### Hiện trạng cài đặt

| Thành phần | Trạng thái |
|---|---|
| `check_duplicates()` | Có bản đầu (đếm bản ghi trùng giữa train và test), kèm 1 unit test. Chưa trả về trạng thái PASS/WARNING/FAIL. |
| `check_preprocessing()` | Chưa cài đặt (`NotImplementedError`) |
| `check_illegitimate_feature()` | Chưa cài đặt |
| `check_group_overlap()` | Chưa cài đặt |
| Hàm tạo kịch bản S1–S4 (`scenarios.py`) | Chưa cài đặt |
| `evaluate_model()` (`metrics.py`) | Có Accuracy, Precision, Recall, F1; chưa có ROC-AUC |
| `audit()`, `Status`, `CheckResult`, `AuditReport` (`audit.py`) | Có khung (tuần 1): chạy 4 phép kiểm tra; phép chưa cài đặt hoặc thiếu thông tin ghi `NOT_CHECKABLE`, không bao giờ tự ghi `PASS` |
| Báo cáo HTML/Excel (`to_html`, `to_excel`), CLI | Chưa có (tuần 8) |
| Notebook 01–07 | Mới là khung |

### Giới hạn

Công cụ không thể xác định chắc chắn tính hợp lệ nghiệp vụ của mọi feature chỉ từ dữ liệu thô. Phát hiện Preprocessing Leakage cần pipeline hoặc log xử lý; Group Leakage cần Group ID đáng tin cậy. Vì vậy công cụ công bố rõ đầu vào cần thiết và không bảo đảm tuyệt đối rằng dữ liệu đã sạch.

## 8. Đánh giá công cụ

- **Tập dương tính:** pipeline/dataset được cài lỗi có chủ ý theo S1–S4, có nhãn chuẩn xác định trước, mô tả cách cài và bằng chứng.
- **Tập âm tính:** pipeline sạch theo S0.
- **Rà soát độc lập:** nếu có thể, một thành viên không tham gia viết hàm kiểm tra rà nhãn chuẩn (blind test).
- **Chỉ số:** Recall, Precision, False Positive Rate, runtime, tỷ lệ `NOT_CHECKABLE`, kèm khoảng tin cậy 95% Wilson cho các tỷ lệ.
- **Ngưỡng phát hiện** của công cụ được hiệu chỉnh trên tập hiệu chỉnh riêng (không dùng tập đánh giá cuối), áp dụng leave-one-dataset-out khi điều kiện cho phép.
- **Đối chứng:** checklist thủ công, phương pháp kiểm tra cơ bản và công cụ sẵn có (ví dụ Deepchecks) chạy trên cùng bộ tình huống.
- **Mục tiêu đề xuất trước thực nghiệm:** Recall ≥ 80%, FPR ≤ 20% trên bộ tình huống có kiểm soát. Đây là mục tiêu nhóm tự đặt, **không phải kết quả đã đạt**.
- **Hạn chế:** lỗi do chính nhóm cài đặt thường dễ phát hiện hơn lỗi trong dự án thực tế, nên kết quả chỉ phản ánh điều kiện thử nghiệm có kiểm soát.

## 9. Cấu trúc repository

```text
NCKH_Data-Leakage/
├── data/
│   ├── raw/                  # dữ liệu gốc (không đưa lên Git)
│   └── processed/            # dữ liệu đã xử lý (không đưa lên Git)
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
│   ├── 03_scenario_S1.ipynb      # Preprocessing Leakage
│   ├── 04_scenario_S2.ipynb      # Duplicate Leakage
│   ├── 05_scenario_S3.ipynb      # Target/Feature Leakage
│   ├── 06_scenario_S4.ipynb      # Group Leakage
│   └── 07_result_analysis.ipynb
├── reports/
│   └── figures/              # biểu đồ; results.csv và báo cáo HTML/Excel lưu tại reports/
├── src/leakage_audit/
│   ├── __init__.py
│   ├── audit.py              # audit(), Status, CheckResult, AuditReport
│   ├── checks.py             # 4 hàm kiểm tra
│   ├── metrics.py            # chỉ số đánh giá mô hình
│   ├── report.py             # xuất báo cáo
│   ├── scenarios.py          # tạo kịch bản S1–S4
│   └── utils.py
├── tests/
│   ├── test_audit.py
│   ├── test_checks.py
│   ├── test_metrics.py
│   └── test_scenarios.py
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## 10. Cài đặt và chạy

Yêu cầu: Python 3.10 trở lên.

```bash
git clone <đường-dẫn-repository>
cd NCKH_Data-Leakage
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest                           # chạy unit test (cấu hình trong pytest.ini)
```

Thứ tự chạy notebook: `01` khảo sát dữ liệu → `02` baseline S0 → `03`–`06` kịch bản S1–S4 → `07` phân tích kết quả. Notebook phải chạy lại được từ đầu đến cuối. Khi thực nghiệm hoàn tất, bổ sung vào đây lệnh tái lập một bước và vị trí lưu `reports/results.csv`.

## 11. Tiến độ và lộ trình

Kế hoạch 13 tuần. Việc lớn phải xong trước checkpoint 31/01/2027; sau Tết chỉ hoàn thiện, kiểm tra và nộp.

| Tuần | Thời gian | Nội dung chính |
|---|---|---|
| 1 | 06/12–12/12/2026 | Chốt phạm vi, tạo repo, dựng môi trường và khung package |
| 2 | 13/12–19/12 | Tổng quan tài liệu, phân tích 4 dạng Leakage, rà công cụ có sẵn, tải dataset ứng viên |
| 3 | 20/12–26/12 | Chốt 3 dataset, Data Card, EDA, protocol và thiết kế công cụ |
| 4 | 27/12–02/01/2027 | Baseline S0, prototype `check_duplicates`/`check_group_overlap` (Checkpoint 1) |
| 5 | 03/01–09/01 | Kịch bản S1–S4 và ground truth, `check_illegitimate_feature`, checklist v1 |
| 6 | 10/01–16/01 | Chạy thực nghiệm S0–S4 (2 mô hình, 10 seed); công cụ tối thiểu 3/4 hàm (Checkpoint 2) |
| 7 | 17/01–23/01 | Phân tích thống kê và biểu đồ, hoàn thiện `check_preprocessing` |
| 8 | 24/01–30/01 | Đánh giá công cụ (Recall, FPR, Precision, runtime), HTML/Excel, CLI, blind test |
| 9 | 31/01–03/02 | Chốt trước Tết: báo cáo 80–90%, đóng băng dữ liệu/mã/kết quả (checkpoint 31/01) |
| 10 | 04/02–11/02 | **Nghỉ Tết**, không giao việc mới |
| 11 | 12/02–15/02 | Check sau Tết (15/02), ghép báo cáo bản 1, kiểm tra ẩn danh/metadata, slide/poster/demo |
| 12 | 16/02–20/02 | Tổng duyệt, chốt nội bộ trước 21/02, backup |
| 13 | 21/02–24/02 | Dự phòng (22–23/02) và nộp chính thức 24/02/2027 |

Lịch sẽ được điều chỉnh khi có thể lệ chính thức của cuộc thi.

## 12. Nhóm thực hiện và quy ước làm việc

Nhóm 4 thành viên, phân công theo đầu mối chịu trách nhiệm (vẫn kiểm tra chéo lẫn nhau):

| Vai trò | Phụ trách |
|---|---|
| Nghiên cứu và tổng quan | Tổng quan tài liệu, khung 4 dạng Leakage, checklist, báo cáo, kiểm tra trích dẫn |
| Dữ liệu | Tải và xác minh dataset, giấy phép, Data Card, EDA, bộ kiểm thử mô phỏng và ground truth |
| Thực nghiệm mô hình | Pipeline S0 và S1–S4, chạy seed, chỉ số, kiểm định thống kê, biểu đồ |
| Trưởng nhóm, công cụ và demo | Quản lý tiến độ, package `leakage_audit`, báo cáo HTML/Excel, CLI, unit test, đánh giá công cụ, README, poster, demo |

**Quy ước**

- Mỗi thành viên làm trên nhánh riêng, hợp nhất qua pull request.
- Họp nhóm 30–45 phút mỗi tuần để kiểm tra tiến độ.
- Ghi seed, cấu hình và phiên bản thư viện cho mỗi lần chạy.
- Không đưa dữ liệu cá nhân, dữ liệu lớn hoặc dữ liệu có giấy phép hạn chế lên repository.

## 13. Đạo đức, tái lập và giấy phép

- Chỉ dùng dữ liệu công khai có nguồn và giấy phép rõ ràng; tuân thủ điều kiện sử dụng và trích dẫn nguồn. Không đăng lại dữ liệu gốc nếu giấy phép không cho phép.
- Ghi rõ các bước mô phỏng Leakage; không trình bày dữ liệu mô phỏng như lỗi tự nhiên.
- Báo cáo cả kết quả thuận lợi và không thuận lợi; không chỉnh sửa kết quả cho phù hợp giả thuyết.
- Không khẳng định công cụ phát hiện hoàn toàn Data Leakage, và không coi `PASS` là bảo đảm dữ liệu sạch.
- **Ẩn danh:** nếu thể lệ cuộc thi yêu cầu, kiểm tra README, notebook, metadata, URL và lịch sử commit trước khi nộp để loại thông tin nhận diện không được phép.
- **Giấy phép mã nguồn:** chưa xác định. Cần chọn giấy phép (ví dụ MIT) trước khi công khai repository. Bốn dataset đều được UCI ghi giấy phép CC BY 4.0; vẫn cần xác nhận lại trên từng trang khi tải.

## 14. Tài liệu tham khảo

Danh mục định hướng ban đầu; thông tin thư mục (tác giả, năm, DOI, trang) cần được kiểm tra lại trên nguồn chính thức trước khi nộp.

1. Kapoor, S., & Narayanan, A. (2023). Leakage and the Reproducibility Crisis in Machine-Learning-Based Science. *Patterns*, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
2. scikit-learn. *Common pitfalls and recommended practices*. https://scikit-learn.org/stable/common_pitfalls.html
3. scikit-learn. *Pipeline and composite estimators*. https://scikit-learn.org/stable/modules/compose.html
4. Realinho, V., Machado, J., Baptista, L., & Martins, M. V. (2022). Predicting Student Dropout and Academic Success. *Data*, 7(11), 146. https://doi.org/10.3390/data7110146 (dataset: https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success)
5. Yilmaz, N., & Şekeroğlu, B. (2019). *Higher Education Students Performance Evaluation* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C51G82
6. *MathE: Assessing Mathematics Learning in Higher Education* [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/1031/dataset+for+assessing+mathematics+learning+in+higher+education
7. Cortez, P. (2008). *Student Performance* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T
