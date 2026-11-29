"""
Generate an editable 5-slide UI/UX Design PowerPoint (.pptx) for TimeXer-DINOv3:
Hanoi Multi-Station Short-Term Temperature Forecasting System.
Every shape, card, table, native chart, and text box is 100% editable in PowerPoint.
"""

from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_PPTX = BASE_DIR / "docs" / "Design_TimeXer_DINOv3_NguyenThuanHoa.pptx"

# Palette matching TimeXer-DINOv3 UI
C_BG = RGBColor(0xF1, 0xF5, 0xF9)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_SIDEBAR = RGBColor(0x0F, 0x17, 0x2A)
C_SIDEBAR_ACT = RGBColor(0x16, 0x35, 0x54)
C_PRIMARY = RGBColor(0x02, 0x84, 0xC7)
C_CYAN = RGBColor(0x38, 0xBD, 0xF8)
C_ACCENT = RGBColor(0x10, 0xB9, 0x81)
C_ACCENT_SOFT = RGBColor(0xD1, 0xFA, 0xE5)
C_ACCENT_DARK = RGBColor(0x04, 0x78, 0x57)
C_ERR_SOFT = RGBColor(0xFE, 0xE2, 0xE2)
C_ERR_DARK = RGBColor(0xB9, 0x1C, 0x1C)
C_TEXT = RGBColor(0x0F, 0x17, 0x2A)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_SOFT_BLUE = RGBColor(0xF0, 0xF9, 0xFF)
C_SOFT_BLUE_BORDER = RGBColor(0xBA, 0xE6, 0xFD)

FONT_UI = "Times New Roman"


def set_slide_bg(slide, color=C_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, border_color=None, rounded=True, border_pt=1.0):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shp.adjustments[0] = 0.06
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_text(slide, x, y, w, h, text, size=12, bold=False, color=C_TEXT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_UI
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_sidebar_and_header(slide, active_idx, title, subtitle, action_left, action_right, page_label):
    # Sidebar background
    add_rect(slide, 0, 0, 2.55, 8.333, C_SIDEBAR, rounded=False)

    # Brand icon + title
    icon = add_rect(slide, 0.22, 0.28, 0.44, 0.44, C_PRIMARY, rounded=True)
    tf = icon.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "T"
    r.font.name = FONT_UI
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = C_WHITE

    add_text(slide, 0.74, 0.26, 1.7, 0.26, "TimeXer-DINOv3", size=13, bold=True, color=C_WHITE)
    add_text(slide, 0.74, 0.50, 1.7, 0.22, "METEOROLOGICAL AI", size=8.5, bold=True, color=C_CYAN)

    menu_items = [
        ("01", "Tổng quan"),
        ("02", "Trạm quan trắc"),
        ("03", "Phân tích AI"),
        ("04", "Kết quả dự báo"),
        ("05", "Lịch sử dự báo"),
    ]
    for idx, (num, label) in enumerate(menu_items):
        my = 1.15 + idx * 0.56
        is_act = (idx + 1) == active_idx
        if is_act:
            add_rect(slide, 0.16, my, 2.23, 0.46, C_SIDEBAR_ACT, rounded=True)
            add_rect(slide, 0.16, my + 0.04, 0.05, 0.38, C_CYAN, rounded=False)
        add_text(slide, 0.28, my + 0.09, 0.32, 0.28, num, size=10.5, bold=True, color=C_CYAN)
        add_text(slide, 0.62, my + 0.08, 1.65, 0.30, label, size=11.5, bold=is_act, color=C_WHITE if is_act else RGBColor(0x94, 0xA3, 0xB8))

    # Sidebar footer status
    add_rect(slide, 0.18, 7.25, 2.19, 0.82, RGBColor(0x1E, 0x29, 0x3B), RGBColor(0x33, 0x41, 0x55), rounded=True)
    add_text(slide, 0.30, 7.36, 1.95, 0.25, "● Hệ thống hoạt động", size=10.5, bold=True, color=C_ACCENT)
    add_text(slide, 0.30, 7.66, 1.95, 0.24, "DINOV3 • v1.0 • CPU", size=9.5, bold=True, color=C_CYAN)

    # Topbar
    add_text(slide, 2.85, 0.26, 5.8, 0.36, title, size=18, bold=True, color=C_TEXT)
    add_text(slide, 2.85, 0.62, 6.2, 0.26, subtitle, size=10.5, color=C_MUTED)

    chip = add_rect(slide, 9.15, 0.32, 2.15, 0.42, C_WHITE, C_BORDER, rounded=True)
    chip.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    rc = chip.text_frame.paragraphs[0].add_run()
    rc.text = action_left
    rc.font.name = FONT_UI
    rc.font.size = Pt(10.5)
    rc.font.bold = True
    rc.font.color.rgb = C_TEXT

    btn = add_rect(slide, 11.42, 0.32, 1.65, 0.42, C_PRIMARY, rounded=True)
    btn.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    rb = btn.text_frame.paragraphs[0].add_run()
    rb.text = action_right
    rb.font.name = FONT_UI
    rb.font.size = Pt(10.5)
    rb.font.bold = True
    rb.font.color.rgb = C_WHITE

    # Page badge bottom right
    badge = add_rect(slide, 12.25, 7.90, 0.85, 0.28, RGBColor(0xE2, 0xE8, 0xF0), rounded=True)
    badge.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    rbg = badge.text_frame.paragraphs[0].add_run()
    rbg.text = page_label
    rbg.font.name = FONT_UI
    rbg.font.size = Pt(9.5)
    rbg.font.bold = True
    rbg.font.color.rgb = C_MUTED


def add_kpi_card(slide, x, y, w, h, label, value, sub, sub_color=C_ACCENT_DARK):
    add_rect(slide, x, y, w, h, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, x + 0.16, y + 0.12, w - 0.32, 0.24, label, size=9.5, bold=True, color=C_MUTED)
    add_text(slide, x + 0.16, y + 0.38, w - 0.32, 0.42, value, size=20, bold=True, color=C_TEXT)
    add_text(slide, x + 0.16, y + 0.82, w - 0.32, 0.24, sub, size=10, bold=True, color=sub_color)


def style_table(table, col_widths, headers, rows):
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)

    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_UI
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = C_MUTED

    for r_idx, row_vals in enumerate(rows, start=1):
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT_UI
            r.font.size = Pt(10.5)
            r.font.bold = (c_idx == 0)
            if "422" in val or "Từ chối" in val:
                r.font.color.rgb = C_ERR_DARK
                r.font.bold = True
            elif "Hoạt động" in val or "200" in val:
                r.font.color.rgb = C_ACCENT_DARK
                r.font.bold = True
            else:
                r.font.color.rgb = C_TEXT


def build_slide_1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_sidebar_and_header(
        slide, 1,
        "Tổng quan môi trường Hà Nội",
        "Theo dõi nhiệt độ, biến khí tượng và trạng thái 6 trạm quan trắc thời gian thực.",
        "⌖ Trạm Hoàn Kiếm (st01)", "＋ Xuất báo cáo", "01 / 05"
    )

    # Hero banner
    add_rect(slide, 2.85, 1.05, 10.22, 0.86, RGBColor(0x03, 0x69, 0xA1), rounded=True)
    add_text(slide, 3.05, 1.15, 7.2, 0.30, "Xin chào, chào mừng đến với TimeXer-DINOv3", size=14, bold=True, color=C_WHITE)
    add_text(slide, 3.05, 1.48, 7.5, 0.26, "Dự báo nhiệt độ đa trạm tại t + 60 phút • Backbone DINOv3 ViT-S/16 • Chuỗi 72 bước (6 giờ)", size=10.5, color=RGBColor(0xBA, 0xE6, 0xFD))
    pill = add_rect(slide, 10.85, 1.28, 2.0, 0.38, RGBColor(0x06, 0x5F, 0x46), rounded=True)
    pill.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    rp = pill.text_frame.paragraphs[0].add_run()
    rp.text = "● API Sẵn sàng (1.25 ms)"
    rp.font.name = FONT_UI
    rp.font.size = Pt(10)
    rp.font.bold = True
    rp.font.color.rgb = RGBColor(0x6E, 0xE7, 0xB7)

    # 4 KPI Cards
    kpis = [
        ("NHIỆT ĐỘ HOÀN KIẾM (ST01)", "21.45 °C", "Trong ngưỡng ổn định"),
        ("ĐỘ ẨM TƯƠNG ĐỐI", "74 %", "Cập nhật 18:00 UTC+7"),
        ("TỐC ĐỘ GIÓ", "2.4 m/s", "Hướng Đông Nam"),
        ("TRẠM HOẠT ĐỘNG", "06 trạm", "6/6 trạm kết nối (0% NaN)"),
    ]
    for i, (lbl, val, sub) in enumerate(kpis):
        add_kpi_card(slide, 2.85 + i * 2.60, 2.08, 2.42, 1.18, lbl, val, sub)

    # Left panel: Native Editable Line Chart
    add_rect(slide, 2.85, 3.45, 6.20, 4.30, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 3.05, 3.58, 5.8, 0.30, "Diễn biến nhiệt độ 6 giờ gần nhất (°C) — 72 bước × 5 phút", size=12, bold=True, color=C_TEXT)
    chart_data = CategoryChartData()
    chart_data.categories = ["12:00", "13:00", "14:00", "15:00", "16:00", "17:00", "18:00"]
    chart_data.add_series("Thực tế (°C)", (19.2, 20.1, 21.3, 22.4, 22.0, 21.6, 21.45))
    chart_data.add_series("Ngưỡng cảnh báo (°C)", (35.0, 35.0, 35.0, 35.0, 35.0, 35.0, 35.0))
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.LINE_MARKERS, Inches(3.05), Inches(3.95), Inches(5.80), Inches(3.60), chart_data
    ).chart
    chart.font.name = FONT_UI
    chart.font.size = Pt(10)
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM

    # Right panel: Status + Table
    add_rect(slide, 9.25, 3.45, 3.82, 4.30, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 9.45, 3.58, 3.4, 0.30, "Trạng thái giám sát", size=12, bold=True, color=C_TEXT)
    add_rect(slide, 9.45, 3.98, 3.42, 0.88, C_ACCENT_SOFT, RGBColor(0xA7, 0xF3, 0xD0), rounded=True)
    add_text(slide, 9.60, 4.06, 3.1, 0.28, "ỔN ĐỊNH", size=12, bold=True, color=C_ACCENT_DARK)
    add_text(slide, 9.60, 4.36, 3.1, 0.40, "Không có cảnh báo vượt ngưỡng nhiệt độ cực đoan.", size=10, color=C_ACCENT_DARK)

    tbl_shape = slide.shapes.add_table(4, 3, Inches(9.45), Inches(5.05), Inches(3.42), Inches(2.20))
    style_table(tbl_shape.table, [1.45, 0.95, 1.02], ["Trạm", "Nhiệt độ", "Trạng thái"], [
        ["Hoàn Kiếm (st01)", "21.45 °C", "Hoạt động"],
        ["Ba Đình (st02)", "21.32 °C", "Hoạt động"],
        ["Hà Đông (st04)", "21.65 °C", "Hoạt động"],
    ])


def build_slide_2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_sidebar_and_header(
        slide, 2,
        "Dữ liệu 6 trạm quan trắc Hà Nội",
        "Theo dõi cảm biến khí tượng 11 biến và tình trạng kết nối của từng trạm.",
        "⌕ Tìm kiếm trạm...", "＋ Xuất CSV", "02 / 05"
    )

    add_rect(slide, 2.85, 1.08, 6.35, 6.65, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 3.05, 1.22, 5.9, 0.32, "Danh sách 6 trạm quan trắc chuẩn hóa (Tần suất 5 phút)", size=12.5, bold=True, color=C_TEXT)
    tbl_shape = slide.shapes.add_table(7, 5, Inches(3.05), Inches(1.68), Inches(5.95), Inches(5.60))
    style_table(
        tbl_shape.table,
        [0.75, 1.85, 1.15, 0.85, 1.35],
        ["Mã trạm", "Tên trạm / Quận", "Nhiệt độ", "Độ ẩm", "Trạng thái"],
        [
            ["st01", "Trạm Hoàn Kiếm", "21.45 °C", "74%", "Hoạt động"],
            ["st02", "Trạm Ba Đình", "21.32 °C", "73%", "Hoạt động"],
            ["st03", "Trạm Cầu Giấy", "21.58 °C", "72%", "Hoạt động"],
            ["st04", "Trạm Hà Đông", "21.65 °C", "75%", "Hoạt động"],
            ["st05", "Trạm Đông Anh", "21.10 °C", "77%", "Hoạt động"],
            ["st06", "Trạm Sóc Sơn", "20.95 °C", "79%", "Hoạt động"],
        ],
    )

    add_rect(slide, 9.40, 1.08, 3.67, 6.65, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 9.60, 1.22, 3.3, 0.30, "Trạm đang chọn: st01", size=12.5, bold=True, color=C_PRIMARY)
    add_text(slide, 9.60, 1.62, 3.3, 0.34, "Trạm Hoàn Kiếm", size=16, bold=True, color=C_TEXT)
    add_text(slide, 9.60, 1.98, 3.3, 0.28, "Tọa độ: 21.0285° N, 105.8542° E", size=10.5, color=C_MUTED)

    add_kpi_card(slide, 9.60, 2.45, 1.58, 1.15, "NHIỆT ĐỘ", "21.45 °C", "Chuẩn xác")
    add_kpi_card(slide, 11.30, 2.45, 1.58, 1.15, "ĐỘ ẨM", "74 %", "Ổn định")
    add_kpi_card(slide, 9.60, 3.75, 1.58, 1.15, "TỐC ĐỘ GIÓ", "2.4 m/s", "Đông Nam")
    add_kpi_card(slide, 11.30, 3.75, 1.58, 1.15, "ÁP SUẤT", "1013 hPa", "Mặt biển")

    add_text(slide, 9.60, 5.20, 3.25, 1.20,
             "Dữ liệu đầu vào đồng bộ theo chuẩn Wide Schema 67 cột (1 timestamp + 6 trạm × 11 biến khí tượng). "
             "Tỷ lệ giá trị thiếu NaN = 0%.",
             size=11, color=C_MUTED)


def build_slide_3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_sidebar_and_header(
        slide, 3,
        "Phân tích & Cấu hình dự báo AI",
        "Thiết lập cửa sổ 72 bước thời gian và ma trận 3 kênh cho mô hình DINOv3Forecaster.",
        "POST /predict", "▶ Chạy dự báo", "03 / 05"
    )

    # Left panel: Configuration
    add_rect(slide, 2.85, 1.08, 5.0, 6.65, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 3.05, 1.22, 4.6, 0.30, "Cấu hình đầu vào mô hình", size=13, bold=True, color=C_TEXT)

    add_text(slide, 3.05, 1.68, 4.6, 0.26, "1. Cụm trạm quan trắc mục tiêu", size=11, bold=True, color=C_TEXT)
    add_rect(slide, 3.05, 1.98, 4.6, 0.44, C_BG, C_BORDER, rounded=True)
    add_text(slide, 3.18, 2.07, 4.4, 0.28, "Tất cả 6 trạm Hà Nội (st01, st02, st03, st04, st05, st06)", size=10.5, bold=True, color=C_TEXT)

    add_text(slide, 3.05, 2.60, 4.6, 0.26, "2. Cửa sổ thời gian (Lookback & Horizon)", size=11, bold=True, color=C_TEXT)
    add_rect(slide, 3.05, 2.90, 4.6, 0.44, C_BG, C_BORDER, rounded=True)
    add_text(slide, 3.18, 2.99, 4.4, 0.28, "6 giờ quá khứ (72 bước) → Dự báo t + 60 phút (12 bước)", size=10.5, bold=True, color=C_TEXT)

    add_text(slide, 3.05, 3.55, 4.6, 0.26, "3. Biến đầu vào của mô hình (66 đặc trưng)", size=11, bold=True, color=C_TEXT)
    feats = [
        "✓ Nhiệt độ (°C) — Mục tiêu", "✓ Độ ẩm tương đối (%)",
        "✓ Tốc độ gió (m/s)", "✓ Áp suất khí quyển (hPa)",
        "✓ Điểm sương (°C)", "✓ Lượng mưa & Bức xạ (W/m²)",
    ]
    for idx, f_lbl in enumerate(feats):
        fx = 3.05 + (idx % 2) * 2.34
        fy = 3.92 + (idx // 2) * 0.54
        add_rect(slide, fx, fy, 2.24, 0.42, C_SOFT_BLUE, C_SOFT_BLUE_BORDER, rounded=True)
        add_text(slide, fx + 0.10, fy + 0.08, 2.04, 0.28, f_lbl, size=10, bold=True, color=C_PRIMARY)

    # Right panel: Tensor summary
    add_rect(slide, 8.05, 1.08, 5.02, 6.65, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 8.25, 1.22, 4.6, 0.30, "Tóm tắt Tensor & Chuẩn hóa đầu vào", size=13, bold=True, color=C_TEXT)
    tbl_shape = slide.shapes.add_table(6, 2, Inches(8.25), Inches(1.68), Inches(4.62), Inches(3.80))
    style_table(tbl_shape.table, [1.80, 2.82], ["Tham số", "Giá trị cấu hình"], [
        ["Dữ liệu lịch sử", "72 bước thời gian (6 giờ)"],
        ["Tần suất lấy mẫu", "5 phút / bước (300 giây)"],
        ["Mã hóa ảnh đầu vào", "3 kênh (Value, Diff, Mean) → 224×224"],
        ["Backbone AI", "DINOv3 ViT-S/16 (22.1M tham số)"],
        ["Kiểm định chất lượng", "0% NaN • Đạt chuẩn schema"],
    ])


def build_slide_4(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_sidebar_and_header(
        slide, 4,
        "Kết quả dự báo nhiệt độ 6 trạm",
        "Kết quả suy luận trực tiếp từ checkpoint dinov3_forecaster_best.pt.",
        "✓ Hoàn tất (t + 60 phút)", "＋ Tải JSON", "04 / 05"
    )

    kpis = [
        ("HOÀN KIẾM (T + 60M)", "21.82 °C", "+0.37 °C so với hiện tại"),
        ("HÀ ĐÔNG (T + 60M)", "21.95 °C", "Cao nhất cụm 6 trạm"),
        ("MACRO MAE (DINOV3)", "1.501 °C", "RMSE: 1.7229 °C"),
        ("ĐỘ TRỄ SUY LUẬN", "1.25 ms", "CPU FastAPI Serving"),
    ]
    for i, (lbl, val, sub) in enumerate(kpis):
        add_kpi_card(slide, 2.85 + i * 2.60, 1.08, 2.42, 1.18, lbl, val, sub)

    add_rect(slide, 2.85, 2.48, 6.20, 5.25, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 3.05, 2.62, 5.8, 0.30, "Đồ thị dự báo nhiệt độ (°C) — 6 giờ lịch sử & 60 phút tới", size=12, bold=True, color=C_TEXT)
    chart_data = CategoryChartData()
    chart_data.categories = ["15:00", "16:00", "17:00", "18:00", "18:20", "18:40", "19:00"]
    chart_data.add_series("Lịch sử (°C)", (22.4, 22.0, 21.6, 21.45, None, None, None))
    chart_data.add_series("Dự báo DINOv3 (°C)", (None, None, None, 21.45, 21.58, 21.70, 21.82))
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.LINE_MARKERS, Inches(3.05), Inches(3.05), Inches(5.80), Inches(4.45), chart_data
    ).chart
    chart.font.name = FONT_UI
    chart.font.size = Pt(10)
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM

    add_rect(slide, 9.25, 2.48, 3.82, 5.25, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 9.45, 2.62, 3.4, 0.30, "Mức độ đóng góp biến khí tượng", size=12, bold=True, color=C_TEXT)
    bars = [
        ("Nhiệt độ quá khứ (st01–st06)", 0.82, "82%"),
        ("Độ ẩm & Điểm sương", 0.64, "64%"),
        ("Bức xạ & Giờ trong ngày", 0.51, "51%"),
        ("Tốc độ gió & Áp suất", 0.38, "38%"),
    ]
    for idx, (blbl, ratio, pct) in enumerate(bars):
        by = 3.15 + idx * 0.92
        add_text(slide, 9.45, by, 2.6, 0.24, blbl, size=10.5, bold=True, color=C_TEXT)
        add_text(slide, 12.15, by, 0.7, 0.24, pct, size=10.5, bold=True, color=C_PRIMARY, align=PP_ALIGN.RIGHT)
        add_rect(slide, 9.45, by + 0.32, 3.40, 0.16, RGBColor(0xE2, 0xE8, 0xF0), rounded=True)
        add_rect(slide, 9.45, by + 0.32, 3.40 * ratio, 0.16, C_PRIMARY, rounded=True)


def build_slide_5(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_sidebar_and_header(
        slide, 5,
        "Lịch sử phiên dự báo & Kiểm định",
        "Tra cứu các yêu cầu POST /predict đã thực hiện và đối chiếu đầu ra.",
        "Tất cả 6 trạm ▾", "＋ Xuất CSV", "05 / 05"
    )

    add_rect(slide, 2.85, 1.08, 10.22, 5.45, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 3.05, 1.22, 6.0, 0.30, "Danh sách phiên suy luận gần nhất", size=13, bold=True, color=C_TEXT)
    tbl_shape = slide.shapes.add_table(6, 6, Inches(3.05), Inches(1.68), Inches(9.82), Inches(4.50))
    style_table(
        tbl_shape.table,
        [1.10, 1.95, 2.05, 1.35, 1.35, 2.02],
        ["Mã phiên", "Thời gian (End Timestamp)", "Phạm vi trạm", "Cửa sổ", "Trạng thái", "Kết quả (st01)"],
        [
            ["DNV-1024", "2024-01-03 18:00:00Z", "6 trạm Hà Nội (st01–st06)", "72 → 12 bước", "HTTP 200", "21.82 °C (1.25 ms)"],
            ["DNV-1023", "2024-01-03 17:00:00Z", "6 trạm Hà Nội (st01–st06)", "72 → 12 bước", "HTTP 200", "21.45 °C (1.18 ms)"],
            ["DNV-1022", "2024-01-03 16:00:00Z", "6 trạm Hà Nội (st01–st06)", "72 → 12 bước", "HTTP 200", "22.10 °C (1.30 ms)"],
            ["DNV-1021", "2024-01-03 15:00:00Z", "Kiểm thử I4 (50 bước)", "Sai cấu trúc", "HTTP 422", "Từ chối hợp lệ"],
            ["DNV-1020", "2024-01-03 14:00:00Z", "6 trạm Hà Nội (st01–st06)", "72 → 12 bước", "HTTP 200", "22.64 °C (1.22 ms)"],
        ],
    )

    add_rect(slide, 2.85, 6.72, 10.22, 0.95, C_WHITE, C_BORDER, rounded=True)
    add_text(slide, 3.05, 6.95, 8.2, 0.40,
             "Tóm tắt phiên DNV-1024: Nhiệt độ dự báo 21.82 °C tại t + 60 phút • Hoàn Kiếm (st01) • Checkpoint SHA-256: 8052a305...",
             size=11, bold=True, color=C_TEXT)
    add_text(slide, 11.40, 6.95, 1.45, 0.40, "Xuất JSON / CSV", size=11, bold=True, color=C_PRIMARY, align=PP_ALIGN.RIGHT)


def main():
    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(8.333)

    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)
    build_slide_4(prs)
    build_slide_5(prs)

    prs.save(str(OUT_PPTX))
    print(f"Generated editable 5-slide PPTX: {OUT_PPTX} ({OUT_PPTX.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
