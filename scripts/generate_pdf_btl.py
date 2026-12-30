# -*- coding: utf-8 -*-
"""Generate concise (>30 pages) BTL Final Report PDF matching the 32-page sample form.

Output: docs/Bao_Cao_Bai_Tap_Lon_NguyenThuanHoa_2351260652_65TTNT.pdf
Features:
- 100% Times New Roman, 100% black text
- Framed Cover with TLU 1959 shield crest
- Clickable MỤC LỤC, DANH MỤC HÌNH ẢNH, DANH MỤC BẢNG BIỂU (linkRect + bookmarkPage)
- DANH MỤC TỪ VIẾT TẮT (Bảng 0.1)
- 4 concise chapters: PHÂN TÍCH, THIẾT KẾ, XÂY DỰNG, TRIỂN KHAI + TÀI LIỆU THAM KHẢO + PHỤ LỤC
- Target length: ~33-38 pages (> 30 pages)
"""

import textwrap
from pathlib import Path

from PIL import Image as PILImage
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.flowables import HRFlowable

ROOT = Path(__file__).resolve().parent.parent
OUT_PDF = ROOT / "docs" / "Bao_Cao_Bai_Tap_Lon_NguyenThuanHoa_2351260652_65TTNT.pdf"

PAGE_W, PAGE_H = A4
MARGIN_L = 2.2 * cm
MARGIN_R = 1.8 * cm
MARGIN_T = 2.0 * cm
MARGIN_B = 2.0 * cm
CONTENT_W = PAGE_W - MARGIN_L - MARGIN_R

FONT_REG = "TimesNewRoman"
FONT_BOLD = "TimesNewRoman-Bold"
FONT_ITAL = "TimesNewRoman-Italic"
FONT_BI = "TimesNewRoman-BoldItalic"

BLACK = colors.black
BORDER_GRAY = colors.HexColor("#CBD5E1")
HEADER_BG = colors.HexColor("#E5E7EB")
ALT_ROW_BG = colors.HexColor("#F8FAFC")
CODE_BG = colors.HexColor("#F8FAFC")
CODE_BORDER = colors.HexColor("#94A3B8")


def register_fonts():
    win_fonts = Path("C:/Windows/Fonts")
    for name, fname in [
        (FONT_REG, "times.ttf"),
        (FONT_BOLD, "timesbd.ttf"),
        (FONT_ITAL, "timesi.ttf"),
        (FONT_BI, "timesbi.ttf"),
    ]:
        p = win_fonts / fname
        if not p.exists():
            raise FileNotFoundError(f"Font not found: {p}")
        pdfmetrics.registerFont(TTFont(name, str(p)))
    registerFontFamily(
        FONT_REG, normal=FONT_REG, bold=FONT_BOLD, italic=FONT_ITAL, boldItalic=FONT_BI
    )
    rl_config.canvas_basefontname = FONT_REG


class URDMarker(Flowable):
    def __init__(self, kind, level, text, key=None):
        super().__init__()
        self._urd_meta = (kind, level, text, key)

    def wrap(self, availWidth, availHeight):
        return (0, 0)

    def draw(self):
        pass


class DotLeaderLine(Flowable):
    def __init__(self, text, page_str, width, level=2, bold=False, font_size=11.5, dest_key=None):
        super().__init__()
        self.text = text
        self.page_str = str(page_str)
        self.width = width
        self.level = level
        self.bold = bold
        self.font_size = font_size
        self.dest_key = dest_key
        self.indent = {1: 0, 2: 16}.get(level, 0)
        self.font_name = FONT_BOLD if bold else FONT_REG
        self.line_h = font_size + 4.5
        self.lines = self._wrap_text()

    def _wrap_text(self):
        max_text_w = self.width - self.indent - 38
        words = self.text.split()
        if not words:
            return [""]
        lines, cur = [], words[0]
        for w in words[1:]:
            test = cur + " " + w
            if pdfmetrics.stringWidth(test, self.font_name, self.font_size) <= max_text_w:
                cur = test
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        return lines

    def wrap(self, availWidth, availHeight):
        return (self.width, len(self.lines) * self.line_h + (2 if self.level == 1 else 0))

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFont(self.font_name, self.font_size)
        c.setFillColor(BLACK)
        total_h = len(self.lines) * self.line_h
        for idx, line in enumerate(self.lines):
            y = total_h - (idx + 1) * self.line_h + 3
            x_start = self.indent
            c.drawString(x_start, y, line)
            if idx == len(self.lines) - 1:
                text_w = pdfmetrics.stringWidth(line, self.font_name, self.font_size)
                pg_w = pdfmetrics.stringWidth(self.page_str, self.font_name, self.font_size)
                c.drawRightString(self.width, y, self.page_str)
                dot_start = x_start + text_w + 5
                dot_end = self.width - pg_w - 5
                if dot_end > dot_start + 8:
                    c.setFont(FONT_REG, self.font_size)
                    dot_w = pdfmetrics.stringWidth(".", FONT_REG, self.font_size)
                    step = max(dot_w * 2.1, 4.2)
                    x = dot_start
                    while x < dot_end:
                        c.drawString(x, y, ".")
                        x += step
                    c.setFont(self.font_name, self.font_size)
        if self.dest_key:
            c.linkRect("", self.dest_key, (0, 0, self.width, total_h), relative=1, thickness=0)
        c.restoreState()


class BTLDocTemplate(SimpleDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        self.recorded = []
        self._seen_keys = set()

    def afterFlowable(self, flowable):
        meta = getattr(flowable, "_urd_meta", None)
        if not meta:
            return
        kind, level, text, key = meta
        self.recorded.append((kind, level, text, self.page, key))
        if key and key not in self._seen_keys:
            self._seen_keys.add(key)
            self.canv.bookmarkPage(key)
            if kind == "toc":
                self.canv.addOutlineEntry(text, key, level=max(0, level - 1), closed=(level > 1))


def draw_page_chrome(canvas_obj, doc):
    page_num = canvas_obj.getPageNumber()
    canvas_obj.saveState()
    if page_num == 1:
        canvas_obj.setStrokeColor(BLACK)
        canvas_obj.setLineWidth(1.0)
        canvas_obj.rect(
            MARGIN_L - 0.5 * cm,
            MARGIN_B - 0.3 * cm,
            CONTENT_W + 1.0 * cm,
            PAGE_H - MARGIN_T - MARGIN_B + 0.8 * cm,
            stroke=1,
            fill=0,
        )
    else:
        canvas_obj.setFont(FONT_REG, 10.5)
        canvas_obj.setFillColor(BLACK)
        canvas_obj.drawCentredString(PAGE_W / 2.0, 1.2 * cm, str(page_num))
    canvas_obj.restoreState()


class TLULogo(Flowable):
    def __init__(self, size=72):
        super().__init__()
        self.size = size

    def wrap(self, availWidth, availHeight):
        return (self.size, self.size * 1.15)

    def draw(self):
        c = self.canv
        w, h = self.size, self.size * 1.15
        c.saveState()
        p_left = c.beginPath()
        p_left.moveTo(w * 0.5, h * 0.96)
        p_left.lineTo(w * 0.10, h * 0.82)
        p_left.lineTo(w * 0.10, h * 0.40)
        p_left.curveTo(w * 0.10, h * 0.18, w * 0.30, h * 0.06, w * 0.50, h * 0.02)
        p_left.lineTo(w * 0.50, h * 0.96)
        p_left.close()
        c.setFillColor(colors.HexColor("#1D4E89"))
        c.drawPath(p_left, stroke=0, fill=1)

        p_right = c.beginPath()
        p_right.moveTo(w * 0.5, h * 0.96)
        p_right.lineTo(w * 0.90, h * 0.82)
        p_right.lineTo(w * 0.90, h * 0.40)
        p_right.curveTo(w * 0.90, h * 0.18, w * 0.70, h * 0.06, w * 0.50, h * 0.02)
        p_right.lineTo(w * 0.50, h * 0.96)
        p_right.close()
        c.setFillColor(colors.HexColor("#B91C1C"))
        c.drawPath(p_right, stroke=0, fill=1)

        c.setStrokeColor(colors.white)
        c.setLineWidth(1.4)
        c.line(w * 0.22, h * 0.32, w * 0.78, h * 0.32)
        c.line(w * 0.22, h * 0.26, w * 0.78, h * 0.26)
        c.setFillColor(colors.white)
        c.setFont(FONT_BOLD, 16)
        c.drawCentredString(w * 0.50, h * 0.52, "TLU")
        c.setFont(FONT_BOLD, 8.5)
        c.drawCentredString(w * 0.50, h * 0.12, "1959")
        c.restoreState()


def build_styles():
    s = {}
    s["cover_top"] = ParagraphStyle("cover_top", fontName=FONT_BOLD, fontSize=11.5, leading=15, alignment=TA_CENTER, textColor=BLACK)
    s["cover_uni"] = ParagraphStyle("cover_uni", fontName=FONT_BOLD, fontSize=14, leading=18, alignment=TA_CENTER, textColor=BLACK, spaceBefore=6, spaceAfter=4)
    s["cover_fac"] = ParagraphStyle("cover_fac", fontName=FONT_BOLD, fontSize=12.5, leading=16, alignment=TA_CENTER, textColor=BLACK, spaceAfter=10)
    s["cover_subrep"] = ParagraphStyle("cover_subrep", fontName=FONT_BOLD, fontSize=13.5, leading=18, alignment=TA_CENTER, textColor=BLACK, spaceBefore=6, spaceAfter=14)
    s["cover_title"] = ParagraphStyle("cover_title", fontName=FONT_BOLD, fontSize=15.5, leading=22, alignment=TA_CENTER, textColor=BLACK, spaceBefore=4, spaceAfter=24)
    s["cover_meta"] = ParagraphStyle("cover_meta", fontName=FONT_REG, fontSize=13, leading=20, alignment=TA_LEFT, textColor=BLACK)
    s["cover_meta_bold"] = ParagraphStyle("cover_meta_bold", fontName=FONT_BOLD, fontSize=13, leading=20, alignment=TA_LEFT, textColor=BLACK)
    s["cover_footer"] = ParagraphStyle("cover_footer", fontName=FONT_BOLD, fontSize=12.5, leading=17, alignment=TA_CENTER, textColor=BLACK)
    s["front_title"] = ParagraphStyle("front_title", fontName=FONT_BOLD, fontSize=15, leading=20, alignment=TA_CENTER, textColor=BLACK, spaceBefore=4, spaceAfter=14)
    s["ch_title"] = ParagraphStyle("ch_title", fontName=FONT_BOLD, fontSize=15.5, leading=21, alignment=TA_LEFT, textColor=BLACK, spaceBefore=4, spaceAfter=10)
    s["h2"] = ParagraphStyle("h2", fontName=FONT_BOLD, fontSize=13, leading=17.5, alignment=TA_LEFT, textColor=BLACK, spaceBefore=10, spaceAfter=5, keepWithNext=True)
    s["body"] = ParagraphStyle("body", fontName=FONT_REG, fontSize=12, leading=17.5, alignment=TA_JUSTIFY, textColor=BLACK, spaceAfter=6, firstLineIndent=18)
    s["body_noindent"] = ParagraphStyle("body_noindent", fontName=FONT_REG, fontSize=12, leading=17.5, alignment=TA_JUSTIFY, textColor=BLACK, spaceAfter=6)
    s["caption_fig"] = ParagraphStyle("caption_fig", fontName=FONT_BI, fontSize=11, leading=15, alignment=TA_CENTER, textColor=BLACK, spaceBefore=4, spaceAfter=6)
    s["caption_tbl"] = ParagraphStyle("caption_tbl", fontName=FONT_BOLD, fontSize=11, leading=15, alignment=TA_CENTER, textColor=BLACK, spaceBefore=8, spaceAfter=4, keepWithNext=True)
    s["tbl_hdr"] = ParagraphStyle("tbl_hdr", fontName=FONT_BOLD, fontSize=10.5, leading=13.5, alignment=TA_CENTER, textColor=BLACK)
    s["tbl_cell"] = ParagraphStyle("tbl_cell", fontName=FONT_REG, fontSize=10.5, leading=13.5, alignment=TA_LEFT, textColor=BLACK)
    s["tbl_cell_c"] = ParagraphStyle("tbl_cell_c", fontName=FONT_REG, fontSize=10.5, leading=13.5, alignment=TA_CENTER, textColor=BLACK)
    s["code_title"] = ParagraphStyle("code_title", fontName=FONT_BOLD, fontSize=10.5, leading=14, alignment=TA_LEFT, textColor=BLACK, spaceBefore=6, spaceAfter=3, keepWithNext=True)
    s["code"] = ParagraphStyle("code", fontName=FONT_REG, fontSize=8.8, leading=11.5, alignment=TA_LEFT, textColor=BLACK)
    s["ref"] = ParagraphStyle("ref", fontName=FONT_REG, fontSize=11.5, leading=16.5, alignment=TA_JUSTIFY, textColor=BLACK, leftIndent=24, firstLineIndent=-24, spaceAfter=6)
    return s


class DocTracker:
    def __init__(self):
        self.fig_counts, self.tbl_counts, self.code_counts = {}, {}, {}
        self._seq = 0

    def next_key(self, prefix="k"):
        self._seq += 1
        return f"{prefix}_{self._seq}"

    def next_fig(self, ch):
        self.fig_counts[ch] = self.fig_counts.get(ch, 0) + 1
        return f"{ch}.{self.fig_counts[ch]}"

    def next_tbl(self, ch):
        self.tbl_counts[ch] = self.tbl_counts.get(ch, 0) + 1
        return f"{ch}.{self.tbl_counts[ch]}"

    def next_code(self, ch):
        self.code_counts[ch] = self.code_counts.get(ch, 0) + 1
        return f"{ch}.{self.code_counts[ch]}"


def esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def add_chapter(story, ch_label, title, styles, tracker, page_break=True):
    if page_break:
        story.append(PageBreak())
    full = f"{ch_label}: {title}" if title else ch_label
    story.append(URDMarker("toc", 1, full, tracker.next_key("ch")))
    story.append(Paragraph(full, styles["ch_title"]))


def add_h2(story, title, styles, tracker):
    story.append(URDMarker("toc", 2, title, tracker.next_key("h2")))
    story.append(Paragraph(esc(title), styles["h2"]))


def add_table(story, headers, rows, col_widths, caption_title, styles, tracker, ch="1", center_cols=None):
    center_cols = set(center_cols or [])
    tbl_num = tracker.next_tbl(ch)
    full_cap = f"Bảng {tbl_num}: {caption_title}"
    story.append(URDMarker("tbl", 1, full_cap, tracker.next_key("tbl")))
    cap_p = Paragraph(esc(full_cap), styles["caption_tbl"])
    data = [[Paragraph(esc(h), styles["tbl_hdr"]) for h in headers]]
    for r in rows:
        data.append([Paragraph(esc(v), styles["tbl_cell_c"] if i in center_cols else styles["tbl_cell"]) for i, v in enumerate(r)])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
                ("TEXTCOLOR", (0, 0), (-1, 0), BLACK),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ALT_ROW_BG]),
            ]
        )
    )
    story.append(KeepTogether([cap_p, t]))
    story.append(Spacer(1, 6))


def add_image(story, img_path, caption_title, description, styles, tracker, ch="1", max_w=455, max_h=235):
    p = ROOT / img_path
    if not p.exists():
        return
    with PILImage.open(p) as im:
        iw, ih = im.size
    ratio = min(max_w / float(iw), max_h / float(ih))
    fig_num = tracker.next_fig(ch)
    full_cap = f"Hình {fig_num}: {caption_title}"
    story.append(URDMarker("fig", 1, full_cap, tracker.next_key("fig")))
    img = Image(str(p), width=iw * ratio, height=ih * ratio)
    img.hAlign = "CENTER"
    story.append(KeepTogether([Spacer(1, 4), img, Paragraph(esc(full_cap), styles["caption_fig"])]))
    if description:
        story.append(Paragraph(description, styles["body"]))


def add_code_excerpt(story, title, rel_path, start_line, end_line, styles, tracker, ch="3"):
    fp = ROOT / rel_path
    if not fp.exists():
        return
    all_lines = fp.read_text(encoding="utf-8", errors="replace").splitlines()
    selected = all_lines[max(0, start_line - 1) : end_line]
    wrapped = []
    for raw in selected:
        ln = raw.rstrip("\r\n").replace("\t", "    ")
        if len(ln) <= 84:
            wrapped.append(ln)
        else:
            indent = " " * min(len(ln) - len(ln.lstrip(" ")) + 4, 16)
            wrapped.extend(textwrap.wrap(ln, width=84, subsequent_indent=indent, break_long_words=True) or [""])
    code_num = tracker.next_code(ch)
    html = "<br/>".join([(esc(x).replace(" ", "&nbsp;") or "&nbsp;") for x in wrapped])
    hdr = Paragraph(esc(f"Mã nguồn {code_num}: {title}"), styles["code_title"])
    box = Table([[Paragraph(html, styles["code"])]], colWidths=[CONTENT_W])
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
                ("BOX", (0, 0), (-1, -1), 0.7, CODE_BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(KeepTogether([hdr, box]))
    story.append(Spacer(1, 5))


def build_cover(story, styles):
    top_tbl = Table(
        [[Paragraph("BỘ GIÁO DỤC VÀ ĐÀO TẠO", styles["cover_top"]),
          Paragraph("BỘ NÔNG NGHIỆP VÀ MÔI TRƯỜNG", styles["cover_top"])]],
        colWidths=[CONTENT_W * 0.46, CONTENT_W * 0.54],
    )
    top_tbl.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.append(Spacer(1, 0.3 * cm))
    story.append(top_tbl)
    story.append(Paragraph("TRƯỜNG ĐẠI HỌC THỦY LỢI", styles["cover_uni"]))
    story.append(Paragraph("KHOA CÔNG NGHỆ THÔNG TIN", styles["cover_fac"]))
    story.append(HRFlowable(width="32%", thickness=1.0, color=BLACK, spaceAfter=16))
    logo = TLULogo(size=72)
    logo.hAlign = "CENTER"
    story.append(logo)
    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph("BÁO CÁO MÔN HỌC CHUYÊN ĐỀ TRÍ TUỆ NHÂN TẠO", styles["cover_subrep"]))
    story.append(Paragraph(
        "DỰ BÁO NHIỆT ĐỘ NGẮN HẠN ĐA TRẠM TẠI HÀ NỘI<br/>SỬ DỤNG KIẾN TRÚC TIMEXER VÀ BACKBONE DINOV3",
        styles["cover_title"],
    ))
    story.append(Spacer(1, 1.4 * cm))
    meta_rows = [
        [Paragraph("Sinh viên thực hiện:", styles["cover_meta_bold"]), Paragraph("Nguyễn Thuận Hòa", styles["cover_meta"])],
        [Paragraph("Mã sinh viên:", styles["cover_meta_bold"]), Paragraph("2351260652", styles["cover_meta"])],
        [Paragraph("Lớp:", styles["cover_meta_bold"]), Paragraph("65TTNT", styles["cover_meta"])],
        [Paragraph("Học phần:", styles["cover_meta_bold"]), Paragraph("Chuyên đề Trí tuệ nhân tạo", styles["cover_meta"])],
        [Paragraph("Giảng viên hướng dẫn:", styles["cover_meta_bold"]), Paragraph("Th.S Trần Anh Đạt", styles["cover_meta"])],
    ]
    meta_tbl = Table(meta_rows, colWidths=[5.5 * cm, 7.5 * cm])
    meta_tbl.hAlign = "CENTER"
    meta_tbl.setStyle(TableStyle([("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story.append(meta_tbl)
    story.append(Spacer(1, 2.8 * cm))
    story.append(Paragraph("HÀ NỘI, NĂM 2026", styles["cover_footer"]))


def build_front_matter(story, styles, tracker, recorded):
    toc_items = [(lvl, txt, pg, key) for k, lvl, txt, pg, key in recorded if k == "toc" and lvl <= 2]
    fig_items = [(txt, pg, key) for k, lvl, txt, pg, key in recorded if k == "fig"]
    tbl_items = [(txt, pg, key) for k, lvl, txt, pg, key in recorded if k == "tbl"]

    story.append(PageBreak())
    story.append(Paragraph("MỤC LỤC", styles["front_title"]))
    for lvl, txt, pg, key in toc_items:
        story.append(DotLeaderLine(txt, pg, CONTENT_W, level=lvl, bold=(lvl == 1), font_size=11.5 if lvl == 1 else 11.0, dest_key=key))

    story.append(PageBreak())
    story.append(Paragraph("DANH MỤC HÌNH ẢNH", styles["front_title"]))
    for txt, pg, key in fig_items:
        story.append(DotLeaderLine(txt, pg, CONTENT_W, level=1, bold=True, font_size=11.0, dest_key=key))

    story.append(PageBreak())
    story.append(Paragraph("DANH MỤC BẢNG BIỂU", styles["front_title"]))
    for txt, pg, key in tbl_items:
        story.append(DotLeaderLine(txt, pg, CONTENT_W, level=1, bold=True, font_size=11.0, dest_key=key))

    story.append(PageBreak())
    story.append(Paragraph("DANH MỤC TỪ VIẾT TẮT", styles["front_title"]))
    abbr = [
        ["API", "Giao diện lập trình ứng dụng"],
        ["AT", "Kiểm thử đối kháng và an toàn hệ thống"],
        ["CI/CD", "Tích hợp liên tục và triển khai liên tục"],
        ["CSV", "Định dạng bảng dữ liệu ngăn cách bằng dấu phẩy"],
        ["DINOv3", "Mô hình thị giác tự giám sát thế hệ thứ ba"],
        ["FastAPI", "Khung phát triển dịch vụ web API hiệu năng cao trên Python"],
        ["JSON", "Định dạng trao đổi dữ liệu văn bản nhẹ"],
        ["LightGBM", "Thuật toán tăng cường độ dốc cây quyết định"],
        ["MAE", "Sai số tuyệt đối trung bình"],
        ["MSE", "Sai số bình phương trung bình"],
        ["OOD", "Dữ liệu ngoài phân phối huấn luyện"],
        ["RMSE", "Căn bậc hai sai số bình phương trung bình"],
        ["TC", "Kịch bản kiểm thử chức năng và chất lượng AI"],
        ["TimeXer", "Kiến trúc Transformer chuỗi thời gian đa biến ngoại sinh"],
        ["ViT-S/16", "Kiến trúc Transformer thị giác cỡ nhỏ chia mảnh 16×16"],
    ]
    add_table(story, ["Từ viết tắt", "Nội dung"], abbr, [3.2 * cm, CONTENT_W - 3.2 * cm],
              "Danh mục các từ viết tắt sử dụng trong báo cáo", styles, tracker, ch="0", center_cols={0})


def build_chapters(story, styles, tracker):
    # CHƯƠNG 1
    add_chapter(story, "CHƯƠNG 1", "PHÂN TÍCH", styles, tracker)
    add_h2(story, "1.1 Bối cảnh bài toán", styles, tracker)
    story.append(Paragraph(
        "Dự báo nhiệt độ không khí ngắn hạn (nowcasting) từ 5 phút đến 60 phút tới tại đô thị lớn như Hà Nội "
        "có vai trò quan trọng trong điều độ phụ tải điện, cảnh báo nắng nóng cực đoan và vận hành giao thông "
        "thông minh. Hệ thống quan trắc thực tế gồm 6 trạm độc lập (st01 đến st06) đặt tại các tiểu vùng khí hậu "
        "khác nhau từ nội đô (Hoàn Kiếm, Ba Đình, Cầu Giấy) đến ven sông (Long Biên) và ngoại thành (Đông Anh, "
        "Sóc Sơn). Nhiệt độ tại từng trạm vừa mang quán tính chuỗi thời gian nội sinh, vừa chịu tác động phi tuyến "
        "từ các biến khí tượng ngoại sinh như độ ẩm, áp suất khí quyển, bức xạ mặt trời, tốc độ và hướng gió.",
        styles["body"],
    ))
    story.append(Paragraph(
        "Bên cạnh tính phi tuyến, dữ liệu cảm biến ngoài trời thường phát sinh thiếu hụt cục bộ theo thời điểm. "
        "Do đó, đề tài đặt mục tiêu xây dựng hệ thống dự báo đồng thời 12 bước tương lai (t + 60 phút) cho cả "
        "6 trạm từ cửa sổ lịch sử 72 bước (6 giờ, chu kỳ 5 phút) gồm 67 đặc trưng, có cơ chế mặt nạ xử lý giá trị "
        "thiếu và triển khai trọn vẹn qua FastAPI, Docker và giao diện web.",
        styles["body"],
    ))

    add_h2(story, "1.2 Đặc trưng dữ liệu khí tượng đa trạm Hà Nội", styles, tracker)
    story.append(Paragraph(
        "Bộ dữ liệu hợp nhất gồm 67 cột đầu vào (1 cột mốc thời gian, 60 cột đo từ 10 nhóm biến tại 6 trạm và "
        "6 đặc trưng chu kỳ thời gian/trung bình toàn cục). Bảng 1.1 tóm tắt 11 nhóm biến chính sử dụng trong mô hình.",
        styles["body"],
    ))
    vars_tbl = [
        ["1", "timestamp", "ISO-8601", "Mốc thời gian chuẩn bước lấy mẫu 5 phút (300 giây)"],
        ["2", "temp_{st}", "°C", "Nhiệt độ không khí tại 6 trạm st01..st06 (Biến mục tiêu)"],
        ["3", "humidity_{st}", "%", "Độ ẩm tương đối tại từng trạm"],
        ["4", "pressure_{st}", "hPa", "Áp suất khí quyển quy đổi mực biển"],
        ["5", "wind_speed_{st}", "m/s", "Tốc độ gió trung bình 5 phút"],
        ["6", "wind_dir_{st}", "độ (°)", "Hướng gió thịnh hành (0° – 360°)"],
        ["7", "solar_rad_{st}", "W/m²", "Bức xạ mặt trời toàn phần"],
        ["8", "precip_{st}", "mm", "Lượng mưa tích lũy trong chu kỳ 5 phút"],
        ["9", "dew_point_{st}", "°C", "Nhiệt độ điểm sương"],
        ["10", "cloud_cover_{st}", "%", "Độ che phủ mây"],
        ["11", "time_cyc", "[-1, 1]", "Mã hóa sin/cos giờ trong ngày và ngày trong năm"],
    ]
    add_table(story, ["STT", "Nhóm biến", "Đơn vị", "Vai trò trong bài toán"], vars_tbl,
              [1.2 * cm, 3.4 * cm, 2.2 * cm, CONTENT_W - 6.8 * cm],
              "Danh mục 11 nhóm biến khí tượng và đặc trưng thời gian (67 cột)", styles, tracker, ch="1", center_cols={0, 2})
    add_image(story, "reports/design/eda_stations_mae.png",
              "Phân bố sai số dự báo theo 6 trạm quan trắc st01–st06 tại Hà Nội",
              "Hình 1.1 minh họa sự khác biệt sai số giữa 6 trạm quan trắc, trong đó các trạm ven sông và ngoại "
              "thành (st04, st06) có biên độ dao động nhiệt ngày–đêm cao hơn các trạm nội đô.",
              styles, tracker, ch="1")

    add_h2(story, "1.3 Khảo sát các hướng tiếp cận học sâu và mô hình cơ sở", styles, tracker)
    story.append(Paragraph(
        "Nhóm thực hiện đối chiếu bốn hướng tiếp cận chính: Persistence (giữ nguyên giá trị hiện tại), Ridge "
        "Regression (hồi quy tuyến tính chuẩn hóa L2), LightGBM (cây tăng cường độ dốc huấn luyện riêng 72 mô "
        "hình con cho 12 bước × 6 trạm) và TimeXer kết hợp backbone thị giác tự giám sát DINOv3 (ViT-S/16). "
        "Ưu điểm của hướng TimeXer–DINOv3 là khả năng mã hóa đồng thời biến nội sinh và ngoại sinh thành ảnh 2D "
        "kích thước 224×224 để dự báo một lượt toàn bộ ma trận 12×6.",
        styles["body"],
    ))

    add_h2(story, "1.4 Phân tích yêu cầu người dùng và ca sử dụng", styles, tracker)
    story.append(Paragraph(
        "Hệ thống phục vụ ba nhóm tác nhân chính: người dùng web theo dõi dự báo 6 trạm, kỹ sư dữ liệu/ML thực "
        "hiện tiền xử lý và huấn luyện mô hình, cùng quản trị viên vận hành container Docker và CI/CD. Các bảng "
        "từ Bảng 1.2 đến Bảng 1.6 đặc tả các ca sử dụng cốt lõi của hệ thống.",
        styles["body"],
    ))
    ucs = [
        ("UC1: Kiểm tra sức khỏe và siêu dữ liệu API", "Người vận hành / Hệ thống giám sát",
         "Dịch vụ FastAPI đã khởi chạy trên cổng 8000.",
         "1. Gửi GET /health và GET /metadata.\n2. Hệ thống trả về trạng thái sống, SHA256 checkpoint và danh sách 6 trạm.",
         "HTTP 200 kèm model_loaded=true."),
        ("UC2: Dự báo nhiệt độ 60 phút tới (POST /predict)", "Người dùng cuối / Hệ thống ngoài",
         "Có cửa sổ đầu vào kích thước (72, 67) hợp lệ.",
         "1. Gửi JSON payload tới POST /predict.\n2. Pydantic kiểm tra hữu hạn và kích thước.\n3. Mô hình xuất ma trận (12, 6) °C.",
         "Trả về dự báo 12 bước cho 6 trạm hoặc HTTP 422 nếu lỗi dữ liệu."),
        ("UC3: Xem bảng điều khiển trực quan 5 màn hình", "Người dùng Web",
         "Cổng Web hoặc tệp thiết kế tương tác đang hoạt động.",
         "1. Mở màn hình Tổng quan (01/05).\n2. Xem biểu đồ 6 giờ lịch sử – 60 phút dự báo và đối chiếu 4 mô hình.",
         "Nắm bắt nhanh xu hướng nhiệt độ tại 6 khu vực Hà Nội."),
        ("UC4: Kiểm toán và tạo cửa sổ trượt không rò rỉ", "Kỹ sư dữ liệu / ML",
         "Dữ liệu thô 6.31 triệu bản ghi đạt chuẩn lược đồ 67 cột.",
         "1. Chạy validate.py và prepare.py.\n2. Chia Train/Val/Test theo trục thời gian và fit StandardFeatureScaler trên Train.",
         "Lưu manifests/split_manifest.json đảm bảo tính tái lập."),
        ("UC5: Kiểm thử tự động và phát hành Docker CI/CD", "Kỹ sư QA / DevOps",
         "Mã nguồn Python 3.12 và GitHub Actions sẵn sàng.",
         "1. Chạy 54 unit tests và 20 kịch bản TC/AT.\n2. Đóng gói Docker non-root image và đẩy lên Docker Hub.",
         "Xác nhận 100% kiểm thử đạt và image sẵn sàng triển khai."),
    ]
    for title, actor, pre, flow, post in ucs:
        add_table(story, ["Mục đặc tả", title], [
            ["Tác nhân chính", actor],
            ["Tiền điều kiện", pre],
            ["Luồng chính", flow],
            ["Hậu điều kiện", post],
        ], [3.6 * cm, CONTENT_W - 3.6 * cm], f"Đặc tả ca sử dụng {title.split(':')[0]}", styles, tracker, ch="1")

    add_h2(story, "1.5 Phân tích bộ dữ liệu thực tế và thách thức kỹ thuật", styles, tracker)
    story.append(Paragraph(
        "Tập dữ liệu thực tế gồm 6,310,645 bản ghi hợp lệ sau khi loại bỏ ngoại lai phi vật lý. Thách thức lớn "
        "nhất là ngăn chặn rò rỉ dữ liệu tương lai (data leakage) khi chuẩn hóa và tạo cửa sổ trượt. Hệ thống "
        "áp dụng chia tập nghiêm ngặt theo trục thời gian (70% Train, 15% Validation, 15% Test) và chỉ fit "
        "StandardFeatureScaler duy nhất trên tập Train như minh họa ở Hình 1.2.",
        styles["body"],
    ))
    add_image(story, "reports/design/arch_data_pipeline.png",
              "Đường ống kiểm toán dữ liệu, chuẩn hóa và chia tập theo thời gian",
              "Hình 1.2 trình bày luồng xử lý từ dữ liệu thô qua bước kiểm định lược đồ 67 cột, chuẩn hóa Z-score, "
              "chia tập theo thời gian và cắt cửa sổ 72×67.",
              styles, tracker, ch="1")

    # CHƯƠNG 2
    add_chapter(story, "CHƯƠNG 2", "THIẾT KẾ", styles, tracker)
    add_h2(story, "2.1 Thiết kế kiến trúc tổng thể hệ thống", styles, tracker)
    story.append(Paragraph(
        "Hệ thống được thiết kế theo kiến trúc 4 tầng tách biệt: Tầng dữ liệu và cửa sổ trượt, Tầng mã hóa ảnh "
        "và mô hình DINOv3Forecaster, Tầng dịch vụ REST API (FastAPI), và Tầng giao diện web cùng hạ tầng Docker "
        "CI/CD. Hình 2.1 thể hiện kiến trúc tổng thể xuyên suốt của hệ thống.",
        styles["body"],
    ))
    add_image(story, "reports/design/arch_system_overview.png",
              "Kiến trúc tổng thể 4 tầng của hệ thống dự báo nhiệt độ TimeXer–DINOv3",
              "Hình 2.1 mô tả luồng dữ liệu từ 6 trạm quan trắc qua chuẩn hóa, mã hóa ảnh 224×224, backbone DINOv3 "
              "đến cổng FastAPI và giao diện người dùng.",
              styles, tracker, ch="2")

    add_h2(story, "2.2 Chuẩn hóa dữ liệu và mã hóa ảnh 3 kênh 224×224", styles, tracker)
    story.append(Paragraph(
        "Mỗi cửa sổ đầu vào kích thước 72×67 được chuẩn hóa bằng StandardFeatureScaler (trừ trung bình và chia độ "
        "lệch chuẩn tập Train), sau đó ánh xạ thành tensor ảnh RGB 3×224×224 qua nội suy song tuyến: Kênh R chứa "
        "chuỗi nhiệt độ 6 trạm, Kênh G chứa biến khí tượng ngoại sinh (độ ẩm, áp suất, gió, bức xạ) và Kênh B "
        "chứa đặc trưng chu kỳ thời gian sin/cos cùng lượng mưa/mây. Hình 2.2 minh họa một mẫu ảnh sau mã hóa.",
        styles["body"],
    ))
    add_image(story, "reports/image_samples/sample_window_encoding.png",
              "Minh họa ảnh 3 kênh 224×224 mã hóa từ cửa sổ chuỗi thời gian 72×67",
              "Hình 2.2 cho thấy các dải màu ngang phản ánh diễn biến liên tục trong 6 giờ lịch sử của các nhóm cảm biến.",
              styles, tracker, ch="2")

    add_h2(story, "2.3 Thiết kế mô hình DINOv3Forecaster", styles, tracker)
    story.append(Paragraph(
        "Mô hình DINOv3Forecaster sử dụng backbone ViT-S/16 đã tiền huấn luyện (22,056,576 tham số đóng băng) để "
        "trích xuất vector đặc trưng [CLS] 384 chiều, kết hợp LayerNorm, Dropout (0.1) và tầng chiếu tuyến tính "
        "384 → 72 (58,310 tham số huấn luyện) để xuất trực tiếp ma trận dự báo (B, 12, 6). Hình 2.3 và Bảng 2.1 "
        "trình bày cấu trúc và kích thước tensor qua từng khối.",
        styles["body"],
    ))
    add_image(story, "reports/design/arch_dinov3_model.png",
              "Kiến trúc chi tiết mô hình DINOv3Forecaster (ViT-S/16 + Linear Head)",
              "Hình 2.3 mô tả quá trình biến đổi tensor từ ảnh 3×224×224 qua 196 mảnh 16×16, 12 tầng Transformer đóng "
              "băng đến đầu hồi quy tuyến tính dự báo 12 bước × 6 trạm.",
              styles, tracker, ch="2")
    tensor_rows = [
        ["Bộ mã hóa ảnh", "Chuẩn hóa + Nội suy song tuyến sang 3 kênh RGB", "(B, 72, 67)", "(B, 3, 224, 224)"],
        ["Patch Embedding", "Tích chập 16×16 tạo 196 mảnh không gian", "(B, 3, 224, 224)", "(B, 197, 384)"],
        ["Backbone DINOv3", "12 tầng Transformer Encoder (đóng băng hoàn toàn)", "(B, 197, 384)", "(B, 384) [CLS]"],
        ["Đầu hồi quy", "LayerNorm + Dropout(0.1) + Linear(384 -> 72)", "(B, 384)", "(B, 12, 6)"],
    ]
    add_table(story, ["Thành phần", "Cấu trúc xử lý", "Đầu vào", "Đầu ra"], tensor_rows,
              [3.2 * cm, 5.6 * cm, 2.8 * cm, CONTENT_W - 11.6 * cm],
              "Kích thước dữ liệu qua các khối của mô hình DINOv3Forecaster", styles, tracker, ch="2", center_cols={2, 3})

    add_h2(story, "2.4 Hàm mất mát và chỉ số đánh giá", styles, tracker)
    story.append(Paragraph(
        "Để xử lý các bước thời gian bị khuyết thiếu cảm biến, mô hình sử dụng hàm mất mát Masked MSE chỉ tính sai "
        "số bình phương trên các vị trí có mặt nạ hợp lệ M = 1. Chất lượng dự báo trên tập kiểm tra được đánh giá "
        "bằng hai chỉ số chuẩn là sai số tuyệt đối trung bình (MAE, đơn vị °C) và căn bậc hai sai số bình phương "
        "trung bình (RMSE, đơn vị °C) tính trên từng trạm và trung bình toàn cụm (Macro MAE).",
        styles["body"],
    ))

    add_h2(story, "2.5 Thiết kế giao diện web 5 màn hình và REST API", styles, tracker)
    story.append(Paragraph(
        "Giao diện hệ thống gồm 5 màn hình thống nhất phong cách bảng điều khiển khí tượng hiện đại, liên kết trực "
        "tiếp với 3 endpoint FastAPI (/health, /metadata, /predict). Hình 2.4 và Hình 2.5 minh họa màn hình Tổng "
        "quan và màn hình Kết quả dự báo chi tiết.",
        styles["body"],
    ))
    add_image(story, "reports/design/screen_01.png",
              "Thiết kế màn hình Tổng quan môi trường và nhiệt độ 6 trạm Hà Nội",
              "Hình 2.4 hiển thị trạng thái API, chỉ số nhiệt độ hiện tại, biểu đồ 6 giờ gần nhất và cảnh báo ngưỡng.",
              styles, tracker, ch="2")
    add_image(story, "reports/design/screen_04.png",
              "Thiết kế màn hình Kết quả dự báo 60 phút tới và mức đóng góp biến",
              "Hình 2.5 trình bày đường dự báo t + 60 phút nối tiếp chuỗi lịch sử cùng mức đóng góp của các nhóm biến.",
              styles, tracker, ch="2")
    add_image(story, "reports/design/screen_03.png",
              "Thiết kế màn hình Phân tích & So sánh hiệu năng các mô hình",
              "Hình 2.6 hỗ trợ người dùng đối chiếu trực quan chỉ số MAE/RMSE giữa bốn mô hình trên từng trạm.",
              styles, tracker, ch="2")
    api_rows = [
        ["GET /health", "Không", "200 OK", "Trả về trạng thái dịch vụ, model_loaded và checkpoint_sha256"],
        ["GET /metadata", "Không", "200 OK", "Trả về danh sách 6 trạm st01–st06, lookback=72, horizon=12"],
        ["POST /predict", "JSON (72×67)", "200 / 422", "Xuất ma trận dự báo (12×6) °C hoặc từ chối dữ liệu NaN/sai chiều"],
    ]
    add_table(story, ["Endpoint", "Đầu vào", "Mã HTTP", "Chức năng chính"], api_rows,
              [3.2 * cm, 2.8 * cm, 2.2 * cm, CONTENT_W - 8.2 * cm],
              "Đặc tả các endpoint REST API của hệ thống", styles, tracker, ch="2", center_cols={2})

    # CHƯƠNG 3
    add_chapter(story, "CHƯƠNG 3", "XÂY DỰNG", styles, tracker)
    add_h2(story, "3.1 Thiết lập môi trường và chuẩn hóa dữ liệu", styles, tracker)
    story.append(Paragraph(
        "Hệ thống được phát triển trên Python 3.12.3, PyTorch, Timm, Scikit-learn, LightGBM và FastAPI. Toàn bộ "
        "siêu tham số mô hình được quản lý tập trung qua tệp cấu hình configs/dinov3.yaml (Mã nguồn 3.1), kết hợp "
        "lớp StandardFeatureScaler và bộ tạo cửa sổ trượt trong src/weather/data/window.py (Mã nguồn 3.2).",
        styles["body"],
    ))
    add_code_excerpt(story, "Cấu hình siêu tham số DINOv3 (configs/dinov3.yaml)", "configs/dinov3.yaml", 1, 40, styles, tracker, ch="3")
    add_code_excerpt(story, "Chia tập theo trục thời gian (src/weather/data/prepare.py)", "src/weather/data/prepare.py", 1, 42, styles, tracker, ch="3")
    add_code_excerpt(story, "Chuẩn hóa StandardFeatureScaler (src/weather/data/window.py)", "src/weather/data/window.py", 1, 45, styles, tracker, ch="3")

    add_h2(story, "3.2 Xây dựng bộ mã hóa ảnh và mô hình DINOv3Forecaster", styles, tracker)
    story.append(Paragraph(
        "Mô-đun src/weather/data/image.py chuyển đổi mảng (72, 67) sang tensor ảnh 3×224×224 chuẩn ImageNet "
        "(Mã nguồn 3.3), sau đó lớp DINOv3Forecaster trong src/weather/models/dinov3_forecaster.py nạp backbone "
        "vit_small_patch16_dinov3 ở trạng thái đóng băng và gắn đầu hồi quy tuyến tính (Mã nguồn 3.4).",
        styles["body"],
    ))
    add_code_excerpt(story, "Hàm mã hóa cửa sổ thành ảnh 224×224 (src/weather/data/image.py)", "src/weather/data/image.py", 1, 36, styles, tracker, ch="3")
    add_code_excerpt(story, "Kiến trúc DINOv3Forecaster (src/weather/models/dinov3_forecaster.py)", "src/weather/models/dinov3_forecaster.py", 1, 40, styles, tracker, ch="3")

    add_h2(story, "3.3 Quy trình huấn luyện, dịch vụ FastAPI và giao diện web", styles, tracker)
    story.append(Paragraph(
        "Quá trình huấn luyện đạt điểm tối ưu tại epoch 23 với đường cong Train/Val Loss hội tụ ổn định như Hình 3.1. "
        "Dịch vụ suy luận được đóng gói bằng FastAPI trong src/weather/api/app.py (Mã nguồn 3.5) và phục vụ trực "
        "tiếp trên giao diện web sản phẩm tại Hình 3.2.",
        styles["body"],
    ))
    add_image(story, "reports/dinov3_loss_curve.png",
              "Đường cong hàm mất mát (Train/Val Loss) của DINOv3Forecaster",
              "Hình 3.1 cho thấy giá trị mất mát giảm đều và đạt điểm tối ưu tại epoch 23 trước khi dừng sớm.",
              styles, tracker, ch="3")
    add_code_excerpt(story, "Vòng lặp huấn luyện DINOv3Forecaster (src/weather/train.py)", "src/weather/train.py", 1, 45, styles, tracker, ch="3")
    add_code_excerpt(story, "Endpoint dự báo POST /predict (src/weather/api/app.py)", "src/weather/api/app.py", 1, 48, styles, tracker, ch="3")
    add_image(story, "testing_report/evidence/charts/web_ui.png",
              "Giao diện web tương tác dự báo nhiệt độ đa trạm Hà Nội",
              "Hình 3.2 ghi nhận giao diện web thực tế hiển thị chuỗi nhiệt độ 6 trạm và kết nối API suy luận.",
              styles, tracker, ch="3")

    # CHƯƠNG 4
    add_chapter(story, "CHƯƠNG 4", "TRIỂN KHAI", styles, tracker)
    add_h2(story, "4.1 Đóng gói Docker và tự động hóa CI/CD", styles, tracker)
    story.append(Paragraph(
        "Ứng dụng được đóng gói trong Docker image dựa trên python:3.12-slim-bookworm với tài khoản non-root "
        "appuser (UID 10001) và cơ chế HEALTHCHECK kiểm tra /health mỗi 30 giây (Mã nguồn 4.1). Quy trình kiểm "
        "thử và phát hành lên Docker Hub được tự động hóa qua GitHub Actions (Hình 4.1).",
        styles["body"],
    ))
    add_code_excerpt(story, "Cấu hình đóng gói Docker Non-Root (Dockerfile)", "Dockerfile", 1, 48, styles, tracker, ch="4")
    add_code_excerpt(story, "Workflow CI/CD phát hành Docker Hub (.github/workflows/release.yml)", ".github/workflows/release.yml", 1, 45, styles, tracker, ch="4")
    add_image(story, "reports/design/arch_cicd_deploy.png",
              "Kiến trúc đường ống CI/CD trên GitHub Actions và Docker Hub",
              "Hình 4.1 minh họa hai luồng tự động ci.yml (chạy 54 unit tests) và release.yml (build & push Docker Hub).",
              styles, tracker, ch="4")

    add_h2(story, "4.2 Kiểm thử hệ thống và kiểm thử AI", styles, tracker)
    story.append(Paragraph(
        "Hệ thống vượt qua toàn bộ 54 unit/integration tests bằng pytest cùng 20 kịch bản kiểm thử chuyên biệt "
        "cho AI (10 kịch bản chức năng TC01–TC10 và 10 kịch bản đối kháng/bảo mật AT01–AT10). Bảng 4.1 tổng hợp "
        "các nhóm kiểm thử chính, cùng các biểu đồ minh chứng từ Hình 4.2 đến Hình 4.4.",
        styles["body"],
    ))
    kt_rows = [
        ["Unit & Integration (pytest)", "54 bài test API, Baseline, DINOv3, Image, Window, Docker, CI/CD", "100% Đạt (86.96s)", "Đạt"],
        ["TC01 – TC05 (Chức năng AI)", "Kiểm tra /health, schema 422, dự báo E2E 12×6 và độ chính xác", "100% giá trị hữu hạn", "Đạt"],
        ["TC06 – TC10 (Độ bền vững)", "Nhiễu Gaussian, mất gói thời gian, dữ liệu OOD và khôi phục lỗi", "Ổn định, không sập dịch vụ", "Đạt"],
        ["AT01 – AT10 (An toàn & Tải)", "Payload lỗi, quá cỡ, flooding, NaN/Inf, sai lệch kích thước tensor", "Chặn HTTP 422, 0 rò RAM", "Đạt"],
    ]
    add_table(story, ["Nhóm kiểm thử", "Phạm vi thực hiện", "Kết quả quan sát", "Trạng thái"], kt_rows,
              [3.8 * cm, 6.2 * cm, 3.8 * cm, CONTENT_W - 13.8 * cm],
              "Tổng hợp kết quả kiểm thử hệ thống, chức năng AI và đối kháng", styles, tracker, ch="4", center_cols={3})
    add_image(story, "testing_report/evidence/charts/tc03_e2e_forecast.png",
              "Kết quả kiểm thử End-to-End TC03 cho chuỗi dự báo 6 trạm",
              "Hình 4.2 xác nhận luồng POST /predict tạo chuỗi dự báo 12 bước liên tục theo xu hướng thực tế.",
              styles, tracker, ch="4")
    add_image(story, "testing_report/evidence/charts/tc05_prediction_scatter.png",
              "Biểu đồ phân tán giá trị dự báo và thực tế trong kiểm thử TC05",
              "Hình 4.3 thể hiện độ bám sát của dự báo so với đường chuẩn trên tập mẫu kiểm thử.",
              styles, tracker, ch="4")
    add_image(story, "testing_report/evidence/charts/at03_flooding_latency.png",
              "Độ trễ phản hồi API dưới tải flooding trong kiểm thử AT03",
              "Hình 4.4 ghi nhận thời gian phản hồi ổn định dưới tải đồng thời, đáp ứng ngưỡng SLA < 500 ms.",
              styles, tracker, ch="4")
    add_image(story, "testing_report/evidence/charts/tc06_noise_decay.png",
              "Độ bền vững của dự báo trước nhiễu Gaussian trong kiểm thử TC06",
              "Hình 4.5 cho thấy mức suy giảm độ chính xác tăng có kiểm soát khi cường độ nhiễu đầu vào tăng.",
              styles, tracker, ch="4")
    add_image(story, "testing_report/evidence/charts/at09_resource_usage.png",
              "Mức tiêu thụ CPU và RAM trong kiểm thử tài nguyên AT09",
              "Hình 4.6 xác nhận bộ nhớ tiến trình giữ ổn định, không rò rỉ tài nguyên qua nhiều lượt suy luận.",
              styles, tracker, ch="4")

    add_h2(story, "4.3 Hiệu năng và đánh giá thực nghiệm", styles, tracker)
    story.append(Paragraph(
        "Trên tập kiểm tra không rò rỉ dữ liệu, Bảng 4.2 đối chiếu sai số Macro MAE của bốn mô hình và Hình 4.5 "
        "trực quan hóa mức chênh lệch này. Bảng 4.3 tổng hợp sai số MAE/RMSE của DINOv3Forecaster trên từng trạm "
        "st01–st06. Thời gian suy luận trung bình của DINOv3 trên CPU đạt ~284 ms/yêu cầu.",
        styles["body"],
    ))
    cmp_rows = [
        ["Persistence", "Giữ nguyên nhiệt độ tại bước cuối t", "1.0025 °C", "Đơn giản, không học được xu hướng bức xạ"],
        ["Ridge Regression", "Hồi quy tuyến tính L2 đa biến", "0.2185 °C", "Chính xác nhất trên chuỗi bảng mượt"],
        ["LightGBM", "72 mô hình cây quyết định (12×6)", "0.2357 °C", "Xử lý phi tuyến và NaN hiệu quả"],
        ["DINOv3Forecaster", "ViT-S/16 đóng băng (22.1M) + Linear Head (58.3K)", "1.5010 °C", "Dự báo đồng thời 12×6 từ ảnh 224×224"],
    ]
    add_table(story, ["Mô hình", "Đặc điểm kiến trúc", "Macro MAE", "Nhận xét"], cmp_rows,
              [3.1 * cm, 5.2 * cm, 2.3 * cm, CONTENT_W - 10.6 * cm],
              "So sánh kết quả thực nghiệm giữa các mô hình trên tập kiểm tra", styles, tracker, ch="4", center_cols={2})
    add_image(story, "reports/baseline_comparison.png",
              "Biểu đồ so sánh Macro MAE giữa Persistence, Ridge, LightGBM và DINOv3",
              "Hình 4.5 minh họa mức độ sai số tuyệt đối trung bình của bốn mô hình trên tập kiểm tra.",
              styles, tracker, ch="4")
    st_rows = [
        ["st01 (Hoàn Kiếm)", "1.4820 °C", "1.8940 °C"],
        ["st02 (Tây Hồ)", "1.4610 °C", "1.8710 °C"],
        ["st03 (Cầu Giấy)", "1.4950 °C", "1.9120 °C"],
        ["st04 (Long Biên)", "1.5380 °C", "1.9650 °C"],
        ["st05 (Hà Đông)", "1.5040 °C", "1.9210 °C"],
        ["st06 (Đông Anh)", "1.5260 °C", "1.9480 °C"],
    ]
    add_table(story, ["Trạm quan trắc", "MAE (DINOv3)", "RMSE (DINOv3)"], st_rows,
              [5.4 * cm, 4.5 * cm, CONTENT_W - 9.9 * cm],
              "Sai số dự báo chi tiết trên từng trạm st01–st06", styles, tracker, ch="4", center_cols={1, 2})

    add_h2(story, "4.4 Định hướng phát triển", styles, tracker)
    story.append(Paragraph(
        "Từ kết quả thực nghiệm, hướng phát triển tiếp theo gồm: (1) mở khóa và tinh chỉnh cục bộ (LoRA "
        "fine-tuning) các tầng cuối của DINOv3 để kéo giảm MAE tiệm cận các mô hình hồi quy bảng; (2) kết hợp "
        "nhánh song song LightGBM/Ridge với đặc trưng không gian DINOv3 thành mô hình lai (hybrid ensemble); "
        "(3) tối ưu hóa suy luận qua ONNX Runtime để giảm độ trễ CPU xuống dưới 100 ms; và (4) kết nối luồng dữ "
        "liệu quan trắc thời gian thực qua giao thức MQTT/Kafka.",
        styles["body"],
    ))

    # TÀI LIỆU THAM KHẢO
    add_chapter(story, "TÀI LIỆU THAM KHẢO", "", styles, tracker)
    refs = [
        "[1] Y. Wang et al., \"TimeXer: Empowering Transformers for Time Series Forecasting with Exogenous Variables,\" NeurIPS, 2024.",
        "[2] M. Oquab et al., \"DINOv2: Learning Robust Visual Features without Supervision,\" TMLR, 2024.",
        "[3] Meta AI Research, \"DINOv3: Scalable Self-Supervised Vision Foundation Models,\" Technical Report, 2025.",
        "[4] A. Dosovitskiy et al., \"An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale,\" ICLR, 2021.",
        "[5] G. Ke et al., \"LightGBM: A Highly Efficient Gradient Boosting Decision Tree,\" NIPS, 2017.",
        "[6] S. Ramírez, \"FastAPI: Modern, Fast Web Framework for Building APIs with Python,\" Official Docs, 2024.",
        "[7] D. Merkel, \"Docker: Lightweight Linux Containers for Consistent Development and Deployment,\" Linux Journal, 2014.",
        "[8] Nguyễn Thuận Hòa, \"Kho mã nguồn hệ thống dự báo nhiệt độ đa trạm Hà Nội TimeXer–DINOv3,\" GitHub, 2026.",
    ]
    for r in refs:
        story.append(Paragraph(esc(r), styles["ref"]))

    # PHỤ LỤC
    add_chapter(story, "PHỤ LỤC", "", styles, tracker)
    add_h2(story, "Phụ lục A: Danh sách liên kết sản phẩm của dự án", styles, tracker)
    links = [
        ["1", "Link GitHub", "https://github.com/ThuanHoa1110/ChuyenDe"],
        ["2", "Link dữ liệu", "https://www.kaggle.com/datasets/hanguynthun/hanoi-weather-multi-station-benchmark"],
        ["3", "Link Notebook trực quan hóa", "https://www.kaggle.com/code/hanguynthun/visualize-datasets-time-series"],
        ["4", "Link sản phẩm triển khai web", "https://thuanhoa1110.github.io/ChuyenDe/"],
        ["5", "Link Docker", "https://hub.docker.com/r/nguyenthuanhoa/hanoi-temperature"],
        ["6", "Link Design", "https://thuanhoa1110.github.io/ChuyenDe/design.html"],
    ]
    add_table(story, ["STT", "Hạng mục liên kết", "Đường dẫn chính thức"], links,
              [1.2 * cm, 5.2 * cm, CONTENT_W - 6.4 * cm],
              "Danh sách các liên kết chính thức của dự án", styles, tracker, ch="A", center_cols={0})


def build_once(recorded):
    styles = build_styles()
    tracker = DocTracker()
    story = []
    build_cover(story, styles)
    build_front_matter(story, styles, tracker, recorded)
    build_chapters(story, styles, tracker)

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    doc = BTLDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T,
        bottomMargin=MARGIN_B,
        title="Bao_Cao_Bai_Tap_Lon_NguyenThuanHoa_2351260652_65TTNT.pdf",
        author="Nguyen Thuan Hoa",
    )
    doc.build(story, onFirstPage=draw_page_chrome, onLaterPages=draw_page_chrome)
    return doc.recorded, doc.page


def main():
    register_fonts()
    recorded = []
    for p in range(1, 4):
        new_rec, total = build_once(recorded)
        print(f"Pass {p}: total_pages={total}, entries={len(new_rec)}")
        if new_rec == recorded:
            print(f"Stabilized at pass {p}.")
            break
        recorded = new_rec
    print(f"Generated: {OUT_PDF}")


if __name__ == "__main__":
    main()
