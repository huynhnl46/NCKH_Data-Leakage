# 01. Tổng quan đề tài

**Tên đề tài:** Nghiên cứu, xây dựng và đánh giá hệ thống kiểm toán rò rỉ dữ liệu (Data Leakage) trong quy trình học máy trên dữ liệu dạng bảng: Ứng dụng trong bài toán dự đoán kết quả học tập sinh viên.

- **Lĩnh vực:** Khoa học dữ liệu và Trí tuệ nhân tạo.
- **Thời gian:** 06/12/2026 – 24/02/2027 (81 ngày, 13 giai đoạn; nghỉ Tết 04/02–11/02/2027).
- **Phạm vi:** 4 dạng Data Leakage: Preprocessing, Duplicate, Target/Feature, Group.
- **Sản phẩm:** thư viện Python `leakage_audit`, CLI, báo cáo HTML/Excel/PDF, giao diện Web (Streamlit), bộ thực nghiệm đối chứng S0–S4.
- **Định hướng thi:** cuộc thi NCKH sinh viên và Giải thưởng Euréka (dự kiến mùa 2027, theo thể lệ chính thức khi công bố).

## Mục tiêu
1. Tổng quan cơ sở lý thuyết và hệ thống hóa tiêu chí nhận diện 4 dạng Leakage.
2. Thiết kế quy trình kiểm toán nhiều tầng và cơ chế 4 trạng thái (PASS, WARNING, FAIL, NOT_CHECKABLE).
3. Xây dựng dữ liệu sạch (S0) và các kịch bản cài cắm có kiểm soát (S1–S4).
4. Phát triển hệ thống phần mềm: thư viện, CLI, báo cáo, Web.
5. Đánh giá định lượng khả năng phát hiện, cảnh báo sai, độ bao phủ; đo hiệu năng mô hình trước và sau khắc phục.
6. Kiểm chứng ngoài dữ liệu tự cài cắm: kiểm thử mù và case study trên pipeline thực tế.

## Câu hỏi nghiên cứu
- **RQ1:** Hệ thống có phát hiện chính xác 4 dạng Leakage được cài cắm, trong phạm vi có đủ thông tin đầu vào?
- **RQ2:** Cơ chế đánh giá rủi ro có hạn chế cảnh báo sai (FPR) trên dữ liệu sạch và phân loại minh bạch `NOT_CHECKABLE` thay vì kết luận sai là `PASS`?
- **RQ3:** 4 dạng Leakage ảnh hưởng thế nào đến Accuracy, Precision, Recall, F1, ROC-AUC; xử lý theo khuyến nghị đưa đánh giá về mức tin cậy ra sao?
- **RQ4:** Trên pipeline không do nhóm tạo ra (kiểm thử mù, case study), công cụ đạt mức chính xác nào so với nhãn thủ công độc lập?

## Giả thuyết (cần kiểm chứng, không phải kết luận)
- **H1:** phát hiện được phần lớn tình huống được thiết kế trong phạm vi đủ thông tin (mục tiêu Recall ≥ 80%) và rút ngắn thời gian rà soát so với kiểm tra thủ công.
- **H2:** giữ FPR thấp trên dữ liệu sạch (mục tiêu FPR ≤ 10% cho từng dạng) và không kết luận an toàn giả khi thiếu thông tin.
- **H3:** Leakage làm sai lệch chỉ số (thường lạc quan giả tạo) với mức độ khác nhau theo dạng, tỷ lệ và bộ dữ liệu; sau khắc phục hiệu năng tiệm cận baseline sạch.
- **H4:** trên pipeline thực tế, Recall/Precision chấp nhận được dù thấp hơn dữ liệu cài cắm; tỷ lệ `NOT_CHECKABLE` cao hơn do thiếu metadata. Không đặt giả định trước về mức phổ biến của rò rỉ.

## Phân công (theo vai trò)
| Vai trò | Phụ trách |
|---|---|
| Trưởng nhóm, Công cụ và Demo | Điều phối, `leakage_audit`, CLI, Web (màn hình 3–6), báo cáo, unit test, đánh giá công cụ, README, demo |
| Nghiên cứu | Tổng quan, RQ/H, checklist, blind review nhãn chuẩn, đối chiếu thủ công/Deepchecks, viết báo cáo |
| Dữ liệu | Dataset, license, Data Card, Data Dictionary, EDA, bộ ground truth, mẫu case study, Web (màn hình 1–2), slide/poster |
| Mô hình và Thực nghiệm | Pipeline S0, kịch bản S1–S4, nhánh khắc phục, seed, chỉ số, thống kê, nhãn thủ công Mức B |
