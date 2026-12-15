# 05. Thiết kế thực nghiệm

## Ma trận kịch bản
| Kịch bản | Cài đặt | Mục tiêu |
|---|---|---|
| **S0** Baseline sạch | Chia train/test trước (group split khi có Group ID); fit tiền xử lý chỉ trên train; không bản ghi trùng; chỉ biến hợp lệ | Mốc đối chứng; đo FPR của công cụ |
| **S1** Preprocessing | Fit scaler/imputer/bộ chọn đặc trưng trên toàn bộ dữ liệu trước khi chia | Đo sai lệch metric; thử `check_preprocessing()` |
| **S2** Duplicate | Sao chép bản ghi từ train sang test theo tỷ lệ cố định (ví dụ 5%, 10%, 20%) | Đo tăng hiệu năng giả; thử `check_duplicates()` |
| **S3** Target/Feature | Đưa biến hậu nghiệm hoặc đặc trưng chứa thông tin nhãn | Đo tác động; thử `check_illegitimate_feature()` |
| **S4** Group | Random split trên dữ liệu có nhiều bản ghi cùng Student ID | Đo lạc quan giả; thử `check_group_overlap()` |
| **S1\*–S4\*** | Áp dụng khuyến nghị kiểm toán để khắc phục từng nguồn rò rỉ, huấn luyện lại | Kiểm chứng đưa metric về gần S0 |

## Quy mô và kiểm soát
- 3 dataset chính × 2 mô hình (Logistic Regression, Random Forest) × 10 seed × 5 kịch bản = tối đa **300 lượt** cho S0–S4, cộng nhánh khắc phục; số thực tế điều chỉnh theo khả năng áp dụng Group ID.
- Giữ cố định siêu tham số, cấu trúc chia tập theo cùng danh sách seed và phiên bản thư viện để so sánh ghép cặp.
- Dữ liệu mô phỏng (ví dụ Group ID giả lập) gắn nhãn riêng, không gộp với lỗi tự nhiên.

## Chỉ số và thống kê
- **Mô hình:** Accuracy, Precision, Recall, F1, ROC-AUC. Dữ liệu mất cân bằng thì ưu tiên macro-F1, weighted-F1, ROC-AUC kèm CI 95%.
- **So sánh ghép cặp:** paired t-test hoặc Wilcoxon signed-rank, hiệu chỉnh Holm, kích thước ảnh hưởng, CI 95%.
- **Công cụ:** Precision, Recall, F1, FPR, Runtime, Not-checkable rate, kèm Wilson CI 95%.
- **Mục tiêu sơ bộ (do nhóm đặt, chưa phải kết quả):** Recall ≥ 80%, FPR ≤ 10% cho từng dạng.

## Đánh giá công cụ
- Bộ tình huống gồm ca dương tính (cài lỗi), ca âm tính (sạch) và ca thiếu thông tin, **gán nhãn chuẩn trước khi chạy công cụ**; thành viên mảng Nghiên cứu rà độc lập (blind review).
- Ngưỡng phát hiện hiệu chỉnh trên tập hiệu chỉnh riêng (hoặc leave-one-dataset-out), không dùng tập đánh giá cuối.
- Đối chiếu với rà soát thủ công (bấm giờ 2–3 người) và công cụ sẵn có (Deepchecks) trên các phép kiểm tra tương thích.
- Kiểm thử mù (Mức C) và case study (Mức B, Mức A nếu có): báo cáo tách riêng khỏi dữ liệu cài cắm.

## Định dạng trao đổi dữ liệu (đề xuất, cần thống nhất giữa các thành viên)
Mỗi kịch bản là một thư mục gồm train, test, metadata và `ground_truth.json`, ví dụ:
```json
{"scenario": "S2", "dataset": "697", "seed": 3, "leakage": ["Duplicate"]}
```
`reports/results.csv` có các cột: `dataset, model, seed, scenario, branch (before/after), accuracy, precision, recall, f1, roc_auc`.
