# 04. Checklist kiểm toán Data Leakage

Đánh dấu từng mục khi rà soát một dự án học máy. Mục không kiểm tra được thì ghi `NOT_CHECKABLE`, không đánh `PASS`.

## Bài toán
- [ ] Đã xác định target, đơn vị dự đoán và **thời điểm dự đoán**.
- [ ] Đã xác định mục tiêu tổng quát hóa: mẫu mới hay sinh viên mới.

## Preprocessing Leakage
- [ ] Scaler, imputer, encoder, bộ chọn đặc trưng chỉ `fit` trên train.
- [ ] Dùng `Pipeline` hoặc `ColumnTransformer`; có log hoặc cấu hình để đối chiếu.
- [ ] Không có chuẩn hóa/điền khuyết toàn bộ bảng trước khi chia tập.

## Duplicate Leakage
- [ ] Không có bản ghi trùng hoặc gần trùng giữa train và test.
- [ ] Đã đối chiếu khóa định danh; trùng lặp nội bộ đã được xử lý trước khi chia tập.

## Target/Feature Leakage
- [ ] Mọi biến đầu vào có sẵn tại thời điểm dự đoán (đối chiếu Data Dictionary).
- [ ] Không dùng biến hậu nghiệm (điểm cuối kỳ, trạng thái tốt nghiệp, kết quả sau mốc dự đoán).
- [ ] Biến có tương quan/thông tin tương hỗ bất thường với target đã được giải thích.

## Group Leakage
- [ ] Giao của Student ID/Group ID giữa train và test là rỗng khi cần tổng quát hóa sang nhóm mới.
- [ ] Dùng `GroupKFold`/`GroupShuffleSplit` thay vì chia ngẫu nhiên khi có nhiều bản ghi cùng sinh viên.

## Báo cáo và khắc phục
- [ ] Đã ghi trạng thái, bằng chứng và khuyến nghị cho từng phép kiểm tra.
- [ ] Đã khắc phục, chạy lại mô hình và so sánh trước/sau.
- [ ] Đã ghi rõ giới hạn của kiểm tra (PASS không phải bảo đảm tuyệt đối).
