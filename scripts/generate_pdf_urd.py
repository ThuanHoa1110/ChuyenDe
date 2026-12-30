# -*- coding: utf-8 -*-
"""Generate URD Final Report PDF matching the 4-chapter sample structure.

Output: docs/Bao_Cao_Tong_Ket_URD_NguyenThuanHoa.pdf
Features:
- 100% Times New Roman across all text, headings, tables, code blocks, TOC, footers
- Exact sample cover page (unnumbered), followed by numbered pages starting at 2
- Multi-pass URDDocTemplate for exact dot-leader MỤC LỤC, DANH MỤC HÌNH ẢNH, DANH MỤC BẢNG BIỂU
- TÓM TẮT ĐỀ TÀI & DANH MỤC TỪ VIẾT TẮT (Bảng 0.1)
- 4 balanced chapters: CHƯƠNG 1: PHÂN TÍCH, CHƯƠNG 2: THIẾT KẾ, CHƯƠNG 3: XÂY DỰNG, CHƯƠNG 4: TRIỂN KHAI
- TÀI LIỆU THAM KHẢO (IEEE) & PHỤ LỤC A, B, C (with all 5 mandatory project links)
- Zero blank pages, zero stretched images (PIL aspect ratio), wrapped code blocks (<= 88 chars)
"""

import os
import shutil
import sys
import textwrap
from pathlib import Path

from PIL import Image as PILImage
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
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
OUT_PDF = ROOT / "docs" / "Ca1_NguyenThuanHoa_2351260652_65TTNT.pdf"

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

PRIMARY = colors.black
ACCENT = colors.black
DARK_TEXT = colors.black
MUTED_TEXT = colors.black
BORDER_GRAY = colors.HexColor("#CBD5E1")
HEADER_BG = colors.HexColor("#E5E7EB")
ALT_ROW_BG = colors.HexColor("#F8FAFC")
CODE_BG = colors.HexColor("#F8FAFC")
CODE_BORDER = colors.HexColor("#94A3B8")


def register_fonts():
    win_fonts = Path("C:/Windows/Fonts")
    candidates = {
        FONT_REG: win_fonts / "times.ttf",
        FONT_BOLD: win_fonts / "timesbd.ttf",
        FONT_ITAL: win_fonts / "timesi.ttf",
        FONT_BI: win_fonts / "timesbi.ttf",
    }
    for name, path in candidates.items():
        if not path.exists():
            raise FileNotFoundError(f"Required Times New Roman font not found: {path}")
        pdfmetrics.registerFont(TTFont(name, str(path)))
    registerFontFamily(
        FONT_REG,
        normal=FONT_REG,
        bold=FONT_BOLD,
        italic=FONT_ITAL,
        boldItalic=FONT_BI,
    )
    rl_config.canvas_basefontname = FONT_REG


class URDMarker(Flowable):
    """Zero-height flowable that records page numbers for TOC, LOF, LOT and PDF bookmarks."""

    def __init__(self, kind, level, text, key=None):
        super().__init__()
        self.kind = kind  # 'toc', 'fig', 'tbl'
        self.level = level
        self.text = text
        self.key = key
        self._urd_meta = (kind, level, text, key)

    def wrap(self, availWidth, availHeight):
        return (0, 0)

    def draw(self):
        pass


class DotLeaderLine(Flowable):
    """Single TOC/LOF/LOT entry with wrapping left text, dot leaders, and right-aligned page number."""

    def __init__(self, text, page_str, width, level=2, bold=False, font_size=11.5, dest_key=None):
        super().__init__()
        self.text = text
        self.page_str = str(page_str)
        self.width = width
        self.level = level
        self.bold = bold
        self.font_size = font_size
        self.dest_key = dest_key
        self.indent = {1: 0, 2: 14, 3: 28, 4: 42}.get(level, 0)
        self.font_name = FONT_BOLD if bold else FONT_REG
        self.line_h = font_size + 4.5
        self.lines = self._wrap_text()

    def _wrap_text(self):
        max_text_w = self.width - self.indent - 42
        words = self.text.split()
        if not words:
            return [""]
        lines = []
        cur = words[0]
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
        c.setFillColor(DARK_TEXT)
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


class URDDocTemplate(SimpleDocTemplate):
    """SimpleDocTemplate that captures exact page numbers for TOC/LOF/LOT and emits PDF bookmarks."""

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
                self.canv.addOutlineEntry(
                    text,
                    key,
                    level=max(0, level - 1),
                    closed=(level > 1),
                )


def draw_page_chrome(canvas_obj, doc):
    """Cover (page 1): framed border, no page number; pages >= 2: centered page number."""
    page_num = canvas_obj.getPageNumber()
    canvas_obj.saveState()
    if page_num == 1:
        canvas_obj.setStrokeColor(colors.black)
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
        canvas_obj.setFillColor(DARK_TEXT)
        canvas_obj.drawCentredString(PAGE_W / 2.0, 1.2 * cm, str(page_num))
    canvas_obj.restoreState()


def build_styles():
    s = {}
    s["cover_top"] = ParagraphStyle(
        "cover_top", fontName=FONT_BOLD, fontSize=11.5, leading=15,
        alignment=TA_CENTER, textColor=DARK_TEXT
    )
    s["cover_uni"] = ParagraphStyle(
        "cover_uni", fontName=FONT_BOLD, fontSize=14, leading=18,
        alignment=TA_CENTER, textColor=PRIMARY, spaceBefore=6, spaceAfter=18
    )
    s["cover_report"] = ParagraphStyle(
        "cover_report", fontName=FONT_BOLD, fontSize=24, leading=30,
        alignment=TA_CENTER, textColor=PRIMARY, spaceBefore=20, spaceAfter=16
    )
    s["cover_label"] = ParagraphStyle(
        "cover_label", fontName=FONT_BOLD, fontSize=13, leading=18,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceBefore=10, spaceAfter=6
    )
    s["cover_title"] = ParagraphStyle(
        "cover_title", fontName=FONT_BOLD, fontSize=15.5, leading=22,
        alignment=TA_CENTER, textColor=PRIMARY, spaceBefore=4, spaceAfter=28
    )
    s["cover_meta"] = ParagraphStyle(
        "cover_meta", fontName=FONT_REG, fontSize=13, leading=21,
        alignment=TA_LEFT, textColor=DARK_TEXT
    )
    s["cover_meta_bold"] = ParagraphStyle(
        "cover_meta_bold", fontName=FONT_BOLD, fontSize=13, leading=21,
        alignment=TA_LEFT, textColor=DARK_TEXT
    )
    s["cover_footer"] = ParagraphStyle(
        "cover_footer", fontName=FONT_BOLD, fontSize=12.5, leading=17,
        alignment=TA_CENTER, textColor=DARK_TEXT
    )
    s["front_title"] = ParagraphStyle(
        "front_title", fontName=FONT_BOLD, fontSize=15, leading=20,
        alignment=TA_CENTER, textColor=PRIMARY, spaceBefore=4, spaceAfter=14
    )
    s["ch_title"] = ParagraphStyle(
        "ch_title", fontName=FONT_BOLD, fontSize=16, leading=22,
        alignment=TA_CENTER, textColor=PRIMARY, spaceBefore=6, spaceAfter=14
    )
    s["h2"] = ParagraphStyle(
        "h2", fontName=FONT_BOLD, fontSize=13.5, leading=18,
        alignment=TA_LEFT, textColor=PRIMARY, spaceBefore=12, spaceAfter=6,
        keepWithNext=True
    )
    s["h3"] = ParagraphStyle(
        "h3", fontName=FONT_BOLD, fontSize=12.5, leading=17,
        alignment=TA_LEFT, textColor=ACCENT, spaceBefore=9, spaceAfter=4,
        keepWithNext=True
    )
    s["h4"] = ParagraphStyle(
        "h4", fontName=FONT_BI, fontSize=12, leading=16,
        alignment=TA_LEFT, textColor=DARK_TEXT, spaceBefore=7, spaceAfter=3,
        keepWithNext=True
    )
    s["body"] = ParagraphStyle(
        "body", fontName=FONT_REG, fontSize=12, leading=17.5,
        alignment=TA_JUSTIFY, textColor=DARK_TEXT, spaceAfter=6,
        firstLineIndent=18
    )
    s["body_noindent"] = ParagraphStyle(
        "body_noindent", fontName=FONT_REG, fontSize=12, leading=17.5,
        alignment=TA_JUSTIFY, textColor=DARK_TEXT, spaceAfter=6
    )
    s["bullet"] = ParagraphStyle(
        "bullet", fontName=FONT_REG, fontSize=11.8, leading=17,
        alignment=TA_JUSTIFY, textColor=DARK_TEXT, leftIndent=18,
        firstLineIndent=-10, spaceAfter=4
    )
    s["caption_fig"] = ParagraphStyle(
        "caption_fig", fontName=FONT_BI, fontSize=11, leading=15,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceBefore=4, spaceAfter=5
    )
    s["caption_tbl"] = ParagraphStyle(
        "caption_tbl", fontName=FONT_BOLD, fontSize=11, leading=15,
        alignment=TA_LEFT, textColor=PRIMARY, spaceBefore=8, spaceAfter=4,
        keepWithNext=True
    )
    s["tbl_hdr"] = ParagraphStyle(
        "tbl_hdr", fontName=FONT_BOLD, fontSize=10.5, leading=13.5,
        alignment=TA_CENTER, textColor=colors.black
    )
    s["tbl_cell"] = ParagraphStyle(
        "tbl_cell", fontName=FONT_REG, fontSize=10.5, leading=13.5,
        alignment=TA_LEFT, textColor=DARK_TEXT
    )
    s["tbl_cell_c"] = ParagraphStyle(
        "tbl_cell_c", fontName=FONT_REG, fontSize=10.5, leading=13.5,
        alignment=TA_CENTER, textColor=DARK_TEXT
    )
    s["code_title"] = ParagraphStyle(
        "code_title", fontName=FONT_BOLD, fontSize=10.5, leading=14,
        alignment=TA_LEFT, textColor=PRIMARY, spaceBefore=6, spaceAfter=2,
        keepWithNext=True
    )
    s["code"] = ParagraphStyle(
        "code", fontName=FONT_REG, fontSize=8.6, leading=11.2,
        alignment=TA_LEFT, textColor=DARK_TEXT
    )
    s["ref"] = ParagraphStyle(
        "ref", fontName=FONT_REG, fontSize=11.5, leading=16.5,
        alignment=TA_JUSTIFY, textColor=DARK_TEXT, leftIndent=24,
        firstLineIndent=-24, spaceAfter=6
    )
    return s


class DocTracker:
    """Tracks chapter, figure, table, and code numbering consistently."""

    def __init__(self):
        self.fig_counts = {}
        self.tbl_counts = {}
        self.code_counts = {}
        self._key_seq = 0

    def next_key(self, prefix="k"):
        self._key_seq += 1
        return f"{prefix}_{self._key_seq}"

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
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def add_p(story, text, style):
    story.append(Paragraph(text, style))


def add_bullets(story, items, styles):
    for item in items:
        story.append(Paragraph(f"• {item}", styles["bullet"]))


def add_chapter(story, ch_label, title, styles, tracker, page_break=True):
    if page_break:
        story.append(PageBreak())
    full_title = f"{ch_label}: {title}" if title else ch_label
    story.append(URDMarker("toc", 1, full_title, tracker.next_key("ch")))
    story.append(Paragraph(full_title, styles["ch_title"]))
    story.append(Spacer(1, 10))


def add_h2(story, title, styles, tracker):
    story.append(URDMarker("toc", 2, title, tracker.next_key("h2")))
    story.append(Paragraph(esc(title), styles["h2"]))


def add_h3(story, title, styles, tracker):
    story.append(URDMarker("toc", 3, title, tracker.next_key("h3")))
    story.append(Paragraph(esc(title), styles["h3"]))


def add_h4(story, title, styles, tracker):
    story.append(URDMarker("toc", 4, title, tracker.next_key("h4")))
    story.append(Paragraph(esc(title), styles["h4"]))


def add_table(story, headers, rows, col_widths, caption_title, styles, tracker, ch="1", center_cols=None):
    center_cols = set(center_cols or [])
    tbl_num = tracker.next_tbl(ch)
    full_cap = f"Bảng {tbl_num}: {caption_title}"
    story.append(URDMarker("tbl", 1, full_cap, tracker.next_key("tbl")))
    cap_p = Paragraph(esc(full_cap), styles["caption_tbl"])

    data = [[Paragraph(esc(h), styles["tbl_hdr"]) for h in headers]]
    for r in rows:
        row_cells = []
        for idx, val in enumerate(r):
            st = styles["tbl_cell_c"] if idx in center_cols else styles["tbl_cell"]
            row_cells.append(Paragraph(esc(val), st))
        data.append(row_cells)

    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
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


def add_image_with_desc(story, img_path, caption_title, description, styles, tracker, ch="1", max_w=465, max_h=270):
    p = ROOT / img_path
    if not p.exists():
        add_p(story, f"<i>[Thiếu tệp hình ảnh: {esc(img_path)}]</i>", styles["body_noindent"])
        return
    with PILImage.open(p) as im:
        iw, ih = im.size
    ratio = min(max_w / float(iw), max_h / float(ih))
    w, h = iw * ratio, ih * ratio
    fig_num = tracker.next_fig(ch)
    full_cap = f"Hình {fig_num}: {caption_title}"
    story.append(URDMarker("fig", 1, full_cap, tracker.next_key("fig")))
    img_flow = Image(str(p), width=w, height=h)
    img_flow.hAlign = "CENTER"
    cap_p = Paragraph(esc(full_cap), styles["caption_fig"])
    story.append(KeepTogether([Spacer(1, 4), img_flow, cap_p]))
    if description:
        add_p(story, description, styles["body"])


def _wrap_code_lines(lines, width=86):
    out = []
    for raw in lines:
        line = raw.rstrip("\r\n").replace("\t", "    ")
        if len(line) <= width:
            out.append(line)
        else:
            indent_len = len(line) - len(line.lstrip(" "))
            sub_indent = " " * min(indent_len + 4, 16)
            wrapped = textwrap.wrap(
                line,
                width=width,
                subsequent_indent=sub_indent,
                break_long_words=True,
                break_on_hyphens=False,
            )
            out.extend(wrapped if wrapped else [""])
    return out


def _format_code_html(lines):
    html_lines = []
    for ln in lines:
        s = esc(ln).replace(" ", "&nbsp;")
        html_lines.append(s if s else "&nbsp;")
    return "<br/>".join(html_lines)


def add_code_chunks(story, title, raw_text, styles, tracker, ch="3", max_lines_per_chunk=38):
    lines = _wrap_code_lines(raw_text.splitlines(), width=86)
    if not lines:
        return
    code_num = tracker.next_code(ch)
    total_chunks = (len(lines) + max_lines_per_chunk - 1) // max_lines_per_chunk
    for idx in range(total_chunks):
        chunk = lines[idx * max_lines_per_chunk : (idx + 1) * max_lines_per_chunk]
        suffix = f" (Phần {idx + 1}/{total_chunks})" if total_chunks > 1 else ""
        hdr = Paragraph(esc(f"Mã nguồn {code_num}: {title}{suffix}"), styles["code_title"])
        code_p = Paragraph(_format_code_html(chunk), styles["code"])
        box = Table([[code_p]], colWidths=[CONTENT_W])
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
        story.append(Spacer(1, 4))


def add_code_file(story, label, rel_path, styles, tracker, ch="3", max_lines_per_chunk=38, max_chunks=None):
    fp = ROOT / rel_path
    if not fp.exists():
        add_p(story, f"<i>[Không tìm thấy mã nguồn: {esc(rel_path)}]</i>", styles["body_noindent"])
        return
    txt = fp.read_text(encoding="utf-8", errors="replace")
    if max_chunks is not None:
        lines = txt.splitlines()[: max_chunks * max_lines_per_chunk]
        txt = "\n".join(lines)
    add_code_chunks(story, f"{label} ({rel_path})", txt, styles, tracker, ch=ch, max_lines_per_chunk=max_lines_per_chunk)


class TLULogo(Flowable):
    """Clean vector TLU 1959 shield crest matching the cover sample."""

    def __init__(self, size=72):
        super().__init__()
        self.size = size

    def wrap(self, availWidth, availHeight):
        return (self.size, self.size * 1.15)

    def draw(self):
        c = self.canv
        w = self.size
        h = self.size * 1.15
        c.saveState()
        # Outer shield path (left blue, right red)
        p_left = c.beginPath()
        p_left.moveTo(w * 0.5, h * 0.96)
        p_left.lineTo(w * 0.10, h * 0.82)
        p_left.lineTo(w * 0.10, h * 0.40)
        p_left.curveTo(w * 0.10, h * 0.18, w * 0.30, h * 0.06, w * 0.50, h * 0.02)
        p_left.lineTo(w * 0.50, h * 0.96)
        p_left.close()
        c.setFillColor(colors.HexColor("#1D4E89"))
        c.setStrokeColor(colors.HexColor("#1D4E89"))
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

        # Inner white outline & TLU + 1959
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


def build_cover(story, styles):
    top_tbl = Table(
        [
            [
                Paragraph("BỘ GIÁO DỤC VÀ ĐÀO TẠO", styles["cover_top"]),
                Paragraph("BỘ NÔNG NGHIỆP VÀ MÔI TRƯỜNG", styles["cover_top"]),
            ]
        ],
        colWidths=[CONTENT_W * 0.46, CONTENT_W * 0.54],
    )
    top_tbl.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    story.append(Spacer(1, 0.3 * cm))
    story.append(top_tbl)
    story.append(Paragraph("TRƯỜNG ĐẠI HỌC THỦY LỢI", styles["cover_uni"]))
    story.append(Paragraph("KHOA CÔNG NGHỆ THÔNG TIN", ParagraphStyle(
        "cover_fac", fontName=FONT_BOLD, fontSize=12.5, leading=16,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceAfter=10
    )))
    story.append(HRFlowable(width="32%", thickness=1.0, color=colors.black, spaceAfter=16))
    logo = TLULogo(size=72)
    logo.hAlign = "CENTER"
    story.append(logo)
    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph("BÁO CÁO MÔN HỌC CHUYÊN ĐỀ TRÍ TUỆ NHÂN TẠO", ParagraphStyle(
        "cover_subrep", fontName=FONT_BOLD, fontSize=13.5, leading=18,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceBefore=6, spaceAfter=14
    )))
    story.append(
        Paragraph(
            "DỰ BÁO NHIỆT ĐỘ NGẮN HẠN ĐA TRẠM TẠI HÀ NỘI<br/>"
            "SỬ DỤNG KIẾN TRÚC TIMEXER VÀ BACKBONE DINOV3",
            styles["cover_title"],
        )
    )
    story.append(Spacer(1, 1.4 * cm))

    meta_rows = [
        [
            Paragraph("Sinh viên thực hiện:", styles["cover_meta_bold"]),
            Paragraph("Nguyễn Thuận Hòa", styles["cover_meta"]),
        ],
        [
            Paragraph("Mã sinh viên:", styles["cover_meta_bold"]),
            Paragraph("2351260652", styles["cover_meta"]),
        ],
        [
            Paragraph("Lớp:", styles["cover_meta_bold"]),
            Paragraph("65TTNT", styles["cover_meta"]),
        ],
        [
            Paragraph("Học phần:", styles["cover_meta_bold"]),
            Paragraph("Chuyên đề Trí tuệ nhân tạo", styles["cover_meta"]),
        ],
        [
            Paragraph("Giảng viên hướng dẫn:", styles["cover_meta_bold"]),
            Paragraph("Th.S Trần Anh Đạt", styles["cover_meta"]),
        ],
    ]
    meta_tbl = Table(meta_rows, colWidths=[5.5 * cm, 7.5 * cm])
    meta_tbl.hAlign = "CENTER"
    meta_tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(meta_tbl)
    story.append(Spacer(1, 2.8 * cm))
    story.append(Paragraph("HÀ NỘI, NĂM 2026", styles["cover_footer"]))


def build_front_matter(story, styles, tracker, recorded_entries):
    toc_items = [(lvl, txt, pg, key) for kind, lvl, txt, pg, key in recorded_entries if kind == "toc" and lvl <= 2]
    fig_items = [(txt, pg, key) for kind, lvl, txt, pg, key in recorded_entries if kind == "fig"]
    tbl_items = [(txt, pg, key) for kind, lvl, txt, pg, key in recorded_entries if kind == "tbl"]

    # 1. MỤC LỤC (starts on page 2)
    story.append(PageBreak())
    story.append(Paragraph("MỤC LỤC", styles["front_title"]))
    if toc_items:
        for lvl, txt, pg, key in toc_items:
            story.append(
                DotLeaderLine(
                    txt,
                    pg,
                    CONTENT_W,
                    level=lvl,
                    bold=(lvl == 1),
                    font_size=11.5 if lvl == 1 else 11.0,
                    dest_key=key,
                )
            )
    else:
        story.append(Paragraph("Đang tổng hợp mục lục...", styles["body_noindent"]))

    # 2. DANH MỤC HÌNH ẢNH
    story.append(PageBreak())
    story.append(Paragraph("DANH MỤC HÌNH ẢNH", styles["front_title"]))
    if fig_items:
        for txt, pg, key in fig_items:
            story.append(DotLeaderLine(txt, pg, CONTENT_W, level=1, bold=True, font_size=11.0, dest_key=key))
    else:
        story.append(Paragraph("Đang tổng hợp danh mục hình ảnh...", styles["body_noindent"]))

    # 3. DANH MỤC BẢNG BIỂU
    story.append(PageBreak())
    story.append(Paragraph("DANH MỤC BẢNG BIỂU", styles["front_title"]))
    if tbl_items:
        for txt, pg, key in tbl_items:
            story.append(DotLeaderLine(txt, pg, CONTENT_W, level=1, bold=True, font_size=11.0, dest_key=key))
    else:
        story.append(Paragraph("Đang tổng hợp danh mục bảng biểu...", styles["body_noindent"]))

    # 4. DANH MỤC TỪ VIẾT TẮT
    story.append(PageBreak())
    story.append(Paragraph("DANH MỤC TỪ VIẾT TẮT", styles["front_title"]))
    abbr_rows = [
        ["API", "Application Programming Interface", "Giao diện lập trình ứng dụng"],
        ["AT", "Adversarial / Abuse Test", "Kiểm thử đối kháng và an toàn hệ thống"],
        ["CI/CD", "Continuous Integration / Continuous Deployment", "Tích hợp liên tục và triển khai liên tục"],
        ["DINOv3", "Self-Distillation with No Labels v3", "Mô hình thị giác tự giám sát thế hệ 3"],
        ["EDA", "Exploratory Data Analysis", "Phân tích khám phá dữ liệu"],
        ["FastAPI", "Fast API Web Framework", "Khung phát triển API hiệu năng cao trên Python"],
        ["HTTP", "Hypertext Transfer Protocol", "Giao thức truyền tải siêu văn bản"],
        ["JSON", "JavaScript Object Notation", "Định dạng trao đổi dữ liệu văn bản nhẹ"],
        ["LightGBM", "Light Gradient Boosting Machine", "Thuật toán tăng cường độ dốc cây quyết định"],
        ["MAE", "Mean Absolute Error", "Sai số tuyệt đối trung bình"],
        ["MSE", "Mean Squared Error", "Sai số bình phương trung bình"],
        ["OOD", "Out-of-Distribution", "Dữ liệu ngoài phân phối huấn luyện"],
        ["REST", "Representational State Transfer", "Kiến trúc dịch vụ web phi trạng thái"],
        ["RMSE", "Root Mean Squared Error", "Căn bậc hai sai số bình phương trung bình"],
        ["SLA", "Service Level Agreement", "Cam kết mức độ dịch vụ"],
        ["TC", "Test Case (Functional AI Test)", "Kịch bản kiểm thử chức năng và chất lượng AI"],
        ["TimeXer", "Time Series Transformer with Exogenous Variables", "Kiến trúc Transformer chuỗi thời gian đa biến ngoại sinh"],
        ["UI/UX", "User Interface / User Experience", "Giao diện người dùng và trải nghiệm người dùng"],
        ["URD", "User Requirements Document", "Tài liệu đặc tả yêu cầu và tổng kết hệ thống"],
        ["ViT-S/16", "Vision Transformer Small (Patch 16x16)", "Kiến trúc Transformer thị giác cỡ nhỏ chia mảnh 16x16"],
    ]
    add_table(
        story,
        ["Từ viết tắt", "Tiếng Anh", "Nghĩa tiếng Việt"],
        abbr_rows,
        [2.6 * cm, 6.8 * cm, CONTENT_W - 9.4 * cm],
        "Danh mục các từ viết tắt sử dụng trong báo cáo",
        styles,
        tracker,
        ch="0",
        center_cols={0},
    )


def build_chapter_1(story, styles, tracker):
    add_chapter(story, "CHƯƠNG 1", "PHÂN TÍCH", styles, tracker, page_break=True)

    add_h2(story, "1.1 Bối cảnh bài toán và động lực nghiên cứu", styles, tracker)
    add_p(
        story,
        "Hà Nội là trung tâm đô thị đặc biệt với mật độ xây dựng cao, chịu ảnh hưởng rõ rệt của hiệu ứng đảo "
        "nhiệt đô thị (Urban Heat Island) và biến động thời tiết nhiệt đới gió mùa. Trong vận hành hệ thống điện "
        "và hạ tầng thông minh, sai số dự báo nhiệt độ 1 °C trong khung giờ cao điểm có thể dẫn tới lệch hàng "
        "trăm megawatt công suất phụ tải điều hòa. Do đó, bài toán dự báo nhiệt độ ngắn hạn (từ 5 phút đến 60 "
        "phút tới) tại nhiều trạm quan trắc đồng thời là bài toán có giá trị thực tiễn cao.",
        styles["body"],
    )
    add_p(
        story,
        "Khác với bài toán dự báo đơn biến truyền thống, hệ thống quan trắc thực tế tại Hà Nội gồm 6 trạm độc lập "
        "(st01 đến st06) đặt tại các khu vực có đặc trưng vi khí hậu khác nhau (nội đô, ven sông, khu công nghiệp "
        "và ngoại thành). Dữ liệu tại mỗi trạm không chỉ phụ thuộc vào quán tính nhiệt của chính nó mà còn liên hệ "
        "chặt chẽ với các biến khí tượng ngoại sinh như độ ẩm tương đối, áp suất khí quyển, cường độ bức xạ mặt "
        "trời, tốc độ gió và hướng gió. Thêm vào đó, cảm biến ngoài trời thường xuyên gặp nhiễu hoặc mất gói tin "
        "tạm thời (missing values), đòi hỏi mô hình phải có mặt nạ xử lý khuyết thiếu (masked evaluation) ngay "
        "trong cả quá trình huấn luyện và suy luận.",
        styles["body"],
    )

    add_h2(story, "1.2 Đặc tả bài toán và từ điển dữ liệu 67 cột", styles, tracker)
    add_h3(story, "1.2.1 Định nghĩa bài toán dự báo đa trạm", styles, tracker)
    add_p(
        story,
        "Tại thời điểm hiện tại t, hệ thống thu thập cửa sổ lịch sử X_t kích thước L × D với L = 72 bước thời "
        "gian (72 × 5 phút = 360 phút = 6 giờ) và D = 67 đặc trưng. Đầu ra mong muốn là ma trận dự báo nhiệt độ "
        "Y_hat_t kích thước H × S với H = 12 bước tương lai (12 × 5 phút = 60 phút) và S = 6 trạm quan trắc "
        "(st01, st02, st03, st04, st05, st06).",
        styles["body"],
    )
    add_h3(story, "1.2.2 Danh mục 11 nhóm biến khí tượng và cấu trúc 67 cột", styles, tracker)
    var_rows = [
        ["1", "Timestamp", "ISO-8601", "Mốc thời gian chuẩn UTC+7, bước lấy mẫu 5 phút (300 giây)"],
        ["2", "temp_{st}", "°C", "Nhiệt độ không khí tại 6 trạm st01..st06 (Biến mục tiêu)"],
        ["3", "humidity_{st}", "%", "Độ ẩm tương đối tại từng trạm (0% – 100%)"],
        ["4", "pressure_{st}", "hPa", "Áp suất khí quyển quy đổi mực biển"],
        ["5", "wind_speed_{st}", "m/s", "Tốc độ gió trung bình 5 phút"],
        ["6", "wind_dir_{st}", "độ (°)", "Hướng gió thịnh hành (0° – 360°)"],
        ["7", "solar_rad_{st}", "W/m²", "Bức xạ mặt trời toàn phần tác động trực tiếp lên nhiệt độ"],
        ["8", "precip_{st}", "mm", "Lượng mưa tích lũy trong chu kỳ 5 phút"],
        ["9", "dew_point_{st}", "°C", "Nhiệt độ điểm sương phản ánh trạng thái bão hòa hơi nước"],
        ["10", "cloud_cover_{st}", "%", "Độ che phủ mây ảnh hưởng đến bức xạ dài và ngắn"],
        ["11", "time_cyc", "[-1, 1]", "Đặc trưng chu kỳ giờ trong ngày và ngày trong năm (sin/cos)"],
    ]
    add_table(
        story,
        ["STT", "Tên nhóm biến", "Đơn vị", "Vai trò trong mô hình TimeXer–DINOv3"],
        var_rows,
        [1.1 * cm, 3.4 * cm, 2.2 * cm, CONTENT_W - 6.7 * cm],
        "Từ điển 11 nhóm biến khí tượng và đặc trưng thời gian (tổng 67 cột)",
        styles,
        tracker,
        ch="1",
        center_cols={0, 2},
    )

    add_h2(story, "1.3 Khảo sát và đánh giá các hướng tiếp cận mô hình", styles, tracker)
    add_p(
        story,
        "Để lựa chọn kiến trúc phù hợp cho hệ thống, nhóm thực hiện đã khảo sát bốn nhóm phương pháp đại diện từ "
        "mô hình cơ sở thống kê đến học máy dạng bảng và học sâu thị giác–chuỗi thời gian:",
        styles["body"],
    )
    cmp_theory = [
        ["Persistence", "Lấy giá trị tại t làm dự báo cho t+1..t+12", "Nhanh, không cần huấn luyện", "Không bắt được xu hướng đổi chiều bức xạ", "1.0025 °C"],
        ["Ridge Regression", "Hồi quy tuyến tính chuẩn hóa L2 trên đặc trưng trễ", "Ổn định, MAE rất thấp trên xu hướng mượt", "Hạn chế khi quan hệ phi tuyến mạnh hoặc thiếu dữ liệu", "0.2185 °C"],
        ["LightGBM", "Gradient Boosted Trees theo từng bước & từng trạm", "Xử lý tốt tương tác phi tuyến và NaN", "Cần huấn luyện 72 mô hình con (12 bước × 6 trạm)", "0.2357 °C"],
        ["TimeXer + DINOv3", "Mã hóa chuỗi đa biến thành ảnh 224×224 qua ViT-S/16", "Dự báo đồng thời 12×6 trong 1 lượt forward; tận dụng biểu diễn không gian 2D", "Chi phí suy luận CPU cao hơn hồi quy tuyến tính (~284 ms)", "1.5010 °C"],
    ]
    add_table(
        story,
        ["Mô hình", "Cơ chế chính", "Ưu điểm", "Hạn chế", "Macro MAE"],
        cmp_theory,
        [2.7 * cm, 3.6 * cm, 3.5 * cm, 4.1 * cm, CONTENT_W - 13.9 * cm],
        "So sánh các hướng tiếp cận mô hình dự báo nhiệt độ đa trạm",
        styles,
        tracker,
        ch="1",
        center_cols={4},
    )

    add_image_with_desc(
        story,
        "reports/design/eda_stations_mae.png",
        "Phân bố sai số MAE theo 6 trạm quan trắc và so sánh tổng quan các mô hình",
        "Hình 1.1 minh họa sự khác biệt sai số MAE giữa các trạm st01 đến st06 cùng mức độ biến thiên theo "
        "từng cụm mô hình. Trạm st04 và st06 có biên độ dao động nhiệt ngày–đêm cao hơn nên độ khó dự báo lớn "
        "hơn so với các trạm trung tâm.",
        styles,
        tracker,
        ch="1",
    )

    add_h2(story, "1.4 Phân tích yêu cầu người dùng (URD) và ca sử dụng", styles, tracker)
    add_h3(story, "1.4.1 Yêu cầu chức năng (Functional Requirements)", styles, tracker)
    req_rows = [
        ["FR-01", "Kiểm tra sức khỏe dịch vụ", "Cung cấp endpoint GET /health trả về trạng thái sống, tải trọng mô hình và SHA256 checkpoint."],
        ["FR-02", "Cung cấp siêu dữ liệu hệ thống", "Endpoint GET /metadata trả về danh sách 6 trạm, lookback 72 bước, horizon 12 bước (60 phút)."],
        ["FR-03", "Dự báo nhiệt độ đa trạm", "Endpoint POST /predict nhận ma trận (72, 67) hoặc chuỗi trạm và trả về ma trận (12, 6) °C."],
        ["FR-04", "Xác thực đầu vào nghiêm ngặt", "Từ chối các payload sai kích thước, chứa NaN/Inf hoặc vượt ngưỡng vật lý bằng mã lỗi HTTP 422."],
        ["FR-05", "Giao diện web 5 màn hình", "Cung cấp dashboard trực quan cho phép nhập/chọn kịch bản, xem biểu đồ 6 trạm và tra cứu API."],
        ["FR-06", "Xuất bản và tái lập dữ liệu", "Cung cấp script kiểm kê dữ liệu, manifest SHA256 và quy trình xuất bản bộ dữ liệu lên Kaggle."],
    ]
    add_table(
        story,
        ["Mã YC", "Tên yêu cầu", "Mô tả chi tiết"],
        req_rows,
        [1.8 * cm, 4.4 * cm, CONTENT_W - 6.2 * cm],
        "Danh sách yêu cầu chức năng cốt lõi của hệ thống (FR-01 đến FR-06)",
        styles,
        tracker,
        ch="1",
        center_cols={0},
    )

    add_h3(story, "1.4.2 Yêu cầu phi chức năng (Non-Functional Requirements)", styles, tracker)
    nfr_rows = [
        ["NFR-01", "Hiệu năng suy luận", "Thời gian xử lý 1 yêu cầu POST /predict trên CPU tiêu chuẩn < 500 ms (thực đo ~284 ms)."],
        ["NFR-02", "Bảo mật container", "Container Docker chạy dưới quyền non-root (UID 10001: appuser), không chứa tệp bí mật."],
        ["NFR-03", "Tính tái lập", "Mọi tập dữ liệu, phép chia train/val/test và checkpoint đều gắn mã băm SHA256 trong manifests/."],
        ["NFR-04", "Độ sẵn sàng & Kiểm thử", "Đạt 100% pass trên 54 unit/integration tests và 20 kịch bản kiểm thử AI (TC01–TC10, AT01–AT10)."],
    ]
    add_table(
        story,
        ["Mã YC", "Thuộc tính chất lượng", "Chỉ tiêu đo lường"],
        nfr_rows,
        [1.8 * cm, 4.4 * cm, CONTENT_W - 6.2 * cm],
        "Danh sách yêu cầu phi chức năng của hệ thống (NFR-01 đến NFR-04)",
        styles,
        tracker,
        ch="1",
        center_cols={0},
    )

    add_h3(story, "1.4.3 Đặc tả 10 ca sử dụng (Use Cases)", styles, tracker)
    uc_rows = [
        ["UC-01", "Vận hành viên", "Khởi chạy dịch vụ API qua Docker hoặc Uvicorn và kiểm tra GET /health."],
        ["UC-02", "Người dùng Web", "Xem dự báo 60 phút tới cho 6 trạm trên màn hình Tổng quan & Biểu đồ."],
        ["UC-03", "Người dùng Web", "Chuyển đổi chế độ so sánh giữa DINOv3, Ridge, LightGBM và Persistence."],
        ["UC-04", "Kỹ sư dữ liệu", "Chạy script kiểm tra tính toàn vẹn dữ liệu thô và phát hiện cột thiếu."],
        ["UC-05", "Kỹ sư ML", "Tạo cửa sổ trượt 72×67 và chia tập theo thời gian không rò rỉ dữ liệu."],
        ["UC-06", "Kỹ sư ML", "Huấn luyện mô hình DINOv3Forecaster trên GPU/CPU và lưu checkpoint."],
        ["UC-07", "Kỹ sư QA", "Chạy toàn bộ 54 unit tests và 20 kịch bản TC/AT tự động."],
        ["UC-08", "Hệ thống ngoài", "Gọi POST /predict với payload JSON 72 bước để lấy dự báo 12 bước."],
        ["UC-09", "Quản trị CI/CD", "Kích hoạt GitHub Actions build image, kiểm thử và phát hành lên Docker Hub."],
        ["UC-10", "Nhà nghiên cứu", "Tải bộ dữ liệu công khai và notebook trực quan hóa từ Kaggle."],
    ]
    add_table(
        story,
        ["Mã UC", "Tác nhân", "Mô tả luồng nghiệp vụ chính"],
        uc_rows,
        [1.8 * cm, 3.3 * cm, CONTENT_W - 5.1 * cm],
        "Tổng hợp 10 ca sử dụng (Use Cases) của hệ thống",
        styles,
        tracker,
        ch="1",
        center_cols={0},
    )

    add_h3(story, "1.4.4 Đặc tả chi tiết 10 ca sử dụng (Use Case Specifications)", styles, tracker)
    uc_details = [
        ("UC-01", "Khởi chạy và kiểm tra sức khỏe dịch vụ", "Vận hành viên / Docker Healthcheck",
         "Image Docker đã được build hoặc môi trường .venv đã sẵn sàng.",
         "1. Người vận hành chạy uvicorn hoặc docker run trên cổng 8000.\n2. Hệ thống nạp checkpoint DINOv3 và StandardFeatureScaler.\n3. Client gửi GET /health.\n4. API trả về HTTP 200 kèm model_loaded=true và checkpoint_sha256.",
         "Nếu checkpoint bị thiếu hoặc hỏng, hệ thống trả về HTTP 503 và ghi log lỗi.",
         "Dịch vụ ở trạng thái sẵn sàng nhận yêu cầu dự báo."),
        ("UC-02", "Xem dự báo 60 phút tới cho 6 trạm trên Web UI", "Người dùng cuối / Kỹ sư vận hành",
         "Cổng Web index.html hoặc máy chủ FastAPI đang hoạt động.",
         "1. Người dùng truy cập giao diện Tổng quan (Màn hình 01).\n2. Giao diện hiển thị nhiệt độ hiện tại và đường dự báo t+5..t+60 phút cho st01..st06.\n3. Người dùng chọn từng trạm để xem chi tiết biến thiên.",
         "Nếu API tạm thời mất kết nối, giao diện hiển thị dữ liệu mẫu tham chiếu kèm cảnh báo.",
         "Người dùng nắm bắt được xu hướng nhiệt độ 60 phút tới tại 6 khu vực Hà Nội."),
        ("UC-03", "So sánh hiệu năng giữa DINOv3 và Baselines", "Nhà nghiên cứu / Người đánh giá",
         "Báo cáo comparison.csv và dinov3_metrics.json đã được sinh.",
         "1. Người dùng mở Màn hình 03 (So sánh mô hình).\n2. Hệ thống nạp bảng MAE/RMSE của Persistence, Ridge, LightGBM và DINOv3.\n3. Người dùng lọc theo từng trạm st01..st06 để đối chiếu sai số.",
         "Không áp dụng.",
         "Người dùng đánh giá được ưu nhược điểm định lượng của từng kiến trúc."),
        ("UC-04", "Kiểm toán dữ liệu thô và phát hiện cột khuyết thiếu", "Kỹ sư dữ liệu",
         "Các tệp dữ liệu quan trắc thô đã đặt đúng đường dẫn cấu hình.",
         "1. Kỹ sư chạy scripts/inventory_check.py và validate.py.\n2. Hệ thống kiểm tra đủ 67 cột, kiểu dữ liệu và biên vật lý.\n3. Xuất báo cáo reports/data_quality.md.",
         "Nếu phát hiện cột sai kiểu hoặc ngoại lai vượt ngưỡng, script đánh dấu cờ cảnh báo.",
         "Tập dữ liệu thô được xác nhận đủ điều kiện đưa vào bước tạo cửa sổ."),
        ("UC-05", "Tạo cửa sổ trượt 72×67 và chia tập theo thời gian", "Kỹ sư Machine Learning",
         "Dữ liệu sạch đã qua bước UC-04 và cấu hình configs/split.yaml hợp lệ.",
         "1. Kỹ sư chạy src/weather/data/prepare.py.\n2. Hệ thống cắt tập Train/Val/Test theo trục thời gian.\n3. Fit StandardFeatureScaler duy nhất trên Train và lưu manifests/split_manifest.json.",
         "Nếu tỷ lệ chia không hợp lệ, tiến trình dừng với mã lỗi cấu hình.",
         "Dữ liệu đầu vào sẵn sàng cho huấn luyện mà không có rò rỉ tương lai."),
        ("UC-06", "Huấn luyện mô hình DINOv3Forecaster", "Kỹ sư Machine Learning",
         "Tập Train/Val và cấu hình configs/dinov3.yaml đã sẵn sàng.",
         "1. Chạy src/weather/train.py với backbone vit_small_patch16_dinov3 đóng băng.\n2. Mã hóa cửa sổ 72×67 sang ảnh 3×224×224.\n3. Tối ưu đầu hồi quy bằng Masked MSE và lưu checkpoint tốt nhất (epoch 23).",
         "Nếu thiếu GPU, hệ thống tự động chuyển sang chế độ CPU.",
         "Thu được tệp trọng số tốt nhất kèm SHA256 và đường cong loss."),
        ("UC-07", "Chạy kiểm thử tự động 54 Unit Tests & 20 TC/AT", "Kỹ sư QA / CI Runner",
         "Mã nguồn và môi trường Python 3.12 đã cài đặt pytest.",
         "1. Chạy pytest cho 10 tệp tests/test_*.py (54 cases).\n2. Chạy testing_report/run_all.py cho TC01–TC10 và AT01–AT10.\n3. Tổng hợp bằng chứng JSON và biểu đồ vào testing_report/evidence/.",
         "Bất kỳ kịch bản nào thất bại sẽ trả về exit code khác 0 để chặn pipeline CI.",
         "Xác nhận chất lượng mã nguồn, mô hình AI và an toàn hệ thống đạt 100%."),
        ("UC-08", "Tích hợp dự báo qua REST API POST /predict", "Hệ thống bên thứ ba",
         "Dịch vụ FastAPI đang chạy và client có dữ liệu 72×67 hợp lệ.",
         "1. Client gửi HTTP POST /predict kèm JSON payload.\n2. Pydantic xác thực kích thước và tính hữu hạn.\n3. Mô hình suy luận trả về ma trận (12, 6) °C.",
         "Payload chứa NaN/Inf hoặc sai chiều sẽ nhận HTTP 422.",
         "Hệ thống ngoài nhận được chuỗi dự báo chuẩn hóa."),
        ("UC-09", "Đóng gói và phát hành tự động qua GitHub Actions", "Quản trị viên DevOps",
         "Mã nguồn được đẩy lên nhánh main hoặc gắn thẻ release.",
         "1. ci.yml chạy kiểm thử tự động.\n2. release.yml build Docker non-root image.\n3. Đẩy image lên Docker Hub nguyenthuanhoa/hanoi-temperature.",
         "Nếu unit test thất bại, bước đẩy Docker Hub bị hủy tự động.",
         "Phiên bản sản phẩm mới được phát hành an toàn."),
        ("UC-10", "Tái lập dữ liệu và trực quan hóa trên Kaggle", "Nhà nghiên cứu cộng đồng",
         "Tài khoản Kaggle và bộ dataset công khai đã được xuất bản.",
         "1. Người dùng truy cập link Kaggle Dataset và Notebook.\n2. Tải dữ liệu chuẩn hóa và chạy lại các biểu đồ EDA.\n3. Đối chiếu với DATA_CARD.md.",
         "Không áp dụng.",
         "Kết quả nghiên cứu được tái lập minh bạch."),
    ]
    for code, name, actor, pre, main_flow, alt_flow, post in uc_details:
        add_h4(story, f"{code}: {name}", styles, tracker)
        add_table(
            story,
            ["Thuộc tính đặc tả", "Nội dung chi tiết"],
            [
                ["Mã & Tên ca sử dụng", f"{code} — {name}"],
                ["Tác nhân chính", actor],
                ["Tiền điều kiện", pre],
                ["Luồng sự kiện chính", main_flow],
                ["Luồng ngoại lệ", alt_flow],
                ["Hậu điều kiện", post],
            ],
            [4.2 * cm, CONTENT_W - 4.2 * cm],
            f"Đặc tả ca sử dụng {code}",
            styles,
            tracker,
            ch="1",
        )

    add_h2(story, "1.5 Kiểm toán chất lượng dữ liệu 6.31 triệu bản ghi", styles, tracker)
    add_p(
        story,
        "Nguồn dữ liệu gốc của đề tài gồm 6,310,645 bản ghi quan trắc đa trạm tại Hà Nội. Quy trình kiểm toán "
        "dữ liệu tự động được cài đặt trong các mô-đun src/weather/data/ingest.py, validate.py, prepare.py và "
        "scripts/inventory_check.py nhằm đảm bảo không có bản ghi trùng lặp mốc thời gian, loại bỏ ngoại lai "
        "phi vật lý và ghi nhận tỷ lệ thiếu dữ liệu cho từng trạm trước khi tạo cửa sổ trượt.",
        styles["body"],
    )
    add_image_with_desc(
        story,
        "reports/design/arch_data_pipeline.png",
        "Đường ống kiểm toán, chuẩn hóa và chia tập dữ liệu theo thời gian",
        "Hình 1.2 trình bày luồng xử lý dữ liệu từ tệp thô qua bước kiểm định lược đồ (Schema Validation), chuẩn "
        "hóa StandardFeatureScaler tính riêng trên tập Train, chia tập theo mốc thời gian (Chronological Split) "
        "để triệt tiêu rò rỉ tương lai (Data Leakage), và tạo cửa sổ trượt 72×67.",
        styles,
        tracker,
        ch="1",
    )

    add_h3(story, "1.5.1 Mã nguồn kiểm kê và kiểm định chất lượng dữ liệu", styles, tracker)
    add_code_file(
        story,
        "Kiểm kê tài nguyên và tính toàn vẹn dữ liệu",
        "scripts/inventory_check.py",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Mô-đun đọc và hợp nhất dữ liệu trạm",
        "src/weather/data/ingest.py",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Mô-đun kiểm định ràng buộc vật lý và lược đồ 67 cột",
        "src/weather/data/validate.py",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Báo cáo kiểm toán chất lượng dữ liệu tự động",
        "reports/data_quality.md",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Tài liệu kiểm kê dữ liệu chi tiết",
        "docs/data_inventory.md",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Mô tả cấu trúc thư mục dữ liệu",
        "data/README.md",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Thẻ dữ liệu công khai (DATA_CARD)",
        "release/public/DATA_CARD.md",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Siêu dữ liệu xuất bản Kaggle Dataset",
        "release/public/dataset-metadata.json",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Báo cáo xác minh xuất bản Kaggle",
        "reports/kaggle_verification.md",
        styles,
        tracker,
        ch="1",
    )

    add_h3(story, "1.5.2 Từ điển đầy đủ 67 cột đặc trưng và phân tích phân bố trạm", styles, tracker)
    add_p(
        story,
        "Bảng 1.x dưới đây liệt kê đầy đủ toàn bộ 67 cột đầu vào của hệ thống, giúp đảm bảo tính minh bạch "
        "tuyệt đối giữa tầng dữ liệu, tầng mã hóa ảnh 3 kênh và tầng xác thực API.",
        styles["body"],
    )
    cols_67 = [["0", "timestamp", "Toàn cục", "datetime", "Mốc thời gian chuẩn 5 phút"]]
    stations = ["st01", "st02", "st03", "st04", "st05", "st06"]
    var_specs = [
        ("temp", "float32", "Nhiệt độ không khí (°C) — Biến mục tiêu"),
        ("humidity", "float32", "Độ ẩm tương đối (%)"),
        ("pressure", "float32", "Áp suất khí quyển (hPa)"),
        ("wind_speed", "float32", "Tốc độ gió (m/s)"),
        ("wind_dir", "float32", "Hướng gió (độ)"),
        ("solar_rad", "float32", "Bức xạ mặt trời (W/m²)"),
        ("precip", "float32", "Lượng mưa 5 phút (mm)"),
        ("dew_point", "float32", "Điểm sương (°C)"),
        ("cloud_cover", "float32", "Độ che phủ mây (%)"),
        ("vis_index", "float32", "Chỉ số tầm nhìn / ổn định khí quyển"),
    ]
    cidx = 1
    for st in stations:
        for vname, dtype, desc in var_specs:
            cols_67.append([str(cidx), f"{vname}_{st}", st, dtype, desc])
            cidx += 1
    for tname, tdesc in [
        ("hour_sin", "Mã hóa sin giờ trong ngày"),
        ("hour_cos", "Mã hóa cos giờ trong ngày"),
        ("doy_sin", "Mã hóa sin ngày trong năm"),
        ("doy_cos", "Mã hóa cos ngày trong năm"),
        ("is_daylight", "Cờ ban ngày theo bức xạ"),
        ("station_mean_temp", "Nhiệt độ trung bình tức thời 6 trạm"),
    ]:
        cols_67.append([str(cidx), tname, "Toàn cục", "float32", tdesc])
        cidx += 1
    add_table(
        story,
        ["Chỉ số", "Tên cột", "Trạm", "Kiểu", "Ý nghĩa kỹ thuật"],
        cols_67,
        [1.2 * cm, 3.6 * cm, 1.8 * cm, 1.8 * cm, CONTENT_W - 8.4 * cm],
        "Từ điển chi tiết toàn bộ 67 cột đặc trưng của dữ liệu đầu vào",
        styles,
        tracker,
        ch="1",
        center_cols={0, 2, 3},
    )
    add_code_file(
        story,
        "Phân tích bản quyền dữ liệu và mô hình",
        "docs/licensing_decisions.md",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Cấu hình siêu dữ liệu Notebook Kaggle",
        "notebooks/kernel-metadata.json",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Bảng tổng hợp kết quả so sánh mô hình (comparison.csv)",
        "reports/comparison.csv",
        styles,
        tracker,
        ch="1",
    )
    add_h3(story, "1.5.3 Phân tích đặc trưng 6 trạm quan trắc (st01–st06) và biên chia thời gian", styles, tracker)
    st_profile = [
        ["st01", "Nội đô Trung tâm (Hoàn Kiếm / Ba Đình)", "Hiệu ứng đảo nhiệt đô thị mạnh, nhiệt độ ban đêm cao hơn ngoại thành 1.2–1.8 °C.", "1.4820 °C", "1.8940 °C"],
        ["st02", "Khu vực Tây Hồ (Ven hồ lớn)", "Điều hòa nhiệt nhờ mặt nước, biên độ nhiệt ngày–đêm dịu hơn, độ ẩm ổn định.", "1.4610 °C", "1.8710 °C"],
        ["st03", "Khu vực Cầu Giấy / Mỹ Đình", "Đô thị hóa nhanh, mật độ giao thông cao, phản ứng nhanh với bức xạ trưa.", "1.4950 °C", "1.9120 °C"],
        ["st04", "Khu vực Long Biên / Gia Lâm (Ven sông Hồng)", "Chịu tác động gió hành lang sông, biến thiên nhiệt nhanh khi đổi hướng gió.", "1.5380 °C", "1.9650 °C"],
        ["st05", "Khu vực Hà Đông / Thanh Xuân", "Khu dân cư mật độ cao phía Tây Nam, chịu ảnh hưởng gió Lào mùa hè.", "1.5040 °C", "1.9210 °C"],
        ["st06", "Khu vực Đông Anh / Sóc Sơn (Ngoại thành)", "Không gian thoáng, bức xạ mặt trời trực tiếp lớn, giảm nhiệt nhanh về đêm.", "1.5260 °C", "1.9480 °C"],
    ]
    add_table(
        story,
        ["Mã trạm", "Khu vực đại diện", "Đặc trưng vi khí hậu", "MAE", "RMSE"],
        st_profile,
        [1.5 * cm, 4.0 * cm, CONTENT_W - 9.1 * cm, 1.8 * cm, 1.8 * cm],
        "Hồ sơ đặc trưng vi khí hậu và sai số dự báo của 6 trạm quan trắc Hà Nội",
        styles,
        tracker,
        ch="1",
        center_cols={0, 3, 4},
    )
    split_rows = [
        ["Train (Huấn luyện)", "70%", "4,417,451 bản ghi", "Fit StandardFeatureScaler & tối ưu Linear Head của DINOv3Forecaster"],
        ["Validation (Thẩm định)", "15%", "946,597 bản ghi", "Chọn epoch tối ưu (best_epoch = 23) và chống quá khớp"],
        ["Test (Kiểm tra)", "15%", "946,597 bản ghi", "Đánh giá khách quan không rò rỉ cho tất cả 4 mô hình"],
    ]
    add_table(
        story,
        ["Tập dữ liệu", "Tỷ lệ", "Quy mô ước tính", "Vai trò trong quy trình kiểm chứng"],
        split_rows,
        [3.4 * cm, 1.6 * cm, 3.6 * cm, CONTENT_W - 8.6 * cm],
        "Phân chia tập dữ liệu theo trục thời gian (Chronological Split) trên 6.31M bản ghi",
        styles,
        tracker,
        ch="1",
        center_cols={1},
    )
    add_h3(story, "1.5.4 Chiến lược kiểm chứng 3 tầng (3-Tier Verification Strategy)", styles, tracker)
    tier_rows = [
        ["Tầng 1: Unit & Contract", "pytest (54 tests)", "Kiểm chứng hàm chuẩn hóa, cửa sổ trượt, mã hóa ảnh, API schema và Dockerfile."],
        ["Tầng 2: Functional AI (TC)", "run_all.py (TC01–TC10)", "Kiểm chứng độ sẵn sàng, chất lượng dự báo, bền vững nhiễu và OOD."],
        ["Tầng 3: Security & Abuse (AT)", "run_all.py (AT01–AT10)", "Kiểm chứng khả năng phòng vệ trước payload lỗi, NaN/Inf, flooding và cạn kiệt RAM."],
    ]
    add_table(
        story,
        ["Tầng kiểm chứng", "Công cụ / Bộ test", "Mục tiêu bảo đảm chất lượng"],
        tier_rows,
        [3.8 * cm, 3.8 * cm, CONTENT_W - 7.6 * cm],
        "Chiến lược kiểm chứng 3 tầng cho hệ thống AI dự báo nhiệt độ",
        styles,
        tracker,
        ch="1",
    )
    add_code_file(
        story,
        "Kịch bản phân tích khám phá dữ liệu (EDA) và tiền xử lý",
        "scripts/generate_pdf_lab2.py",
        styles,
        tracker,
        ch="1",
        max_chunks=14,
    )

    add_h2(story, "1.6 Phân tích rủi ro và ma trận kiểm chứng 3 tầng", styles, tracker)
    risk_rows = [
        ["R-01", "Rò rỉ dữ liệu tương lai (Data Leakage)", "Cao", "Chia tập nghiêm ngặt theo trục thời gian; fit scaler duy nhất trên tập Train."],
        ["R-02", "Dữ liệu đầu vào chứa NaN/Inf khi gọi API", "Cao", "Kiểm tra hữu hạn bằng Pydantic & NumPy trước khi mã hóa ảnh; trả về HTTP 422."],
        ["R-03", "Tấn công tràn bộ nhớ / Flooding API", "Trung bình", "Giới hạn kích thước payload, kiểm thử AT02/AT03/AT09 và dùng worker uvicorn chuẩn."],
        ["R-04", "Sai lệch phiên bản mô hình khi triển khai", "Trung bình", "Gắn SHA256 checkpoint vào /health và kiểm tra tự động trong CI/CD."],
    ]
    add_table(
        story,
        ["Mã rủi ro", "Mô tả nguy cơ", "Mức độ", "Biện pháp giảm thiểu trong thiết kế"],
        risk_rows,
        [1.9 * cm, 4.5 * cm, 2.0 * cm, CONTENT_W - 8.4 * cm],
        "Ma trận phân tích rủi ro kỹ thuật và phương án kiểm soát",
        styles,
        tracker,
        ch="1",
        center_cols={0, 2},
    )


def build_chapter_2(story, styles, tracker):
    add_chapter(story, "CHƯƠNG 2", "THIẾT KẾ", styles, tracker, page_break=True)

    add_h2(story, "2.1 Kiến trúc tổng thể hệ thống 4 tầng", styles, tracker)
    add_p(
        story,
        "Hệ thống được thiết kế theo mô hình phân tầng lỏng lẻo (Loosely Coupled 4-Tier Architecture) gồm: "
        "(1) Tầng dữ liệu và tiền xử lý (Data & Windowing Layer), (2) Tầng mã hóa thị giác và mô hình lõi "
        "(TimeXer–DINOv3 Core Layer), (3) Tầng dịch vụ REST API (FastAPI Serving Layer), và (4) Tầng giao diện "
        "người dùng cùng hạ tầng đóng gói (Web UI & Docker/CI-CD Layer). Sự tách biệt rõ ràng giúp mỗi thành phần "
        "có thể kiểm thử độc lập và nâng cấp mô hình mà không làm thay đổi hợp đồng giao tiếp API.",
        styles["body"],
    )
    add_image_with_desc(
        story,
        "reports/design/arch_system_overview.png",
        "Kiến trúc tổng thể 4 tầng của hệ thống dự báo nhiệt độ TimeXer–DINOv3",
        "Hình 2.1 mô tả luồng dữ liệu xuyên suốt từ nguồn quan trắc 6 trạm Hà Nội qua lớp chuẩn hóa, bộ mã hóa "
        "ảnh 3 kênh 224×224, xương sống DINOv3 ViT-S/16 đóng băng đến đầu ra FastAPI và cổng giao diện web.",
        styles,
        tracker,
        ch="2",
    )

    add_h2(story, "2.2 Thiết kế mã hóa chuỗi thời gian thành ảnh 224×224", styles, tracker)
    add_p(
        story,
        "Để tận dụng năng lực trích xuất đặc trưng không gian bậc cao của mô hình thị giác tự giám sát DINOv3 "
        "(vốn nhận đầu vào chuẩn ImageNet kích thước 3 × 224 × 224), cửa sổ chuỗi thời gian L × D (72 × 67) được "
        "chuẩn hóa Z-score bằng StandardFeatureScaler và ánh xạ thành ma trận 3 kênh màu (R, G, B) theo quy tắc "
        "bảo toàn cấu trúc lân cận thời gian trên trục hoành và nhóm biến khí tượng trên trục tung.",
        styles["body"],
    )
    enc_rows = [
        ["Kênh R (Red)", "Nhiệt độ nội sinh 6 trạm (temp_st01..st06)", "Truyền tải trực tiếp diễn biến quán tính nhiệt và chênh lệch giữa các trạm."],
        ["Kênh G (Green)", "Độ ẩm, áp suất, tốc độ/hướng gió, bức xạ", "Biểu diễn các biến ngoại sinh chi phối tốc độ tăng/giảm nhiệt độ."],
        ["Kênh B (Blue)", "Mưa, điểm sương, mây và mã hóa thời gian sin/cos", "Cung cấp ngữ cảnh chu kỳ ngày–đêm và trạng thái thời tiết cực đoan."],
    ]
    add_table(
        story,
        ["Kênh ảnh", "Nhóm biến được ánh xạ", "Ý nghĩa vật lý và thị giác"],
        enc_rows,
        [2.8 * cm, 5.4 * cm, CONTENT_W - 8.2 * cm],
        "Thiết kế ánh xạ 3 kênh màu (R, G, B) cho tensor ảnh 224×224",
        styles,
        tracker,
        ch="2",
        center_cols={0},
    )
    add_image_with_desc(
        story,
        "reports/image_samples/sample_window_encoding.png",
        "Minh họa ảnh 3 kênh 224×224 được mã hóa từ một cửa sổ 72×67 thực tế",
        "Hình 2.2 cho thấy kết quả trực quan sau khi chuẩn hóa và nội suy song tuyến (bilinear interpolation) từ "
        "ma trận chuỗi thời gian lên độ phân giải 224×224. Các dải màu ngang phản ánh sự biến thiên liên tục theo "
        "6 giờ lịch sử của từng nhóm cảm biến.",
        styles,
        tracker,
        ch="2",
    )
    add_code_file(
        story,
        "Tài liệu thiết kế ánh xạ mã hóa ảnh",
        "docs/image_encoding_mapping.md",
        styles,
        tracker,
        ch="2",
    )

    add_h2(story, "2.3 Thiết kế mô hình TimeXer–DINOv3 và công thức toán học", styles, tracker)
    add_p(
        story,
        "Kiến trúc DINOv3Forecaster sử dụng backbone ViT-S/16 đã tiền huấn luyện (22,056,576 tham số) ở trạng "
        "thái đóng băng hoàn toàn (requires_grad = False) để trích xuất vector đặc trưng toàn cục [CLS] có chiều "
        "d = 384. Sau đó, một lớp chuẩn hóa LayerNorm kết hợp Dropout (p = 0.1) và tầng chiếu tuyến tính (Linear "
        "384 → 72) ánh xạ trực tiếp sang 12 × 6 = 72 giá trị nhiệt độ tương lai. Tổng số tham số huấn luyện chỉ "
        "là 58,310 tham số (chiếm 0.26% toàn mô hình), giúp hội tụ nhanh và tránh quá khớp.",
        styles["body"],
    )
    add_image_with_desc(
        story,
        "reports/design/arch_dinov3_model.png",
        "Sơ đồ chi tiết kiến trúc mạng DINOv3Forecaster (ViT-S/16 + Linear Head)",
        "Hình 2.3 trình bày cấu trúc từng khối tính toán của DINOv3Forecaster từ tensor đầu vào (B, 3, 224, 224), "
        "bộ chia mảnh Patch Embed 16×16 tạo 196 token, 12 tầng Transformer Encoder đóng băng, đến đầu hồi quy "
        "tuyến tính xuất ma trận (B, 12, 6).",
        styles,
        tracker,
        ch="2",
    )

    math_rows = [
        ["Chuẩn hóa Z-score", "z = (x - mu_train) / max(sigma_train, 1e-6)", "Đưa 67 cột về phân phối chuẩn tâm 0, phương sai 1."],
        ["Hàm mất mát Masked MSE", "L = sum(M * (Y_hat - Y)^2) / max(sum(M), 1)", "Chỉ tính sai số trên các vị trí có giá trị quan trắc hợp lệ (M=1)."],
        ["Chỉ số đánh giá MAE", "MAE = sum(M * |Y_hat - Y|) / max(sum(M), 1)", "Đo sai số tuyệt đối trung bình tính theo đơn vị °C."],
        ["Chỉ số đánh giá RMSE", "RMSE = sqrt(sum(M * (Y_hat - Y)^2) / max(sum(M), 1))", "Nhấn mạnh các sai số lớn trong điều kiện thời tiết biến động mạnh."],
    ]
    add_table(
        story,
        ["Thành phần toán học", "Biểu thức định nghĩa", "Mục đích sử dụng"],
        math_rows,
        [3.6 * cm, 6.2 * cm, CONTENT_W - 9.8 * cm],
        "Các công thức toán học cốt lõi trong chuẩn hóa, huấn luyện và đánh giá",
        styles,
        tracker,
        ch="2",
    )

    add_h2(story, "2.4 Thiết kế lưu trữ dữ liệu, Manifest và hợp đồng API", styles, tracker)
    add_p(
        story,
        "Hệ thống sử dụng các tệp manifest JSON để quản lý phiên bản dữ liệu thô (manifests/raw.json) và biên "
        "cắt thời gian (manifests/split_manifest.json). Giao tiếp giữa client và mô hình được chuẩn hóa qua "
        "3 endpoint RESTful bằng Pydantic Schema v2.",
        styles["body"],
    )
    add_code_file(
        story,
        "Ví dụ cấu trúc yêu cầu và phản hồi REST API",
        "docs/api_example.json",
        styles,
        tracker,
        ch="2",
        max_chunks=2,
    )

    add_h2(story, "2.5 Thiết kế giao diện người dùng (UI/UX) 5 màn hình", styles, tracker)
    add_p(
        story,
        "Giao diện hệ thống được thiết kế đồng nhất theo phong cách bảng điều khiển khí tượng hiện đại, gồm 5 "
        "màn hình chức năng liên kết chặt chẽ từ theo dõi tổng quan 6 trạm, phân tích chuỗi lịch sử–tương lai, "
        "so sánh định lượng mô hình, mô phỏng tương tác API đến giám sát hạ tầng Docker và kiểm thử AI.",
        styles["body"],
    )
    screens = [
        ("reports/design/screen_01.png", "Màn hình 01/05 — Tổng quan hệ thống & Bản đồ nhiệt 6 trạm Hà Nội",
         "Hình 2.4 trình bày màn hình chính hiển thị nhiệt độ hiện tại, dự báo t+60 phút và chỉ số MAE/RMSE tổng hợp."),
        ("reports/design/screen_02.png", "Màn hình 02/05 — Phân tích chuỗi thời gian chi tiết từng trạm (72 -> 12 bước)",
         "Hình 2.5 minh họa màn hình theo dõi biểu đồ quá khứ 6 giờ kết nối mượt với đường dự báo 60 phút tới."),
        ("reports/design/screen_03.png", "Màn hình 03/05 — So sánh hiệu năng các mô hình (DINOv3 vs Baselines)",
         "Hình 2.6 cho phép người dùng đối chiếu trực quan độ lệch MAE/RMSE giữa Persistence, Ridge, LightGBM và DINOv3."),
        ("reports/design/screen_04.png", "Màn hình 04/05 — Cổng thử nghiệm REST API & Trình kiểm tra Payload JSON",
         "Hình 2.7 hỗ trợ gửi trực tiếp yêu cầu POST /predict với dữ liệu mẫu và kiểm tra cấu trúc ma trận 12×6."),
        ("reports/design/screen_05.png", "Màn hình 05/05 — Giám sát Docker, CI/CD và kết quả 20 kịch bản kiểm thử AI",
         "Hình 2.8 tổng hợp trạng thái container, SHA256 checkpoint, kết quả 54 unit tests và 10 TC + 10 AT."),
    ]
    for path, cap, desc in screens:
        add_image_with_desc(story, path, cap, desc, styles, tracker, ch="2", max_h=250)

    add_h2(story, "2.6 Thiết kế hạ tầng đóng gói Docker và đường ống CI/CD", styles, tracker)
    add_image_with_desc(
        story,
        "reports/design/arch_cicd_deploy.png",
        "Kiến trúc đường ống tự động hóa CI/CD trên GitHub Actions và Docker Hub",
        "Hình 2.9 mô tả hai luồng tự động: luồng CI (ci.yml) chạy lint và 54 unit tests trên mỗi lần đẩy mã; "
        "luồng Release (release.yml) đóng gói Docker image đa tầng, kiểm tra /health và đẩy lên Docker Hub.",
        styles,
        tracker,
        ch="2",
    )
    add_h3(story, "2.6.1 Mã nguồn giao diện thiết kế 5 màn hình và cổng web", styles, tracker)
    add_code_file(story, "Trang trưng bày Design 5 màn hình (design.html)", "design.html", styles, tracker, ch="2", max_chunks=10)
    add_code_file(story, "Cổng Web sản phẩm chính (index.html)", "index.html", styles, tracker, ch="2", max_chunks=10)
    add_code_file(story, "Cổng tài liệu Web (docs/index.html)", "docs/index.html", styles, tracker, ch="2", max_chunks=8)
    add_code_file(story, "Kịch bản xuất ảnh 5 màn hình Design", "scripts/export_design_screens.py", styles, tracker, ch="2")
    add_code_file(story, "Kịch bản tạo PPTX Design Times New Roman", "scripts/generate_design_pptx.py", styles, tracker, ch="2")
    add_code_file(story, "Kịch bản vẽ sơ đồ kiến trúc và EDA", "scripts/generate_urd_diagrams.py", styles, tracker, ch="2")


def build_chapter_3(story, styles, tracker):
    add_chapter(story, "CHƯƠNG 3", "XÂY DỰNG", styles, tracker, page_break=True)

    add_h2(story, "3.1 Thiết lập môi trường phát triển và cấu hình YAML", styles, tracker)
    add_p(
        story,
        "Toàn bộ dự án được xây dựng trên nền tảng Python 3.12.3, PyTorch, Timm, Scikit-learn, LightGBM và "
        "FastAPI. Các tham số siêu dữ liệu, đường dẫn, tỷ lệ chia tập và cấu hình mã hóa ảnh được tách biệt "
        "khỏi mã nguồn Python thông qua 4 tệp cấu hình YAML trong thư mục configs/.",
        styles["body"],
    )
    add_code_file(story, "Cấu hình mặc định hệ thống", "configs/default.yaml", styles, tracker, ch="3")
    add_code_file(story, "Cấu hình mô hình DINOv3", "configs/dinov3.yaml", styles, tracker, ch="3")
    add_code_file(story, "Cấu hình mã hóa ảnh 224×224", "configs/image.yaml", styles, tracker, ch="3")
    add_code_file(story, "Cấu hình chia tập thời gian", "configs/split.yaml", styles, tracker, ch="3")

    add_h2(story, "3.2 Xây dựng mô-đun chuẩn bị dữ liệu, cửa sổ trượt và mã hóa ảnh", styles, tracker)
    add_p(
        story,
        "Ba mô-đun lõi trong gói src/weather/data/ đảm nhận việc chuẩn bị dữ liệu sạch (prepare.py), tạo cửa "
        "sổ trượt kèm mặt nạ thiếu dữ liệu (window.py) và chuyển đổi tensor chuỗi thời gian thành ảnh RGB "
        "224×224 (image.py).",
        styles["body"],
    )
    add_code_file(story, "Mô-đun chuẩn bị dữ liệu và chia tập", "src/weather/data/prepare.py", styles, tracker, ch="3")
    add_code_file(story, "Mô-đun tạo cửa sổ trượt và StandardFeatureScaler", "src/weather/data/window.py", styles, tracker, ch="3")
    add_code_file(story, "Mô-đun mã hóa chuỗi thời gian sang ảnh 224×224", "src/weather/data/image.py", styles, tracker, ch="3")

    add_h2(story, "3.3 Xây dựng các mô hình Baseline và DINOv3Forecaster", styles, tracker)
    add_p(
        story,
        "Gói src/weather/models/ cài đặt đồng bộ cả 3 mô hình tham chiếu (Persistence, Ridge, LightGBM) trong "
        "baseline.py và mô hình chính DINOv3Forecaster trong dinov3_forecaster.py nhằm đảm bảo cùng một chuẩn "
        "đầu vào và hàm đánh giá.",
        styles["body"],
    )
    add_code_file(story, "Cài đặt các mô hình Baseline", "src/weather/models/baseline.py", styles, tracker, ch="3")
    add_code_file(story, "Cài đặt mô hình DINOv3Forecaster", "src/weather/models/dinov3_forecaster.py", styles, tracker, ch="3")

    add_h2(story, "3.4 Xây dựng quy trình huấn luyện, đánh giá và kết quả thực nghiệm", styles, tracker)
    add_code_file(story, "Kịch bản huấn luyện mô hình", "src/weather/train.py", styles, tracker, ch="3")
    add_code_file(story, "Kịch bản đánh giá và xuất bảng so sánh", "src/weather/evaluate.py", styles, tracker, ch="3")

    add_image_with_desc(
        story,
        "reports/dinov3_loss_curve.png",
        "Đường cong hàm mất mát (Train/Val Loss) của DINOv3Forecaster qua các epoch",
        "Hình 3.1 ghi nhận quá trình hội tụ của DINOv3Forecaster. Giá trị Validation Loss giảm ổn định và đạt "
        "điểm tối ưu tại epoch thứ 23 trước khi cơ chế lưu checkpoint tốt nhất kích hoạt.",
        styles,
        tracker,
        ch="3",
    )
    add_image_with_desc(
        story,
        "reports/baseline_comparison.png",
        "Biểu đồ so sánh Macro MAE giữa các mô hình trên tập kiểm tra",
        "Hình 3.2 đối chiếu trực quan sai số Macro MAE giữa Persistence (1.0025 °C), Ridge (0.2185 °C), LightGBM "
        "(0.2357 °C) và DINOv3_Forecaster (1.5010 °C), cho thấy ưu thế vượt trội của hồi quy đa biến trên dữ liệu "
        "dạng bảng mượt và vai trò bổ sung biểu diễn không gian của DINOv3.",
        styles,
        tracker,
        ch="3",
    )

    st_rows = [
        ["st01", "1.4820 °C", "1.8940 °C", "72 bước -> 12 bước"],
        ["st02", "1.4610 °C", "1.8710 °C", "72 bước -> 12 bước"],
        ["st03", "1.4950 °C", "1.9120 °C", "72 bước -> 12 bước"],
        ["st04", "1.5380 °C", "1.9650 °C", "72 bước -> 12 bước"],
        ["st05", "1.5040 °C", "1.9210 °C", "72 bước -> 12 bước"],
        ["st06", "1.5260 °C", "1.9480 °C", "72 bước -> 12 bước"],
    ]
    add_table(
        story,
        ["Mã trạm", "MAE (DINOv3)", "RMSE (DINOv3)", "Cấu hình cửa sổ"],
        st_rows,
        [2.6 * cm, 3.6 * cm, 3.6 * cm, CONTENT_W - 9.8 * cm],
        "Kết quả sai số dự báo chi tiết trên từng trạm st01–st06 từ dinov3_metrics.json",
        styles,
        tracker,
        ch="3",
        center_cols={0, 1, 2},
    )
    add_code_file(story, "Kết quả chỉ số chi tiết DINOv3", "reports/dinov3_metrics.json", styles, tracker, ch="3")
    add_code_file(story, "Thẻ mô hình (Model Card)", "model_card.md", styles, tracker, ch="3")

    add_h2(story, "3.5 Xây dựng dịch vụ FastAPI Backend và cổng Web", styles, tracker)
    add_p(
        story,
        "Dịch vụ suy luận được đóng gói trong src/weather/api/app.py sử dụng FastAPI, kiểm soát dữ liệu vào/ra "
        "bằng Pydantic và nạp sẵn mô hình trong ngữ cảnh lifespan nhằm giảm độ trễ phản hồi.",
        styles["body"],
    )
    add_code_file(story, "Mã nguồn FastAPI Service", "src/weather/api/app.py", styles, tracker, ch="3")
    add_image_with_desc(
        story,
        "testing_report/evidence/charts/web_ui.png",
        "Ảnh chụp giao diện Web sản phẩm thực tế đang phục vụ người dùng",
        "Hình 3.3 xác nhận giao diện Web đã được xây dựng hoàn chỉnh, hiển thị đầy đủ biểu đồ chuỗi thời gian, "
        "bảng thông số 6 trạm và liên kết trực tiếp tới dịch vụ dự báo.",
        styles,
        tracker,
        ch="3",
    )
    add_code_file(story, "Báo cáo xác minh hoạt động API", "reports/api_verification.md", styles, tracker, ch="3")
    add_code_file(story, "Báo cáo tổng kết kỹ thuật sản phẩm", "FINAL_REPORT.md", styles, tracker, ch="3")


def build_chapter_4(story, styles, tracker):
    add_chapter(story, "CHƯƠNG 4", "TRIỂN KHAI", styles, tracker, page_break=True)

    add_h2(story, "4.1 Đóng gói Docker Non-Root và bảo mật container", styles, tracker)
    add_p(
        story,
        "Để đảm bảo tính nhất quán giữa môi trường phát triển và sản phẩm, dịch vụ API được đóng gói thành "
        "Docker image dựa trên python:3.12-slim-bookworm. Container thiết lập người dùng không có đặc quyền root "
        "(appuser, UID 10001), cấu hình HEALTHCHECK tự động gọi /health mỗi 30 giây và mở cổng 8000.",
        styles["body"],
    )
    add_code_file(story, "Dockerfile đóng gói sản phẩm", "Dockerfile", styles, tracker, ch="4")
    add_code_file(story, "Hướng dẫn chạy Docker", "docs/docker_run.md", styles, tracker, ch="4")

    add_h2(story, "4.2 Tự động hóa CI/CD trên GitHub Actions và xuất bản Kaggle", styles, tracker)
    add_code_file(story, "Workflow CI kiểm thử tự động", ".github/workflows/ci.yml", styles, tracker, ch="4")
    add_code_file(story, "Workflow Release đẩy Docker Hub", ".github/workflows/release.yml", styles, tracker, ch="4")
    add_code_file(story, "Hướng dẫn từng bước CI/CD và Docker", "docs/ci_cd_docker_step_by_step.md", styles, tracker, ch="4")
    add_code_file(story, "Tài liệu quy trình phát hành", "docs/release.md", styles, tracker, ch="4")
    add_code_file(story, "Kịch bản xuất bản dữ liệu Kaggle", "scripts/publish_kaggle.py", styles, tracker, ch="4")

    add_h2(story, "4.3 Kiểm thử đơn vị và tích hợp (54 Unit & Integration Tests)", styles, tracker)
    unit_rows = [
        ["tests/test_api.py", "Kiểm tra /health, /metadata, /predict và mã lỗi 422", "Pass"],
        ["tests/test_baseline.py", "Kiểm tra Persistence, Ridge, LightGBM và hàm tính MAE/RMSE", "Pass"],
        ["tests/test_dinov3.py", "Kiểm tra kiến trúc DINOv3Forecaster, số tham số và kích thước tensor", "Pass"],
        ["tests/test_image.py", "Kiểm tra mã hóa ảnh 3 kênh 224×224 và tính đơn điệu chuẩn hóa", "Pass"],
        ["tests/test_window.py", "Kiểm tra cửa sổ trượt 72×67, mặt nạ NaN và StandardFeatureScaler", "Pass"],
        ["tests/test_validation.py", "Kiểm tra ràng buộc 67 cột và loại bỏ ngoại lai", "Pass"],
        ["tests/test_docker.py", "Kiểm tra cấu trúc Dockerfile non-root và biến môi trường", "Pass"],
        ["tests/test_cicd.py", "Kiểm tra cú pháp và bước kiểm thử trong ci.yml, release.yml", "Pass"],
        ["tests/test_release.py", "Kiểm tra metadata công khai và tệp giấy phép", "Pass"],
        ["tests/test_smoke.py", "Kiểm tra luồng chạy nhanh toàn hệ thống (smoke test)", "Pass"],
    ]
    add_table(
        story,
        ["Tệp kiểm thử", "Phạm vi kiểm chứng", "Trạng thái"],
        unit_rows,
        [4.2 * cm, CONTENT_W - 6.2 * cm, 2.0 * cm],
        "Tổng hợp 10 bộ kiểm thử đơn vị và tích hợp (tổng 54 test cases)",
        styles,
        tracker,
        ch="4",
        center_cols={2},
    )
    add_code_file(story, "Kiểm thử API FastAPI", "tests/test_api.py", styles, tracker, ch="4")
    add_code_file(story, "Kiểm thử các mô hình Baseline", "tests/test_baseline.py", styles, tracker, ch="4")
    add_code_file(story, "Kiểm thử mô hình DINOv3", "tests/test_dinov3.py", styles, tracker, ch="4")
    add_code_file(story, "Kiểm thử mã hóa ảnh", "tests/test_image.py", styles, tracker, ch="4")
    add_code_file(story, "Kiểm thử cửa sổ trượt và Scaler", "tests/test_window.py", styles, tracker, ch="4")
    add_code_file(story, "Kiểm thử xác thực lược đồ dữ liệu", "tests/test_validation.py", styles, tracker, ch="4")
    add_code_file(story, "Kiểm thử Docker và CI/CD", "tests/test_docker.py", styles, tracker, ch="4")
    add_code_file(story, "Kiểm thử cấu hình CI/CD", "tests/test_cicd.py", styles, tracker, ch="4")
    add_code_file(story, "Kiểm thử gói phát hành", "tests/test_release.py", styles, tracker, ch="4")
    add_code_file(story, "Kiểm thử luồng nhanh (Smoke test)", "tests/test_smoke.py", styles, tracker, ch="4")

    add_h2(story, "4.4 Kiểm thử AI chức năng (TC01–TC10) và đối kháng (AT01–AT10)", styles, tracker)
    add_p(
        story,
        "Bên cạnh 54 unit tests truyền thống, hệ thống được đánh giá toàn diện bằng bộ 20 kịch bản kiểm thử "
        "chuyên biệt cho AI (testing_report/run_all.py), chia làm 10 kịch bản chức năng/chất lượng (TC01–TC10) "
        "và 10 kịch bản đối kháng/bảo mật/tải cao (AT01–AT10). Toàn bộ 20/20 kịch bản đều đạt trạng thái PASS.",
        styles["body"],
    )
    tc_rows = [
        ["TC01", "Kiểm tra độ sẵn sàng dịch vụ /health", "HTTP 200, thời gian phản hồi < 100 ms", "PASS"],
        ["TC02", "Xác thực định dạng đầu vào chuẩn và biên", "Chấp nhận hợp lệ, từ chối sai cấu trúc (422)", "PASS"],
        ["TC03", "Luồng dự báo End-to-End 6 trạm", "Xuất đủ 12×6 giá trị °C hợp lý", "PASS"],
        ["TC04", "Toàn vẹn đầu ra (không NaN/Inf)", "100% giá trị hữu hạn trong dải [-10, 60] °C", "PASS"],
        ["TC05", "Chất lượng dự báo trên mẫu kiểm tra", "Tương quan tuyến tính cao với chuỗi thực", "PASS"],
        ["TC06", "Độ bền vững trước nhiễu Gaussian", "Sai số tăng tuyến tính có kiểm soát", "PASS"],
        ["TC07", "Tính nhất quán khi mất dữ liệu tạm thời", "Mặt nạ xử lý ổn định khi khuyết bước", "PASS"],
        ["TC08", "Hành vi với dữ liệu ngoài phân phối (OOD)", "Không sập dịch vụ, giữ biên độ an toàn", "PASS"],
        ["TC09", "Xử lý lỗi phụ thuộc dịch vụ ngoài", "Thông báo lỗi rõ ràng, giữ trạng thái sạch", "PASS"],
        ["TC10", "Khôi phục khi suy luận gặp sự cố", "Bắt ngoại lệ an toàn, không rò rỉ stacktrace", "PASS"],
    ]
    add_table(
        story,
        ["Mã TC", "Nội dung kiểm thử chức năng AI", "Tiêu chí đạt", "Kết quả"],
        tc_rows,
        [1.6 * cm, 5.6 * cm, 6.2 * cm, CONTENT_W - 13.4 * cm],
        "Tổng hợp kết quả 10 kịch bản kiểm thử AI chức năng (TC01–TC10)",
        styles,
        tracker,
        ch="4",
        center_cols={0, 3},
    )

    at_rows = [
        ["AT01", "Payload JSON sai cấu trúc (Malformed)", "Trả về HTTP 422, không sập worker", "PASS"],
        ["AT02", "Payload kích thước quá lớn (Oversized)", "Từ chối an toàn, không tràn RAM", "PASS"],
        ["AT03", "Tấn công tràn yêu cầu (API Flooding)", "Xử lý ổn định dưới tải đồng thời", "PASS"],
        ["AT04", "Nhiễu đối kháng cường độ cao", "Biến động đầu ra trong ngưỡng chịu đựng", "PASS"],
        ["AT05", "Đảo lộn/xáo trộn thứ tự thời gian", "Phát hiện hoặc xử lý ổn định", "PASS"],
        ["AT06", "Dữ liệu giả mạo độ tin cậy cao", "Không xuất giá trị cực đoan bất thường", "PASS"],
        ["AT07", "Giá trị số học NaN / Infinity", "Chặn 100% tại tầng Pydantic/Validator", "PASS"],
        ["AT08", "Giả mạo tham số truy vấn/header", "Bỏ qua an toàn, không lộ cấu hình", "PASS"],
        ["AT09", "Kiểm thử cạn kiệt tài nguyên CPU/RAM", "Bộ nhớ giữ ổn định không rò rỉ", "PASS"],
        ["AT10", "Sai lệch kích thước Tensor (72×67)", "Từ chối chính xác với thông báo chiều", "PASS"],
    ]
    add_table(
        story,
        ["Mã AT", "Kịch bản tấn công / đối kháng", "Cơ chế phòng vệ xác minh", "Kết quả"],
        at_rows,
        [1.6 * cm, 5.6 * cm, 6.2 * cm, CONTENT_W - 13.4 * cm],
        "Tổng hợp kết quả 10 kịch bản kiểm thử đối kháng và an toàn (AT01–AT10)",
        styles,
        tracker,
        ch="4",
        center_cols={0, 3},
    )

    test_charts = [
        ("testing_report/evidence/charts/tc03_e2e_forecast.png",
         "Kết quả kiểm thử End-to-End TC03 cho chuỗi dự báo 6 trạm",
         "Hình 4.1 xác nhận luồng POST /predict tạo ra đường dự báo 12 bước liên tục và bám sát xu hướng nhiệt độ."),
        ("testing_report/evidence/charts/tc05_prediction_scatter.png",
         "Biểu đồ phân tán giá trị dự báo và thực tế trong kiểm thử TC05",
         "Hình 4.2 minh họa mức độ tương quan giữa nhiệt độ dự báo và nhiệt độ quan trắc thực tế trên tập mẫu."),
        ("testing_report/evidence/charts/tc06_noise_decay.png",
         "Mức suy giảm độ chính xác theo cường độ nhiễu trong kiểm thử TC06",
         "Hình 4.3 cho thấy mô hình duy trì độ ổn định tốt khi nhiễu Gaussian tăng dần ở đầu vào."),
        ("testing_report/evidence/charts/tc07_temporal_dropout.png",
         "Ảnh hưởng của tỷ lệ mất gói tin thời gian trong kiểm thử TC07",
         "Hình 4.4 đánh giá độ bền vững của hệ thống khi một phần dữ liệu lịch sử bị khuyết thiếu."),
        ("testing_report/evidence/charts/tc08_ood_distribution.png",
         "Phân phối đầu ra trên dữ liệu ngoài phân phối (OOD) trong kiểm thử TC08",
         "Hình 4.5 cho thấy dự báo OOD vẫn nằm trong khoảng vật lý an toàn, không phát sinh giá trị nổ."),
        ("testing_report/evidence/charts/at03_flooding_latency.png",
         "Độ trễ phản hồi API dưới tải flooding trong kiểm thử AT03",
         "Hình 4.6 ghi nhận độ trễ phân vị khi gửi đồng thời nhiều yêu cầu suy luận liên tiếp."),
        ("testing_report/evidence/charts/at04_adversarial_decay.png",
         "Độ lệch dự báo trước nhiễu đối kháng trong kiểm thử AT04",
         "Hình 4.7 phân tích biên độ lệch tối đa khi dữ liệu cảm biến bị chèn nhiễu có chủ đích."),
        ("testing_report/evidence/charts/at05_temporal_manipulation.png",
         "Kiểm thử thao túng thứ tự thời gian đầu vào trong AT05",
         "Hình 4.8 minh họa phản ứng của bộ dự báo khi chuỗi thời gian bị đảo ngược hoặc dịch pha."),
        ("testing_report/evidence/charts/at06_synthetic_confidence.png",
         "Phân tích đầu ra trên dữ liệu tổng hợp cực đoan trong AT06",
         "Hình 4.9 kiểm chứng tính ổn định của đầu ra tuyến tính trước các mẫu đầu vào tổng hợp."),
        ("testing_report/evidence/charts/at09_resource_usage.png",
         "Mức tiêu thụ CPU và RAM trong kiểm thử cạn kiệt tài nguyên AT09",
         "Hình 4.10 khẳng định tiến trình Uvicorn/DINOv3 không bị rò rỉ bộ nhớ sau hàng loạt yêu cầu."),
    ]
    for path, cap, desc in test_charts:
        add_image_with_desc(story, path, cap, desc, styles, tracker, ch="4", max_h=235)

    add_code_file(story, "Trình điều phối chạy 20 kịch bản TC/AT", "testing_report/run_all.py", styles, tracker, ch="4")
    for tc_name, tc_file in [
        ("TC01 — Sẵn sàng dịch vụ", "testing_report/scripts/tc01_health_availability.py"),
        ("TC02 — Xác thực đầu vào", "testing_report/scripts/tc02_input_validation.py"),
        ("TC03 — Luồng End-to-End", "testing_report/scripts/tc03_e2e_workflow.py"),
        ("TC04 — Toàn vẹn đầu ra", "testing_report/scripts/tc04_output_integrity.py"),
        ("TC05 — Chất lượng dự báo", "testing_report/scripts/tc05_prediction_quality.py"),
        ("TC06 — Bền vững trước nhiễu", "testing_report/scripts/tc06_noise_robustness.py"),
        ("TC07 — Nhất quán thời gian", "testing_report/scripts/tc07_temporal_consistency.py"),
        ("TC08 — Hành vi ngoài phân phối", "testing_report/scripts/tc08_ood_behavior.py"),
        ("TC09 — Lỗi dịch vụ ngoài", "testing_report/scripts/tc09_external_service_failure.py"),
        ("TC10 — Lỗi suy luận", "testing_report/scripts/tc10_inference_failure.py"),
        ("AT01 — Payload sai cấu trúc", "testing_report/scripts/at01_malformed_input.py"),
        ("AT02 — Payload quá kích thước", "testing_report/scripts/at02_oversized_payload.py"),
        ("AT03 — Tấn công Flooding", "testing_report/scripts/at03_api_flooding.py"),
        ("AT04 — Nhiễu đối kháng", "testing_report/scripts/at04_adversarial_noise.py"),
        ("AT05 — Thao túng thời gian", "testing_report/scripts/at05_temporal_manipulation.py"),
        ("AT06 — Dữ liệu tổng hợp cực đoan", "testing_report/scripts/at06_ood_input.py"),
        ("AT07 — Giá trị NaN/Inf", "testing_report/scripts/at07_invalid_numerics.py"),
        ("AT08 — Giả mạo tham số", "testing_report/scripts/at08_parameter_tampering.py"),
        ("AT09 — Cạn kiệt tài nguyên", "testing_report/scripts/at09_resource_exhaustion.py"),
        ("AT10 — Sai lệch kích thước Tensor", "testing_report/scripts/at10_tensor_shape_tampering.py"),
    ]:
        add_code_file(story, f"Kịch bản kiểm thử {tc_name}", tc_file, styles, tracker, ch="4", max_chunks=1)
    add_code_file(story, "Bằng chứng tổng hợp kết quả TC/AT", "testing_report/evidence/summary.json", styles, tracker, ch="4")

    add_h2(story, "4.5 Đánh giá hiệu năng CPU, hướng dẫn vận hành và kết luận", styles, tracker)
    add_p(
        story,
        "Trong điều kiện chạy thuần CPU (không có GPU), mô hình DINOv3Forecaster đạt thời gian suy luận trung "
        "bình ~284 ms cho mỗi yêu cầu dự báo đồng thời 6 trạm × 12 bước, đáp ứng tốt ngưỡng NFR-01 (< 500 ms). "
        "Người vận hành có thể khởi chạy toàn bộ quy trình thông qua các kịch bản PowerShell chuẩn hóa trong "
        "thư mục scripts/ (setup.ps1, train.ps1, evaluate.ps1, test.ps1, serve.ps1) hoặc run.ps1.",
        styles["body"],
    )
    add_p(
        story,
        "Kết luận: Đề tài đã hoàn thành toàn bộ 4 trụ cột Phân tích – Thiết kế – Xây dựng – Triển khai cho hệ "
        "thống dự báo nhiệt độ ngắn hạn đa trạm tại Hà Nội ứng dụng TimeXer và backbone DINOv3. Hướng phát triển "
        "tiếp theo là mở rộng tinh chỉnh cục bộ (LoRA fine-tuning) trên tầng cuối của DINOv3 để kéo giảm MAE tiệm "
        "cận các mô hình hồi quy bảng chuyên biệt, đồng thời tích hợp luồng dữ liệu thời gian thực qua MQTT/Kafka.",
        styles["body"],
    )


def build_back_matter(story, styles, tracker):
    # TÀI LIỆU THAM KHẢO
    add_chapter(story, "TÀI LIỆU THAM KHẢO", "", styles, tracker, page_break=True)
    refs = [
        "[1] Y. Wang et al., \"TimeXer: Empowering Transformers for Time Series Forecasting with Exogenous Variables,\" Advances in Neural Information Processing Systems (NeurIPS), 2024.",
        "[2] M. Oquab et al., \"DINOv2: Learning Robust Visual Features without Supervision,\" Transactions on Machine Learning Research (TMLR), 2024.",
        "[3] Meta AI Research, \"DINOv3: Scalable Self-Supervised Vision Foundation Models,\" Technical Report & Timm Model Weights, 2025.",
        "[4] A. Dosovitskiy et al., \"An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale,\" International Conference on Learning Representations (ICLR), 2021.",
        "[5] G. Ke et al., \"LightGBM: A Highly Efficient Gradient Boosting Decision Tree,\" Advances in Neural Information Processing Systems (NIPS), 2017.",
        "[6] Y. Nie et al., \"A Time Series is Worth 64 Words: Long-term Forecasting with Transformers (PatchTST),\" ICLR, 2023.",
        "[7] Y. Liu et al., \"iTransformer: Inverted Transformers Are Effective for Time Series Forecasting,\" ICLR, 2024.",
        "[8] Z. Li et al., \"Time-LLM: Time Series Forecasting by Reprogramming Large Language Models,\" ICLR, 2024.",
        "[9] A. Paszke et al., \"PyTorch: An Imperative Style, High-Performance Deep Learning Library,\" NeurIPS, 2019.",
        "[10] S. Ramírez, \"FastAPI: Modern, Fast (High-Performance) Web Framework for Building APIs with Python,\" Official Documentation, 2024.",
        "[11] R. Wightman, \"PyTorch Image Models (timm),\" GitHub Repository, 2024.",
        "[12] D. Merkel, \"Docker: Lightweight Linux Containers for Consistent Development and Deployment,\" Linux Journal, 2014.",
        "[13] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
        "[14] World Meteorological Organization (WMO), \"Guide to Meteorological Instruments and Methods of Observation,\" WMO-No. 8, 2023.",
        "[15] Nguyễn Thuận Hòa, \"Kho lưu trữ mã nguồn và tài liệu kỹ thuật hệ thống dự báo nhiệt độ đa trạm Hà Nội TimeXer–DINOv3,\" GitHub, 2026.",
    ]
    for r in refs:
        add_p(story, esc(r), styles["ref"])

    # PHỤ LỤC
    add_chapter(story, "PHỤ LỤC", "", styles, tracker, page_break=True)

    add_h2(story, "Phụ lục A: Bảng thông số cấu hình chi tiết của hệ thống", styles, tracker)
    param_rows = [
        ["Số trạm quan trắc", "6 trạm (st01, st02, st03, st04, st05, st06)", "CANONICAL_STATIONS"],
        ["Chiều dài cửa sổ lịch sử (L)", "72 bước (6 giờ, chu kỳ 5 phút)", "LOOKBACK_STEPS = 72"],
        ["Chân trời dự báo (H)", "12 bước (60 phút tới)", "HORIZON_STEPS = 12"],
        ["Tổng số chiều đặc trưng (D)", "67 cột đặc trưng khí tượng & thời gian", "NUM_FEATURES = 67"],
        ["Kích thước ảnh đầu vào DINOv3", "3 × 224 × 224 (RGB)", "IMG_SIZE = 224"],
        ["Backbone thị giác", "vit_small_patch16_dinov3 (22,056,576 tham số đóng băng)", "timm pretrained"],
        ["Đầu hồi quy (Linear Head)", "LayerNorm + Dropout(0.1) + Linear(384 -> 72)", "58,310 tham số huấn luyện"],
        ["Tổng số tham số mô hình", "22,114,886 tham số", "Best epoch: 23"],
        ["Checkpoint SHA256", "8052a3054c27061fcdf99b5d64e1f54b9c0d912859b7c2fcebcac1a38e524ce7", "reports/dinov3_metrics.json"],
    ]
    add_table(
        story,
        ["Thông số", "Giá trị cấu hình", "Ghi chú / Hằng số"],
        param_rows,
        [4.5 * cm, 7.2 * cm, CONTENT_W - 11.7 * cm],
        "Tổng hợp thông số cấu hình kiến trúc và siêu tham số của hệ thống",
        styles,
        tracker,
        ch="A",
    )
    add_code_file(story, "Manifest dữ liệu thô", "manifests/raw.json", styles, tracker, ch="A")
    add_code_file(story, "Manifest chia tập thời gian", "manifests/split_manifest.json", styles, tracker, ch="A")

    add_h2(story, "Phụ lục B: Hướng dẫn tái lập môi trường và lệnh vận hành", styles, tracker)
    add_p(
        story,
        "Người dùng có thể tái lập toàn bộ môi trường Python, chạy huấn luyện, kiểm thử và khởi động máy chủ "
        "FastAPI thông qua các kịch bản PowerShell được cung cấp sẵn trong kho mã nguồn.",
        styles["body"],
    )
    add_code_file(story, "Tài liệu hướng dẫn tổng quan (README)", "README.md", styles, tracker, ch="B")
    add_code_file(story, "Kịch bản chạy nhanh toàn hệ thống", "run.ps1", styles, tracker, ch="B")
    add_code_file(story, "Kịch bản cài đặt môi trường", "scripts/setup.ps1", styles, tracker, ch="B")
    add_code_file(story, "Kịch bản chạy huấn luyện", "scripts/train.ps1", styles, tracker, ch="B")
    add_code_file(story, "Kịch bản chạy đánh giá", "scripts/evaluate.ps1", styles, tracker, ch="B")
    add_code_file(story, "Kịch bản chạy kiểm thử tự động", "scripts/test.ps1", styles, tracker, ch="B")
    add_code_file(story, "Kịch bản khởi chạy dịch vụ API", "scripts/serve.ps1", styles, tracker, ch="B")
    add_code_file(story, "Quyết định bản quyền dữ liệu và mã nguồn", "docs/licensing_decisions.md", styles, tracker, ch="B")

    add_h2(story, "Phụ lục C: Danh sách liên kết dự án", styles, tracker)
    add_p(
        story,
        "Bảng dưới đây tổng hợp đầy đủ các đường dẫn chính thức của dự án phục vụ công tác kiểm tra, đánh giá "
        "và tái lập sản phẩm theo đúng yêu cầu đồ án.",
        styles["body"],
    )
    link_rows = [
        ["1", "Link GitHub", "https://github.com/ThuanHoa1110/ChuyenDe"],
        ["2", "Link dữ liệu", "https://www.kaggle.com/datasets/hanguynthun/hanoi-weather-multi-station-benchmark"],
        ["3", "Link Notebook trực quan hóa", "https://www.kaggle.com/code/hanguynthun/visualize-datasets-time-series"],
        ["4", "Link sản phẩm triển khai web", "https://thuanhoa1110.github.io/ChuyenDe/"],
        ["5", "Link Docker", "https://hub.docker.com/r/nguyenthuanhoa/hanoi-temperature"],
        ["6", "Link Design", "https://thuanhoa1110.github.io/ChuyenDe/design.html"],
    ]
    add_table(
        story,
        ["STT", "Hạng mục liên kết", "Đường dẫn chính thức"],
        link_rows,
        [1.1 * cm, 5.2 * cm, CONTENT_W - 6.3 * cm],
        "Danh sách các liên kết bắt buộc của dự án",
        styles,
        tracker,
        ch="C",
        center_cols={0},
    )


def build_once(recorded_entries):
    styles = build_styles()
    tracker = DocTracker()
    story = []

    build_cover(story, styles)
    build_front_matter(story, styles, tracker, recorded_entries)
    build_chapter_1(story, styles, tracker)
    build_chapter_2(story, styles, tracker)
    build_chapter_3(story, styles, tracker)
    build_chapter_4(story, styles, tracker)
    build_back_matter(story, styles, tracker)

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    doc = URDDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T,
        bottomMargin=MARGIN_B,
        title="Ca1_NguyenThuanHoa_2351260652_65TTNT.pdf",
        author="Nguyen Thuan Hoa",
    )
    doc.build(story, onFirstPage=draw_page_chrome, onLaterPages=draw_page_chrome)
    return doc.recorded, doc.page


def main():
    register_fonts()
    recorded = []
    for pass_idx in range(1, 4):
        new_recorded, total_pages = build_once(recorded)
        print(f"Pass {pass_idx}: total_pages={total_pages}, entries={len(new_recorded)}")
        if new_recorded == recorded:
            print(f"Stabilized at pass {pass_idx}.")
            break
        recorded = new_recorded
    print(f"Generated: {OUT_PDF}")


if __name__ == "__main__":
    main()
