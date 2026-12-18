# NCKH_Data-Leakage

**Nghiên cứu, xây dựng và đánh giá hệ thống kiểm toán rò rỉ dữ liệu (Data Leakage) trong quy trình học máy trên dữ liệu dạng bảng: ứng dụng trong bài toán dự đoán kết quả học tập sinh viên.**

> *Auditing data leakage in tabular educational ML: controlled experiments (S0–S4), a Python audit library, CLI and web dashboard.*

| | |
|---|---|
| **Trạng thái** | Đang thực hiện, giai đoạn 1 (khởi động). Khung repository, khung `audit()` và CLI cơ bản đã có; phần lớn phép kiểm tra, báo cáo, giao diện Web, notebook và thực nghiệm chưa làm. |
| **Thời gian** | 06/12/2026 – 24/02/2027 (81 ngày, 13 giai đoạn; nghỉ Tết 04/02–11/02/2027) |
| **Sản phẩm** | Thư viện Python `leakage_audit`, CLI, báo cáo HTML/Excel/PDF, giao diện Web (Streamlit), bộ thực nghiệm đối chứng S0–S4 |
| **Định hướng thi** | Cuộc thi NCKH sinh viên và Giải thưởng Euréka (dự kiến mùa 2027, theo thể lệ chính thức khi công bố) |
| **Kết quả thực nghiệm** | Chưa có. Mọi con số về hiệu năng trong tài liệu này là mục tiêu, không phải kết quả đã đạt. |

## Mục lục

1. [Giới thiệu](#1-giới-thiệu)
2. [Mục tiêu, câu hỏi và giả thuyết nghiên cứu](#2-mục-tiêu-câu-hỏi-và-giả-thuyết-nghiên-cứu)
3. [Phạm vi: 4 dạng Data Leakage](#3-phạm-vi-4-dạng-data-leakage)
4. [Dữ liệu](#4-dữ-liệu)
5. [Quy trình kiểm toán nhiều tầng](#5-quy-trình-kiểm-toán-nhiều-tầng)
6. [Thiết kế thực nghiệm có đối chứng](#6-thiết-kế-thực-nghiệm-có-đối-chứng)
7. [Hệ thống công cụ](#7-hệ-thống-công-cụ)
8. [Đánh giá công cụ](#8-đánh-giá-công-cụ)
9. [Cấu trúc repository](#9-cấu-trúc-repository)
10. [Cài đặt và chạy](#10-cài-đặt-và-chạy)
11. [Kế hoạch 13 giai đoạn](#11-kế-hoạch-13-giai-đoạn)
12. [Nhóm thực hiện và quy ước làm việc](#12-nhóm-thực-hiện-và-quy-ước-làm-việc)
13. [Đạo đức, tái lập và giấy phép](#13-đạo-đức-tái-lập-và-giấy-phép)
14. [Sau 24/02/2027 (hướng Euréka)](#14-sau-24022027-hướng-euréka)
15. [Tài liệu tham khảo](#15-tài-liệu-tham-khảo)

---

## 1. Giới thiệu

**Data Leakage** (rò rỉ dữ liệu) xảy ra khi thông tin từ tập kiểm thử, thông tin từ biến mục tiêu hoặc thông tin chỉ phát sinh sau thời điểm dự đoán xâm nhập vào quá trình huấn luyện hay đánh giá mô hình. Mô hình khi đó đạt hiệu năng cao giả tạo ở giai đoạn phát triển nhưng thất bại trên dữ liệu mới.

Trong giáo dục đại học, mô hình dự đoán kết quả học tập hay nguy cơ bỏ học thường đạt độ chính xác cao trên tập thử nghiệm. Độ tin cậy đó có thể sai lệch nếu quy trình chuẩn bị dữ liệu và huấn luyện mắc Leakage. Rà soát thủ công thì tốn thời gian và dễ bỏ sót, còn chỉ quét một tệp CSV thô mà thiếu thông tin về pipeline hay thời điểm dự đoán dễ dẫn đến kết luận sai.

Đề tài xây dựng và đánh giá một hệ thống kiểm toán theo năm hướng:

1. **Kiểm toán nhiều tầng** xuyên suốt quy trình học máy (dữ liệu đầu vào, đặc trưng, chia tập, tiền xử lý, huấn luyện/đánh giá).
2. **Đánh giá rủi ro minh bạch 4 trạng thái** (`PASS`, `WARNING`, `FAIL`, `NOT_CHECKABLE`) kèm bằng chứng và khuyến nghị khắc phục.
3. **Thực nghiệm có đối chứng** giữa dữ liệu sạch (S0), các kịch bản cài cắm (S1–S4) và kết quả sau khắc phục.
4. **Đóng gói phần mềm hoàn chỉnh:** thư viện Python, CLI, báo cáo tự động, giao diện Web.
5. **Kiểm chứng ngoài dữ liệu tự cài cắm** bằng kiểm thử mù và case study trên pipeline thực tế, để tránh kiểm chứng vòng tròn.

Đề tài không tuyên bố phát minh dạng Leakage mới. Đóng góp nằm ở việc hệ thống hóa quy trình kiểm toán, xây dựng bộ thực nghiệm đối chứng tái lập được, kiểm chứng công cụ trên pipeline thực tế và cung cấp phần mềm hỗ trợ người dùng.

## 2. Mục tiêu, câu hỏi và giả thuyết nghiên cứu

**Mục tiêu tổng quát:** nghiên cứu, xây dựng và đánh giá hệ thống kiểm toán 4 dạng Data Leakage trong quy trình học máy dự đoán kết quả học tập trên dữ liệu dạng bảng; phát triển bộ công cụ hỗ trợ phát hiện, cảnh báo minh bạch và khuyến nghị khắc phục.

**Câu hỏi nghiên cứu**

| Mã | Câu hỏi |
|---|---|
| **RQ1** | Hệ thống kiểm toán nhiều tầng có phát hiện chính xác 4 dạng Leakage được cài cắm, trong phạm vi có đủ thông tin đầu vào? |
| **RQ2** | Cơ chế đánh giá rủi ro có hạn chế được tỷ lệ cảnh báo sai trên dữ liệu sạch và phân loại minh bạch `NOT_CHECKABLE` thay vì kết luận sai là `PASS`? |
| **RQ3** | 4 dạng Leakage ảnh hưởng thế nào đến Accuracy, Precision, Recall, F1, ROC-AUC; xử lý theo khuyến nghị đưa đánh giá về mức tin cậy ra sao? |
| **RQ4** | Trên pipeline không do nhóm tạo ra (kiểm thử mù, case study), công cụ đạt mức chính xác nào so với nhãn thủ công độc lập, và các dạng rò rỉ phổ biến ra sao trong mẫu khảo sát? |

**Giả thuyết** (cần kiểm chứng bằng thực nghiệm, không phải kết luận có sẵn)

- **H1 (RQ1):** hệ thống phát hiện được phần lớn tình huống được thiết kế trong phạm vi đủ dữ liệu/metadata/pipeline (mục tiêu kiểm chứng Recall ≥ 80%) và rút ngắn thời gian rà soát so với kiểm tra thủ công.
- **H2 (RQ2):** nhờ 4 trạng thái, bằng chứng và ngưỡng hiệu chỉnh hợp lý, tỷ lệ cảnh báo sai trên dữ liệu sạch thấp (mục tiêu FPR ≤ 10% cho từng dạng) và không kết luận an toàn giả khi thiếu thông tin.
- **H3 (RQ3):** Leakage có thể làm sai lệch chỉ số (thường theo hướng lạc quan giả tạo), mức độ khác nhau theo dạng rò rỉ, tỷ lệ rò rỉ và bộ dữ liệu (không mặc định mọi kịch bản đều làm tăng mọi chỉ số); sau khắc phục hiệu năng tiệm cận baseline sạch.
- **H4 (RQ4):** trên pipeline thực tế, Recall và Precision chấp nhận được dù thấp hơn dữ liệu cài cắm; tỷ lệ `NOT_CHECKABLE` cao hơn do thiếu metadata. Không đặt giả định trước về mức phổ biến của rò rỉ.

Nếu kết quả không phù hợp giả thuyết, nhóm vẫn báo cáo trung thực và phân tích nguyên nhân.

## 3. Phạm vi: 4 dạng Data Leakage

| Dạng | Bản chất | Ví dụ trong dữ liệu học tập | Cơ chế kiểm toán | Hàm |
|---|---|---|---|---|
| **Preprocessing Leakage** | Tham số tiền xử lý (mean, std, giá trị điền khuyết, trọng số chọn biến) tính trên toàn bộ dữ liệu trước khi chia tập | Fit `StandardScaler`/`SimpleImputer` trên cả bảng rồi mới chia train/test | Kiểm tra đối tượng `Pipeline`, log hoặc dấu hiệu phân phối bất thường; `NOT_CHECKABLE` nếu chỉ có CSV thô | `check_preprocessing()` |
| **Duplicate Leakage** | Bản ghi trùng hoặc gần trùng ở cả train và test | Bản ghi kết quả học phần bị nhân bản khi ghép bảng | Băm hàng (row hashing), đối chiếu khóa định danh, đo độ tương đồng | `check_duplicates()` |
| **Target/Feature Leakage** | Biến đầu vào chứa thông tin về nhãn hoặc chỉ có sau thời điểm dự đoán | Dùng điểm thi cuối kỳ để dự đoán nguy cơ bỏ học từ đầu học kỳ | Tương quan/thông tin tương hỗ bất thường, Data Dictionary, quy tắc thời điểm dự đoán, từ khóa nghi ngờ | `check_illegitimate_feature()` |
| **Group Leakage** | Cùng sinh viên/nhóm xuất hiện ở cả train và test khi cần tổng quát hóa sang nhóm mới | Nhiều bản ghi của một Student ID bị chia ngẫu nhiên vào cả hai tập | Giao của Group ID giữa train và test; đối chiếu Random Split với Group Split | `check_group_overlap()` |

**Ngoài phạm vi:** dữ liệu hình ảnh, văn bản, dữ liệu hành vi LMS chi tiết. Dự án không khẳng định dữ liệu công khai đại diện cho dữ liệu nội bộ của một trường cụ thể tại Việt Nam.

## 4. Dữ liệu

Dữ liệu công khai từ [UCI Machine Learning Repository](https://archive.ics.uci.edu/): **3 bộ chính và 1 bộ dự phòng**. Chi tiết trong [`docs/03_data_card.md`](docs/03_data_card.md).

| # | Dataset | UCI ID | Quy mô | Nhãn | Vai trò | Giấy phép (theo trang UCI) |
|---|---|---|---|---|---|---|
| 1 | [Predict Students' Dropout and Academic Success](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success) | 697 | 4.424 sinh viên, 36 thuộc tính | Dropout / Enrolled / Graduate | **Chính**; Target/Feature Leakage theo mốc dự đoán | CC BY 4.0 |
| 2 | [Higher Education Students Performance Evaluation](https://archive.ics.uci.edu/dataset/856/higher+education+students+performance+evaluation) | 856 | 145 mẫu | Kết quả đánh giá cuối khóa | **Bổ sung**; kiểm chứng độ ổn định trên dữ liệu nhỏ | CC BY 4.0 |
| 3 | [MathE: Assessing Mathematics Learning in Higher Education](https://archive.ics.uci.edu/dataset/1031/dataset+for+assessing+mathematics+learning+in+higher+education) | 1031 | 9.546 lượt trả lời, có Student ID | Type of Answer (đúng/sai) | **Chính** cho Group Leakage thật theo Student ID | CC BY 4.0 |
| 4 | [Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance) | 320 | 649 (môn Bồ Đào Nha) / 395 (môn Toán), điểm G1, G2, G3 | G3 hoặc nhãn đạt/không đạt tạo từ G3 | **Dự phòng**, chỉ dùng nếu một bộ chính không đạt tiêu chí khóa dữ liệu ở giai đoạn 3 | CC BY 4.0 |

**Lưu ý**

- Bộ 697 không có Student ID lặp nhiều dòng; Group Leakage trên bộ này (và bộ khác thiếu ID) chỉ **mô phỏng**, gắn nhãn riêng và báo cáo riêng, không mô tả là lỗi tự nhiên.
- Bộ 856 chỉ 145 mẫu: dùng stratified split hoặc CV lặp và báo cáo khoảng tin cậy 95%.
- MathE ở mức câu hỏi học tập, không đồng nhất với kết quả cuối khóa; cần phân tích tách bạch với bộ 697.
- Bộ 320: không đưa G3 vào đặc trưng để dự đoán G3; G1, G2 chỉ dùng khi thời điểm dự đoán là sau khi có các điểm này.

**Nguồn dữ liệu kiểm chứng ngoài mẫu**

| Mức | Nội dung | Điều kiện |
|---|---|---|
| **A** (nếu được cấp) | Dữ liệu ẩn danh của một khoa/trường | Văn bản đồng ý của đơn vị; ẩn danh (hash có muối, loại họ tên, ngày sinh, thông tin liên hệ); chỉ công bố kết quả tổng hợp |
| **B** | Khoảng 20–30 notebook/repo công khai giải các bộ dữ liệu giáo dục | Tiêu chí chọn mẫu cố định trước khi chạy; nhãn thủ công do người độc lập gán trước khi chạy công cụ |
| **C** (luôn thực hiện) | Kiểm thử mù: 1–2 người ngoài nhóm cài rò rỉ vào pipeline mẫu | Người cài không biết cơ chế kiểm tra; đáp án niêm phong đến khi có kết quả |

Nhóm đặt mục tiêu chắc chắn hoàn thành Mức B và C; Mức A chỉ làm nếu có dữ liệu kịp tiến độ. Kết quả trên pipeline thực tế luôn báo cáo tách riêng với dữ liệu cài cắm.

Tải dữ liệu thủ công từ trang UCI vào `data/raw/` (không đưa lên Git), hoặc dùng gói tùy chọn `ucimlrepo` (không nằm trong `requirements.txt`):

```python
from ucimlrepo import fetch_ucirepo   # pip install ucimlrepo
data = fetch_ucirepo(id=697)          # 697, 856, 1031, 320
X, y = data.data.features, data.data.targets
```

## 5. Quy trình kiểm toán nhiều tầng

Bảy bước xuyên suốt 5 tầng kỹ thuật của một dự án học máy:

| Bước | Tầng | Nội dung |
|---|---|---|
| 1 | Bài toán | Xác định target, đơn vị dự đoán, thời điểm dự đoán, mục tiêu tổng quát hóa (mẫu mới hay sinh viên mới) |
| 2 | Dữ liệu đầu vào | Cấu trúc bảng, khóa định danh, trùng lặp nội bộ, Data Dictionary về thời điểm phát sinh từng biến |
| 3 | Chia tập | Độc lập train/validation/test: bản ghi trùng chéo, giao nhau của Group ID/Student ID |
| 4 | Đặc trưng | Biến hậu nghiệm, biến đồng nhất nhãn, tương quan bất thường |
| 5 | Tiền xử lý | scaler/imputer/encoder chỉ fit trên train |
| 6 | Tổng hợp và báo cáo | Chạy hệ thống, tổng hợp trạng thái, trích bằng chứng, đề xuất khắc phục |
| 7 | Khắc phục và tái đánh giá | Loại biến rò rỉ, sửa chia tập/tiền xử lý, chạy lại và đối chiếu trước/sau |

Checklist chi tiết: [`docs/04_data_leakage_checklist.md`](docs/04_data_leakage_checklist.md). Phương pháp và kiến trúc: [`docs/02_methodology.md`](docs/02_methodology.md).

## 6. Thiết kế thực nghiệm có đối chứng

| Kịch bản | Thiết kế cài đặt | Mục tiêu |
|---|---|---|
| **S0** Baseline sạch | Chia train/test trước (group split khi có Group ID); fit tiền xử lý chỉ trên train; không bản ghi trùng; chỉ biến hợp lệ tại thời điểm dự đoán | Mốc chuẩn; đo FPR của công cụ |
| **S1** Preprocessing | Fit scaler/imputer/bộ chọn đặc trưng trên toàn bộ dữ liệu trước khi chia | Đo sai lệch metric; thử `check_preprocessing()` |
| **S2** Duplicate | Sao chép bản ghi từ train sang test theo tỷ lệ xác định trước (ví dụ 5%, 10%, 20%) | Đo tăng hiệu năng giả; thử `check_duplicates()` |
| **S3** Target/Feature | Đưa biến hậu nghiệm (ví dụ điểm tổng kết sau mốc dự đoán) hoặc đặc trưng chứa thông tin nhãn | Đo tác động; thử `check_illegitimate_feature()` |
| **S4** Group | Random Split thay vì Group Split trên dữ liệu có nhiều bản ghi cùng Student ID | Đo lạc quan giả; thử `check_group_overlap()` |
| **S1\*–S4\*** Sau khắc phục | Áp dụng đúng khuyến nghị kiểm toán, huấn luyện lại | Kiểm chứng đưa metric về gần S0 |

- **Mô hình:** Logistic Regression, Random Forest. **Seed:** 10 seed đánh giá cố định `(15, 23, 37, 42, 51, 79, 86, 91, 105, 117)`; seed hiệu chỉnh ngưỡng công cụ `(1, 2, 3, 4, 5)` tách riêng, không trùng seed đánh giá.
- **Quy mô:** 3 dataset × 2 mô hình × 10 seed × 5 kịch bản = tối đa **300 lượt** cho S0–S4 (chưa kể nhánh khắc phục), điều chỉnh theo khả năng áp dụng Group ID của từng bộ dữ liệu.
- **Kiểm soát:** giữ cố định siêu tham số, cấu trúc chia tập theo cùng danh sách seed và phiên bản thư viện; tách bạch dữ liệu thật và mô phỏng.
- **Chỉ số mô hình:** Accuracy, Precision, Recall, F1-score, ROC-AUC.
- **Thống kê:** paired t-test hoặc Wilcoxon signed-rank, hiệu chỉnh Holm, kích thước ảnh hưởng, khoảng tin cậy 95%.
- Không diễn giải mọi mức tăng metric là bằng chứng Leakage nếu chưa kiểm tra cơ chế.

Chi tiết và định dạng trao đổi dữ liệu: [`docs/05_experimental_design.md`](docs/05_experimental_design.md).

### Tái lập: seed và nhật ký kết quả

```python
from leakage_audit.seed import EVAL_SEEDS, CALIB_SEEDS, set_global_seed, spawn_seeds
from leakage_audit.logger import make_run_id, save_log

rid = make_run_id()                      # YYYYMMDD-HHMMSS_<git commit>
for seed in EVAL_SEEDS:
    set_global_seed(seed)
    split_seed, model_seed, scenario_seed, group_seed = spawn_seeds(seed, 4)
    ...                                  # chạy mô hình
    save_log({"run_id": rid, "dataset": "697", "model": "rf", "scenario": "S0",
              "branch": "before", "seed": seed, "accuracy": 0.91})
```

- Danh sách seed được chốt trước và **không đổi** sau khi đã thấy kết quả. Với cùng một seed, S0 và S1–S4 dùng chung cách chia tập gốc để so sánh ghép cặp có nghĩa.
- Mỗi lượt chạy ghi một dòng vào `reports/results.csv` (chỉ thêm, không sửa tay) với các cột cố định: `run_id, timestamp, git_commit, dataset, model, scenario, branch, seed, split_strategy, n_train, n_test, accuracy, precision, recall, f1, roc_auc, fit_seconds, status, note`. Lượt chạy thất bại hoặc kịch bản không áp dụng được vẫn ghi một dòng với `status` (`failed`/`skipped`) và lý do trong `note`.
- Không ghi dòng dữ liệu thô hay Student ID vào kết quả hoặc log. Log lớn (`reports/runs/`) không đưa lên Git. Ngày 31/01/2027 chốt `results.csv` bằng tag Git và chỉ phân tích trên bản chốt.

Chi tiết: [`docs/07_reproducibility.md`](docs/07_reproducibility.md).

## 7. Hệ thống công cụ

Kiến trúc hai lớp: lõi thư viện Python (`leakage_audit`) kèm CLI, và giao diện Web để thao tác không cần viết mã.

```mermaid
flowchart LR
  IN["train, test, target, group_col, metadata, pipeline"] --> A["audit()"]
  A --> C1[check_preprocessing]
  A --> C2[check_duplicates]
  A --> C3[check_illegitimate_feature]
  A --> C4[check_group_overlap]
  C1 & C2 & C3 & C4 --> R["AuditReport"]
  R --> X["HTML / Excel / PDF"]
  R --> CLI["CLI: leakage-audit"]
  R --> WEB["Streamlit"]
```

### Bốn trạng thái

| Trạng thái | Ý nghĩa |
|---|---|
| `PASS` | Không phát hiện dấu hiệu vi phạm trong phạm vi dữ liệu và quy tắc kiểm tra. **Không có nghĩa** dữ liệu chắc chắn sạch. |
| `WARNING` | Dấu hiệu bất thường hoặc thiếu một phần ngữ cảnh; cần rà soát thủ công. |
| `FAIL` | Vi phạm rõ ràng theo tiêu chí, kèm bằng chứng định lượng và hướng khắc phục. |
| `NOT_CHECKABLE` | Thiếu thông tin bắt buộc (pipeline, Group ID, metadata). Không bao giờ tự coi là `PASS`. |

Trạng thái tổng của báo cáo là trạng thái xấu nhất theo thứ tự FAIL > WARNING > NOT_CHECKABLE > PASS.

### Cách dùng

Thư viện (giao diện đang hoàn thiện):

```python
from leakage_audit import audit

report = audit(
    train=train_df, test=test_df, target="pass",
    group_col="student_id",      # tùy chọn
    pipeline=fitted_pipeline,    # tùy chọn
)
print(report.summary())
report.to_dict()                 # dict theo schema (docs/08_report_schema.md)
report.to_html("report.html")    # báo cáo HTML; còn to_excel(), to_json()
```

Dòng lệnh:

```bash
leakage-audit --train train.csv --test test.csv --target pass --group-col student_id --format text
leakage-audit --train train.csv --test test.csv --target pass --format html --out report.html   # hoặc xlsx, json
```

Mã thoát: `0` PASS; `1` WARNING hoặc NOT_CHECKABLE; `2` FAIL; `3` lỗi đầu vào hoặc định dạng chưa hỗ trợ.

Giao diện Web (Streamlit + Plotly) gồm 6 màn hình: tải dữ liệu và cấu hình; thiết lập ngữ cảnh kiểm toán; tổng quan; chi tiết từng dạng rò rỉ; so sánh mô hình trước/sau xử lý; xuất báo cáo.

### Hiện trạng cài đặt

| Thành phần | Trạng thái |
|---|---|
| `audit()` và schema đầu ra (`schema.py`: `Status`, `Risk`, `CheckResult`, `AuditReport`) | Có: schema phiên bản 1.0 (`docs/08_report_schema.md`); chạy 4 phép kiểm tra, phép chưa cài đặt hoặc thiếu thông tin ghi `NOT_CHECKABLE` |
| `check_duplicates()` | Có bản đầu (đếm bản ghi trùng); ngưỡng `WARNING` tạm thời, chưa hiệu chỉnh |
| `check_preprocessing()`, `check_illegitimate_feature()`, `check_group_overlap()` | Chưa cài đặt |
| Kịch bản S1–S4 (`scenarios.py`) | Chưa cài đặt |
| `evaluate_model()` (`metrics.py`) | Accuracy, Precision, Recall, F1; chưa có ROC-AUC |
| CLI `leakage-audit` | Có: định dạng `text`, `json`, `html`, `xlsx`; chưa có `pdf` |
| `seed.py` (`EVAL_SEEDS`, `CALIB_SEEDS`, `set_global_seed`, `spawn_seeds`) | Có, kèm test |
| `logger.py` (`save_log`, `make_run_id`) ghi `reports/results.csv` | Có, kèm test; danh sách cột là đề xuất, cần nhóm chốt |
| Báo cáo HTML và Excel (`report.py`, `templates/report.html.j2`) | Có, kèm test; `details` và `recommendation` thật phụ thuộc các hàm kiểm tra chưa cài đặt |
| Báo cáo PDF | Chưa có (giai đoạn 6) |
| Web Streamlit (`app/`) | Mới là khung 6 màn hình |
| Notebook 01–07, `docs/` | Notebook còn trống; `docs/01–06` đã có nội dung theo đề cương |

### Giới hạn

Công cụ không thể xác định chắc chắn tính hợp lệ nghiệp vụ của mọi feature chỉ từ dữ liệu thô. Preprocessing Leakage cần pipeline hoặc log; Group Leakage cần Group ID đáng tin cậy. Công cụ nêu rõ đầu vào cần thiết và không bảo đảm tuyệt đối dữ liệu sạch.

## 8. Đánh giá công cụ

| Nhóm | Chỉ số và phương pháp |
|---|---|
| Khả năng phát hiện | Precision, Recall, F1 kèm Wilson CI 95%, báo cáo riêng từng dạng (mục tiêu sơ bộ Recall ≥ 80%) |
| Cảnh báo sai | FPR trên các kịch bản sạch S0 kèm Wilson CI 95% (mục tiêu sơ bộ FPR ≤ 10% cho từng dạng) |
| Hiệu năng và độ bao phủ | Runtime, tỷ lệ `NOT_CHECKABLE` trên kịch bản thiếu metadata/pipeline/ID |
| Đối chiếu công cụ hiện có | So với rà soát checklist thủ công (bấm giờ 2–3 người) và Deepchecks trên các phép kiểm tra tương thích |
| Tác động đến mô hình | Chênh lệch Accuracy, Precision, Recall, F1, ROC-AUC giữa S0, S1–S4 và sau khắc phục |
| Kiểm chứng ngoài mẫu | Kiểm thử mù và case study: Precision, Recall so với nhãn thủ công độc lập, tỷ lệ `NOT_CHECKABLE`, tỷ lệ pipeline mắc từng dạng (kèm Wilson CI 95%) |

- Bộ tình huống (dương tính cài cắm, âm tính sạch, thiếu thông tin) được **gán nhãn chuẩn trước khi chạy công cụ** và được thành viên mảng Nghiên cứu (không viết mã công cụ) rà độc lập.
- Ngưỡng phát hiện hiệu chỉnh trên tập hiệu chỉnh riêng (hoặc leave-one-dataset-out), không dùng tập đánh giá cuối.
- Các mục tiêu Recall ≥ 80% và FPR ≤ 10% do nhóm đặt trước thực nghiệm, **không phải kết quả đã đạt**.
- Lỗi do chính nhóm cài thường dễ phát hiện hơn lỗi thực tế; vì vậy kết quả trên dữ liệu cài cắm và trên pipeline thực tế được báo cáo tách riêng.

## 9. Cấu trúc repository

```text
NCKH_Data-Leakage/
├── app/
│   └── streamlit_app.py          # khung giao diện Web (6 màn hình)
├── data/
│   ├── raw/                      # dữ liệu gốc (không đưa lên Git)
│   └── processed/                # dữ liệu đã xử lý (không đưa lên Git)
├── docs/
│   ├── 01_project_overview.md
│   ├── 02_methodology.md
│   ├── 03_data_card.md
│   ├── 04_data_leakage_checklist.md
│   ├── 05_experimental_design.md
│   ├── 06_user_guide.md
│   ├── 07_reproducibility.md
│   └── 08_report_schema.md
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_baseline_S0.ipynb
│   ├── 03_scenario_S1.ipynb      # Preprocessing Leakage
│   ├── 04_scenario_S2.ipynb      # Duplicate Leakage
│   ├── 05_scenario_S3.ipynb      # Target/Feature Leakage
│   ├── 06_scenario_S4.ipynb      # Group Leakage
│   └── 07_result_analysis.ipynb
├── reports/
│   ├── figures/                  # biểu đồ
│   └── results.csv               # kết quả mỗi lượt chạy (log lớn: reports/runs/, không đưa lên Git)
├── scripts/                      # script đánh giá công cụ, tái lập kết quả
├── src/leakage_audit/
│   ├── __init__.py
│   ├── __main__.py               # python -m leakage_audit
│   ├── _version.py
│   ├── audit.py                  # hàm audit()
│   ├── checks.py                 # 4 hàm kiểm tra
│   ├── cli.py                    # lệnh leakage-audit
│   ├── logger.py                 # ghi kết quả mỗi lượt chạy vào reports/results.csv
│   ├── metrics.py                # chỉ số đánh giá mô hình
│   ├── report.py                 # xuất báo cáo HTML, Excel
│   ├── schema.py                 # schema đầu ra: Status, Risk, CheckResult, AuditReport
│   ├── scenarios.py              # tạo kịch bản S1–S4
│   ├── seed.py                   # EVAL_SEEDS, CALIB_SEEDS, set_global_seed, spawn_seeds
│   ├── templates/
│   │   └── report.html.j2        # mẫu báo cáo HTML (Jinja2)
│   └── utils.py
├── tests/
│   ├── test_audit.py
│   ├── test_checks.py
│   ├── test_cli.py
│   ├── test_logger.py
│   ├── test_metrics.py
│   ├── test_report.py
│   ├── test_scenarios.py
│   ├── test_schema.py
│   └── test_seed.py
├── .gitignore
├── pyproject.toml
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
pip install -r requirements.txt  # đầy đủ (kể cả Web, PDF)
pip install -e .                 # cài gói và lệnh leakage-audit
pytest                           # chạy unit test (cấu hình trong pytest.ini)
streamlit run app/streamlit_app.py   # mở giao diện Web (khung)
```

Chỉ cần lõi: `pip install -e .`. Thêm Web: `pip install -e ".[web]"`; thêm PDF: `pip install -e ".[pdf]"`. Hướng dẫn chi tiết: [`docs/06_user_guide.md`](docs/06_user_guide.md).

Thứ tự notebook: `01` khảo sát dữ liệu → `02` baseline S0 → `03`–`06` kịch bản S1–S4 → `07` phân tích kết quả. Notebook phải chạy lại được từ đầu đến cuối. Khi thực nghiệm hoàn tất, bổ sung lệnh tái lập một bước.

## 11. Kế hoạch 13 giai đoạn

Toàn bộ thực nghiệm cốt lõi, lõi công cụ, bản thử nghiệm Web, kiểm thử mù, case study và 80–90% báo cáo phải xong trước mốc đóng băng **31/01/2027**. Sau Tết chỉ hoàn thiện văn bản, slide, poster và tổng duyệt.

| GĐ | Thời gian | Nội dung chính |
|---|---|---|
| 1 | 06/12–12/12/2026 | Khởi động, lập GitHub/Drive, kiến trúc thư viện và `audit()`, gặp GVHD, chốt đề tài/RQ/H, khảo sát dataset, thống nhất môi trường và 10 seed |
| 2 | 13/12–19/12 | Schema đầu ra 4 trạng thái và khung báo cáo, tổng quan tài liệu, rà Deepchecks, tải dataset và kiểm tra license, khung pipeline S0 |
| 3 | 20/12–26/12 | Prototype `check_duplicates`, `check_group_overlap`, khung Pytest; chốt 3 dataset, Data Card, EDA; baseline S0; chốt Mức A hay B (26/12) |
| 4 | 27/12–02/01/2027 | `check_illegitimate_feature`; S0 chạy 10 seed; tập kiểm thử có ground truth; **Checkpoint 1** |
| 5 | 03/01–09/01 | `check_preprocessing` và CLI; kịch bản S1–S4; blind review nhãn chuẩn |
| 6 | 10/01–16/01 | `leakage_audit` v1.0, xuất HTML/Excel/PDF; thực nghiệm S1–S4 và S1\*–S4\*; **Checkpoint 2** |
| 7 | 17/01–23/01 | Web alpha (màn hình 3–4) và màn hình 1–2; đánh giá nội bộ công cụ; kiểm thử mù (Mức C); phân tích thống kê |
| 8 | 24/01–30/01 | Web beta (màn hình 5–6); đo Runtime, Wilson CI; đối chiếu Deepchecks/thủ công; case study; **Kiểm luyện 1** (30/01) |
| 9 | 31/01–03/02 | **Đóng băng mã nguồn, dữ liệu, kết quả (31/01)**; chạy lại toàn bộ; báo cáo đạt 80–90% |
| 10 | 04/02–11/02 | **Nghỉ Tết** (mùng 1 là 06/02/2027), không giao việc mới |
| 11 | 12/02–15/02 | Họp khởi động sau Tết (15/02); ghép báo cáo; README; slide, poster; kiểm tra ẩn danh/metadata |
| 12 | 16/02–20/02 | Kiểm thử đóng gói trên máy khác; tổng duyệt demo; checklist tái lập; **chốt nội bộ (20/02)**, Kiểm luyện 2 và 3 |
| 13 | 21/02–24/02 | Kiểm tra định dạng và liên kết; upload thử (23/02); **nộp hồ sơ (24/02)** và lưu biên nhận |

Lịch sẽ được điều chỉnh khi có thể lệ chính thức của cuộc thi.

## 12. Nhóm thực hiện và quy ước làm việc

| Vai trò | Phụ trách |
|---|---|
| **Trưởng nhóm, Công cụ và Demo** | Điều phối, họp checkpoint, làm việc với GVHD; thư viện `leakage_audit`, CLI, Web (màn hình 3–6), báo cáo HTML/Excel/PDF, unit test, đánh giá công cụ, README, demo |
| **Nghiên cứu** | Tổng quan, RQ/H, checklist, tiêu chí chọn mẫu Mức B, blind review nhãn chuẩn, đối chiếu thủ công/Deepchecks, viết báo cáo, chuẩn hóa trích dẫn/DOI |
| **Dữ liệu** | Dataset, license, Data Card, Data Dictionary, EDA, ground truth, mẫu case study, kiểm thử mù, Web (màn hình 1–2), slide, poster |
| **Mô hình và Thực nghiệm** | Pipeline S0, kịch bản S1–S4 và nhánh khắc phục, 10 seed, chỉ số, kiểm định thống kê, biểu đồ, nhãn thủ công Mức B |

Quy ước: mỗi thành viên làm trên nhánh riêng và hợp nhất qua pull request; họp nhóm hằng tuần; ghi seed, cấu hình và phiên bản thư viện cho mỗi lần chạy. Bảng phân công theo ngày kèm Gantt nằm trong tệp Excel kế hoạch của nhóm.

## 13. Đạo đức, tái lập và giấy phép

- **Bản quyền dữ liệu:** chỉ dùng dữ liệu công khai có giấy phép rõ ràng (CC BY 4.0 trên UCI) và trích dẫn đầy đủ nguồn. Với pipeline công khai ở Mức B, tuân thủ giấy phép từng repo và chỉ công bố kết quả tổng hợp.
- **Bảo mật:** không đưa dữ liệu cá nhân định danh vào mã nguồn hoặc báo cáo công khai; dữ liệu Mức A (nếu có) phải ẩn danh và có văn bản đồng ý.
- **Tái lập:** lưu phiên bản dữ liệu, danh sách seed cố định (`EVAL_SEEDS`, `CALIB_SEEDS`), tệp cấu hình, phiên bản thư viện (`requirements.txt`) và hướng dẫn chạy lại toàn bộ kết quả.
- **Minh bạch học thuật:** phân định rõ lỗi tự nhiên và dữ liệu cài cắm mô phỏng; công bố giới hạn của hệ thống; không coi `PASS` là bảo đảm tuyệt đối không có Data Leakage; báo cáo cả kết quả thuận lợi và không thuận lợi.
- **Ẩn danh:** nếu thể lệ yêu cầu, kiểm tra README, notebook, metadata, URL và lịch sử commit trước khi nộp.
- **Giấy phép mã nguồn:** chưa xác định. Cần chọn giấy phép (ví dụ MIT) trước khi công khai repository và kiểm tra điều kiện của từng dataset.

## 14. Sau 24/02/2027 (hướng Euréka)

Nằm ngoài 13 giai đoạn, phụ thuộc thể lệ chính thức của mùa Euréka mới (mùa 2026 nhận hồ sơ 01–25/9/2026, vòng sơ khảo do trường thực hiện):

- 03–05/2027: mở rộng case study (Mức A nếu được cấp, mở rộng mẫu Mức B), phát hành `leakage_audit` lên PyPI, gửi bài hội nghị/tạp chí hoặc đăng preprint, tham gia thi NCKH cấp trường (nếu có).
- 06–08/2027: video demo 3 phút, poster, tập chất vấn với giảng viên ngoài nhóm.
- Dự kiến 08–09/2027: theo dõi thông báo và nộp hồ sơ ngay khi mở đợt.

## 15. Tài liệu tham khảo

Danh mục định hướng; thông tin thư mục cần được kiểm tra lại trên nguồn chính thức trước khi nộp.

1. Kapoor, S., & Narayanan, A. (2023). Leakage and the Reproducibility Crisis in Machine-Learning-Based Science. *Patterns*, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
2. scikit-learn. *Common pitfalls and recommended practices*. https://scikit-learn.org/stable/common_pitfalls.html
3. scikit-learn. *Pipelines and composite estimators*. https://scikit-learn.org/stable/modules/compose.html
4. Deepchecks Documentation. *Data Integrity and Train-Test Validation Checks*. https://docs.deepchecks.com/
5. UCI Machine Learning Repository. *Predict Students' Dropout and Academic Success* (ID 697). https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success
6. UCI Machine Learning Repository. *Higher Education Students Performance Evaluation* (ID 856). https://archive.ics.uci.edu/dataset/856/higher+education+students+performance+evaluation
7. UCI Machine Learning Repository. *MathE: Assessing Mathematics Learning in Higher Education* (ID 1031). https://archive.ics.uci.edu/dataset/1031/dataset+for+assessing+mathematics+learning+in+higher+education
8. UCI Machine Learning Repository. *Student Performance* (ID 320). https://archive.ics.uci.edu/dataset/320/student+performance
9. Giải thưởng Euréka (trang chính thức). https://eureka.khoahoctre.com.vn/
