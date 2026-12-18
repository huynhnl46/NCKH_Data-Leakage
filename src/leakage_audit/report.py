"""Xuất báo cáo từ dict của AuditReport.to_dict(): HTML (Jinja2) và Excel (openpyxl).

Hai hàm ở đây chỉ nhận dict (không import audit/schema kiểu vòng), nên mọi định dạng
đều dựa trên cùng một nguồn dữ liệu. PDF sẽ thêm ở giai đoạn 6.
"""

import json
from pathlib import Path
from typing import Any, Dict

from jinja2 import Environment, FileSystemLoader
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .schema import STATUS_MEANING, STATUS_ORDER

TEMPLATE_DIR = Path(__file__).parent / "templates"

STATUS_COLORS = {  # nền (Excel/HTML nhạt) theo trạng thái
    "PASS": "C8E6C9",
    "WARNING": "FFE9B3",
    "FAIL": "F5C2C7",
    "NOT_CHECKABLE": "DADFE3",
}


def render_html(data: Dict[str, Any]) -> str:
    """Sinh trang HTML tự chứa (CSS nhúng, không tải tài nguyên ngoài)."""
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)), autoescape=True)
    template = env.get_template("report.html.j2")
    results = []
    for r in data["results"]:
        row = dict(r)
        row["details_json"] = json.dumps(r["details"], ensure_ascii=False, indent=2)
        results.append(row)
    legend = [(s.value, STATUS_MEANING[s]) for s in STATUS_ORDER]
    return template.render(data=data, results=results, legend=legend)


def _safe(cell, value):
    """Gán giá trị vào ô; chuỗi bắt đầu bằng = + - @ được lưu như văn bản, không thành công thức."""
    cell.value = value
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@"):
        cell.data_type = "s"


def write_excel(data: Dict[str, Any], path) -> None:
    """Ghi tệp Excel gồm 3 sheet: Tổng quan, Kết quả, Chi tiết."""
    wb = Workbook()
    bold = Font(bold=True)
    head_fill = PatternFill("solid", fgColor="D9E2F3")
    wrap = Alignment(wrap_text=True, vertical="top")

    # --- Tổng quan
    ws = wb.active
    ws.title = "Tổng quan"
    rows = [
        ("Trạng thái tổng", data["overall_status"]),
        ("Thời điểm tạo", data["generated_at"]),
        ("Phiên bản công cụ", data["tool_version"]),
        ("Phiên bản schema", data["schema_version"]),
    ]
    rows += [(f"Số phép kiểm tra {k}", v) for k, v in data["counts"].items()]
    rows += [(f"Đầu vào: {k}", v) for k, v in data["inputs"].items()]
    for i, (k, v) in enumerate(rows, start=1):
        _safe(ws.cell(i, 1), k)
        ws.cell(i, 1).font = bold
        _safe(ws.cell(i, 2), v if isinstance(v, (int, float)) else str(v))
    overall = ws.cell(1, 2)
    overall.fill = PatternFill("solid", fgColor=STATUS_COLORS[data["overall_status"]])
    overall.font = bold
    note_row = len(rows) + 2
    _safe(
        ws.cell(note_row, 1),
        "Lưu ý: PASS không có nghĩa dữ liệu chắc chắn không có Data Leakage; "
        "NOT_CHECKABLE nghĩa là thiếu thông tin để kiểm tra, không phải sạch.",
    )
    ws.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=2)
    ws.cell(note_row, 1).alignment = wrap
    ws.row_dimensions[note_row].height = 48
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 40

    # --- Kết quả
    ws = wb.create_sheet("Kết quả")
    headers = ["Phép kiểm tra", "Dạng", "Trạng thái", "Rủi ro", "Bằng chứng",
               "Khuyến nghị", "Đầu vào còn thiếu"]
    for c, h in enumerate(headers, start=1):
        cell = ws.cell(1, c, h)
        cell.font, cell.fill = bold, head_fill
    for i, r in enumerate(data["results"], start=2):
        values = [r["name"], r["leakage_type"], r["status"], r["risk"], r["evidence"],
                  r["recommendation"], ", ".join(r["missing_inputs"])]
        for c, v in enumerate(values, start=1):
            _safe(ws.cell(i, c), v)
            ws.cell(i, c).alignment = wrap
        ws.cell(i, 3).fill = PatternFill("solid", fgColor=STATUS_COLORS[r["status"]])
        ws.cell(i, 3).font = bold
    for c, w in enumerate([28, 16, 21, 10, 48, 48, 20], start=1):
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = "A2"

    # --- Chi tiết (mỗi khóa trong details một dòng)
    ws = wb.create_sheet("Chi tiết")
    for c, h in enumerate(["Phép kiểm tra", "Khóa", "Giá trị"], start=1):
        cell = ws.cell(1, c, h)
        cell.font, cell.fill = bold, head_fill
    row = 2
    for r in data["results"]:
        for k, v in r["details"].items():
            text = v if isinstance(v, (int, float, str)) else json.dumps(v, ensure_ascii=False)
            _safe(ws.cell(row, 1), r["name"])
            _safe(ws.cell(row, 2), k)
            _safe(ws.cell(row, 3), text)
            row += 1
    for c, w in enumerate([28, 30, 60], start=1):
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = "A2"

    for sheet in wb.worksheets:  # in vừa khổ ngang một trang rộng
        sheet.page_setup.orientation = "landscape"
        sheet.page_setup.fitToWidth = 1
        sheet.page_setup.fitToHeight = 0
        sheet.sheet_properties.pageSetUpPr.fitToPage = True

    wb.save(path)
