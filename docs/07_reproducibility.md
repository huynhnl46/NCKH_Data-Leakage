# 07. Tái lập: seed và nhật ký chạy

## Seed (`src/leakage_audit/seed.py`)
```python
from leakage_audit.seed import EVAL_SEEDS, CALIB_SEEDS, set_global_seed, spawn_seeds

EVAL_SEEDS  = (15, 23, 37, 42, 51, 79, 86, 91, 105, 117)   # 10 seed đánh giá chính
CALIB_SEEDS = (1, 2, 3, 4, 5)                              # hiệu chỉnh ngưỡng của công cụ
```
- Danh sách được **chốt trước và không đổi** sau khi đã thấy kết quả.
- `CALIB_SEEDS` không trùng `EVAL_SEEDS`: ngưỡng phát hiện hiệu chỉnh trên tập riêng, không dùng tập đánh giá cuối.
- Mỗi seed điều khiển trọn một lượt chạy. Dùng `spawn_seeds(seed, n)` để tách seed con độc lập cho từng nguồn ngẫu nhiên (chia tập, mô hình, kịch bản, nhóm mô phỏng); `set_global_seed(seed)` đặt seed cho `random` và NumPy ở đầu lượt chạy.
- Với cùng một seed, S0 và S1–S4 dùng chung cách chia tập gốc để so sánh ghép cặp có nghĩa.
- Luôn truyền `random_state` rõ ràng cho Logistic Regression và Random Forest.

## Nhật ký kết quả (`src/leakage_audit/logger.py`)
- Mỗi lượt chạy một dòng trong `reports/results.csv`, chỉ thêm dòng mới, không sửa tay.
- `run_id = make_run_id()` có dạng `YYYYMMDD-HHMMSS_<7 ký tự đầu của git commit>`.
- Cột cố định: `run_id, timestamp, git_commit, dataset, model, scenario, branch, seed, split_strategy, n_train, n_test, accuracy, precision, recall, f1, roc_auc, fit_seconds, status, note`.
- Lượt chạy thất bại hoặc kịch bản không áp dụng được vẫn ghi một dòng với `status` (`failed`/`skipped`) và lý do trong `note`.
- `roc_auc` để trống khi tập đánh giá chỉ có một lớp.
- Không ghi dòng dữ liệu thô hay Student ID vào kết quả hoặc log.

```python
from leakage_audit.logger import make_run_id, save_log

rid = make_run_id()
save_log({"run_id": rid, "dataset": "697", "model": "rf", "scenario": "S0",
          "branch": "before", "seed": 15, "accuracy": 0.91, "f1": 0.88})
```

## Đóng băng
Ngày 31/01/2027 copy `results.csv` thành bản chốt và gắn tag Git (ví dụ `results-v1`); phân tích chỉ dùng bản chốt. Log lớn (`reports/runs/`) không đưa lên Git, cất trên Drive.
