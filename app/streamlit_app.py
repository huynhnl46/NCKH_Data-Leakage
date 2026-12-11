"""Khung giao diện Web (Streamlit) của leakage_audit.

Chạy: streamlit run app/streamlit_app.py
Hiện là KHUNG: 6 màn hình theo đề cương, chưa cài đặt chức năng.
"""

import streamlit as st

SCREENS = {
    "1. Tải dữ liệu và cấu hình đầu vào": "Giai đoạn 7 (màn hình 1–2: phụ trách mảng Dữ liệu)",
    "2. Thiết lập ngữ cảnh kiểm toán": "Giai đoạn 7 (màn hình 1–2: phụ trách mảng Dữ liệu)",
    "3. Tổng quan kiểm toán": "Giai đoạn 7 (bản alpha: phụ trách mảng Công cụ)",
    "4. Chi tiết từng dạng rò rỉ": "Giai đoạn 7 (bản alpha: phụ trách mảng Công cụ)",
    "5. So sánh mô hình trước/sau xử lý": "Giai đoạn 8 (bản beta: phụ trách mảng Công cụ)",
    "6. Xuất báo cáo": "Giai đoạn 8 (bản beta: phụ trách mảng Công cụ)",
}

st.set_page_config(page_title="Kiểm toán Data Leakage", layout="wide")
st.title("Kiểm toán Data Leakage")

screen = st.sidebar.radio("Màn hình", list(SCREENS))
st.header(screen)
st.info(f"Chưa cài đặt. Dự kiến thực hiện ở {SCREENS[screen]}.")
st.caption("Kết quả kiểm toán sẽ được giữ trong st.session_state['report'].")
