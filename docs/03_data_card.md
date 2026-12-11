# 03. Data Card

Dữ liệu công khai từ UCI Machine Learning Repository. Giấy phép ghi theo trang UCI, cần xác nhận lại khi tải.

| # | Dataset | UCI ID | Quy mô | Nhãn | Vai trò |
|---|---|---|---|---|---|
| 1 | [Predict Students' Dropout and Academic Success](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success) | 697 | 4.424 sinh viên, 36 thuộc tính | Dropout / Enrolled / Graduate | Chính, Target/Feature Leakage theo mốc dự đoán |
| 2 | [Higher Education Students Performance Evaluation](https://archive.ics.uci.edu/dataset/856/higher+education+students+performance+evaluation) | 856 | 145 mẫu | Kết quả đánh giá cuối khóa | Bổ sung, dữ liệu nhỏ |
| 3 | [MathE](https://archive.ics.uci.edu/dataset/1031/dataset+for+assessing+mathematics+learning+in+higher+education) | 1031 | 9.546 lượt trả lời, có Student ID | Type of Answer (đúng/sai) | Chính cho Group Leakage thật |
| 4 | [Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance) | 320 | 649 (Bồ Đào Nha) / 395 (Toán) | G3 hoặc nhãn đạt/không đạt | Dự phòng, chỉ dùng nếu một bộ chính không đạt tiêu chí |

**Lưu ý:** bộ 697 không có Student ID lặp nhiều dòng; Group Leakage trên bộ này (và bộ khác không có ID) chỉ mô phỏng, báo cáo riêng. Bộ 856 nhỏ, cần stratified split hoặc CV lặp và báo cáo CI 95%. MathE ở mức câu hỏi, không đồng nhất với kết quả cuối khóa. Bộ 320: không dùng G3 để dự đoán G3; G1, G2 chỉ dùng khi thời điểm dự đoán là sau khi có điểm.

## Mẫu Data Card (điền cho từng dataset)
- Tên, nguồn tải, ngày tải, DOI, tác giả, giấy phép.
- Số dòng, số cột, biến mục tiêu, danh sách biến đầu vào.
- Biến bị loại và lý do; thời điểm khả dụng của từng biến (Data Dictionary).
- Dữ liệu thiếu, trùng lặp, Group ID, mất cân bằng lớp.
- Phần dữ liệu mô phỏng (nếu có) và quy tắc mô phỏng.

## Nguồn dữ liệu kiểm chứng ngoài mẫu
| Mức | Nội dung | Điều kiện |
|---|---|---|
| A (nếu được cấp) | Dữ liệu ẩn danh của đơn vị đào tạo | Văn bản đồng ý; ẩn danh (hash có muối); chỉ công bố kết quả tổng hợp |
| B | 20–30 notebook/repo công khai | Tiêu chí chọn mẫu cố định trước; nhãn thủ công độc lập gán trước khi chạy công cụ |
| C | Kiểm thử mù: người ngoài nhóm cài rò rỉ | Đáp án niêm phong đến khi có kết quả |
