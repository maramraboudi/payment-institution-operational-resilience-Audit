"""Render the P4.2 Markdown report as a paginated A4 PDF with a generated contents page."""

from __future__ import annotations

import html
import os
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    Image as ReportImage,
    LongTable,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.graphics.shapes import Drawing, Line, Rect, String


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "deliverables" / "P4.2" / "main-report.md"
OUTPUT = ROOT / "deliverables" / "P4.2" / "P4.2-final-report-draft.pdf"
NAVY = colors.HexColor("#172b4d")
TEAL = colors.HexColor("#167d8d")
CORAL = colors.HexColor("#c65a43")
PALE = colors.HexColor("#edf2f6")
MUTED = colors.HexColor("#52657a")
FIGURES = ROOT / "deliverables" / "P4.2" / "figures"
FIGURE_FILES = {
    "assessment": "p42-assessment-model.png",
    "dependencies": "p42-function-dependencies.png",
    "lifecycle": "p42-third-party-lifecycle.png",
    "roadmap": "p42-roadmap-gantt.png",
    "lab": "p42-lab-architecture.png",
    "control-center-home": "control-center-homepage-upstream-baseline.png",
    "control-center-payments": "control-center-payments-upstream-baseline.png",
    "control-center-payment-detail": "control-center-payment-detail-upstream-baseline.png",
}
FIGURE_CAPTIONS = {
    "assessment": "P4.2 assessment method and evidence boundary",
    "dependencies": "Illustrative critical-function dependency view",
    "lifecycle": "ICT third-party service lifecycle",
    "roadmap": "Proposed 12-month resilience delivery roadmap",
    "lab": "Synthetic technical lab architecture and boundaries",
    "control-center-home": "Upstream Control Center homepage visual-test baseline; not a MedPay interface",
    "control-center-payments": "Upstream Control Center payment-operations visual-test baseline; synthetic test record",
    "control-center-payment-detail": "Upstream Control Center payment-detail visual-test baseline; synthetic test record",
}
PDF_PUNCTUATION = str.maketrans({
    "–": "-",
    "—": "-",
    "·": "|",
    "≥": ">=",
    "≤": "<=",
    "’": "'",
    "“": '"',
    "”": '"',
})


def slugify(text: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", text.lower())).strip("-")


def inline_markup(text: str) -> str:
    text = text.translate(PDF_PUNCTUATION)
    links: list[str] = []

    def store_link(label: str, target: str) -> str:
        if target.startswith("#"):
            markup = f'<link href="{html.escape(target, quote=True)}" color="#167d8d">{html.escape(label)}</link>'
        elif target.startswith(("https://", "http://")):
            markup = f'<link href="{html.escape(target, quote=True)}" color="#167d8d">{html.escape(label)}</link>'
        else:
            markup = f'<font color="#167d8d">{html.escape(label)}</font>'
        token = f"@@LINK{len(links)}@@"
        links.append(markup)
        return token

    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda match: store_link(match.group(1), match.group(2)),
        text,
    )
    text = re.sub(
        r"<(https?://[^>\s]+)>",
        lambda match: store_link(match.group(1), match.group(1)),
        text,
    )
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier" size="8">\1</font>', text)
    for index, markup in enumerate(links):
        text = text.replace(f"@@LINK{index}@@", markup)
    return text


def build_styles():
    base = getSampleStyleSheet()
    return {
        "Title": ParagraphStyle(
            "ReportTitle", parent=base["Title"], fontName="Arial-Bold",
            fontSize=23, leading=27, textColor=NAVY, alignment=TA_LEFT,
            spaceAfter=8 * mm,
        ),
        "Heading1": ParagraphStyle(
            "ReportHeading1", parent=base["Heading1"], fontName="Arial-Bold",
            fontSize=16, leading=20, textColor=NAVY, spaceBefore=7 * mm,
            spaceAfter=3 * mm, keepWithNext=True,
        ),
        "Heading2": ParagraphStyle(
            "ReportHeading2", parent=base["Heading2"], fontName="Arial-Bold",
            fontSize=12, leading=15, textColor=TEAL, spaceBefore=5 * mm,
            spaceAfter=2 * mm, keepWithNext=True,
        ),
        "Heading3": ParagraphStyle(
            "ReportHeading3", parent=base["Heading3"], fontName="Arial-Bold",
            fontSize=10.2, leading=13, textColor=NAVY, spaceBefore=3 * mm,
            spaceAfter=1.5 * mm, keepWithNext=True,
        ),
        "Body": ParagraphStyle(
            "ReportBody", parent=base["BodyText"], fontName="Arial",
            fontSize=9, leading=12.3, textColor=NAVY, spaceAfter=2.5 * mm,
            wordWrap="CJK",
        ),
        "Small": ParagraphStyle(
            "ReportSmall", parent=base["BodyText"], fontName="Arial",
            fontSize=8, leading=10.2, textColor=MUTED, spaceAfter=2 * mm,
            wordWrap="CJK",
        ),
        "Quote": ParagraphStyle(
            "ReportQuote", parent=base["BodyText"], fontName="Arial-Italic",
            fontSize=8.5, leading=11.5, textColor=MUTED, leftIndent=8 * mm,
            borderColor=TEAL, borderWidth=1, borderPadding=5, spaceBefore=2 * mm,
            spaceAfter=3 * mm,
        ),
        "Bullet": ParagraphStyle(
            "ReportBullet", parent=base["BodyText"], fontName="Arial",
            fontSize=9, leading=12, textColor=NAVY, leftIndent=5 * mm,
            firstLineIndent=-3 * mm, spaceAfter=1.3 * mm, wordWrap="CJK",
        ),
        "Cell": ParagraphStyle(
            "TableCell", parent=base["BodyText"], fontName="Arial",
            fontSize=7.1, leading=8.8, textColor=NAVY, spaceAfter=0,
            wordWrap="CJK",
        ),
        "CellHeader": ParagraphStyle(
            "TableCellHeader", parent=base["BodyText"], fontName="Arial-Bold",
            fontSize=7.3, leading=9, textColor=colors.white, spaceAfter=0,
            wordWrap="CJK",
        ),
        "Caption": ParagraphStyle(
            "FigureCaption", parent=base["BodyText"], fontName="Arial-Bold",
            fontSize=8.5, leading=11, textColor=NAVY, spaceBefore=1 * mm,
            spaceAfter=2 * mm,
        ),
        "TOCHeading": ParagraphStyle(
            "ContentsTitle", parent=base["Heading1"], fontName="Arial-Bold",
            fontSize=19, leading=23, textColor=NAVY, spaceAfter=8 * mm,
        ),
        "TOC1": ParagraphStyle(
            "ContentsLevel1", fontName="Arial", fontSize=10, leading=15,
            leftIndent=0, firstLineIndent=0, textColor=NAVY,
        ),
        "TOC2": ParagraphStyle(
            "ContentsLevel2", fontName="Arial", fontSize=8.5, leading=12,
            leftIndent=6 * mm, firstLineIndent=0, textColor=MUTED,
        ),
    }


class ReportDocument(BaseDocTemplate):
    def __init__(self, path: Path, **kwargs):
        super().__init__(str(path), pagesize=A4, **kwargs)
        register_fonts()
        frame = Frame(
            18 * mm, 17 * mm, A4[0] - 36 * mm, A4[1] - 34 * mm,
            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
            id="content",
        )
        self.addPageTemplates(
            [PageTemplate(id="report", frames=frame, onPage=self.draw_page)]
        )
        self.styles = build_styles()

    @staticmethod
    def draw_page(canvas, document):
        canvas.saveState()
        canvas.setStrokeColor(PALE)
        canvas.setLineWidth(0.6)
        canvas.line(18 * mm, 13 * mm, A4[0] - 18 * mm, 13 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 8.5 * mm, "P4.2 | MedPay case study | Draft for review")
        canvas.drawRightString(A4[0] - 18 * mm, 8.5 * mm, f"Page {document.page}")
        canvas.restoreState()

    def afterFlowable(self, flowable):
        style_name = getattr(getattr(flowable, "style", None), "name", "")
        if style_name not in {"ReportHeading1", "ReportHeading2"}:
            return
        text = flowable.getPlainText()
        key = slugify(text)
        self.canv.bookmarkPage(key)
        level = 0 if style_name == "ReportHeading1" else 1
        self.notify("TOCEntry", (level, text, self.page, key))


def make_roadmap_chart() -> Drawing:
    width, height = 500, 207
    drawing = Drawing(width, height)
    label_width, month_width = 170, 27
    top, row_height = height - 23, 15
    tasks = [
        ("Governance and owners", 1, 1, CORAL),
        ("Scope, BIA, functions & tolerances", 1, 2, CORAL),
        ("ICT dependency mapping", 2, 3, TEAL),
        ("DORA supplier register", 2, 4, CORAL),
        ("Concentration and exit plans", 3, 5, CORAL),
        ("Critical contract remediation", 3, 8, TEAL),
        ("Incident/reporting workflow", 3, 5, CORAL),
        ("Recovery and backup alignment", 4, 7, TEAL),
        ("Resilience exercises", 6, 9, CORAL),
        ("Independent assurance", 10, 11, colors.HexColor("#5967a7")),
        ("Board review / next-year plan", 12, 12, colors.HexColor("#5967a7")),
    ]
    for month in range(12):
        x = label_width + month * month_width
        drawing.add(String(x + month_width / 2, top + 5, f"M{month + 1}",
                           fontName="Helvetica", fontSize=6.5,
                           textAnchor="middle", fillColor=MUTED))
        drawing.add(Line(x, 8, x, top + 1, strokeColor=PALE, strokeWidth=0.5))
    for index, (label, start, end, color) in enumerate(tasks):
        y = top - 7 - index * row_height
        drawing.add(String(0, y + 2, label, fontName="Helvetica",
                           fontSize=6.8, fillColor=NAVY))
        x = label_width + (start - 1) * month_width + 1
        bar_width = (end - start + 1) * month_width - 3
        drawing.add(Rect(x, y, bar_width, 8, rx=2, ry=2,
                         fillColor=color, strokeColor=color))
    drawing.add(String(0, 0, "Relative schedule; Month 1 begins after board sponsorship.",
                       fontName="Helvetica-Oblique", fontSize=6.8, fillColor=MUTED))
    return drawing


def register_fonts() -> None:
    font_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    font_files = {
        "Arial": font_dir / "arial.ttf",
        "Arial-Bold": font_dir / "arialbd.ttf",
        "Arial-Italic": font_dir / "ariali.ttf",
        "Arial-BoldItalic": font_dir / "arialbi.ttf",
    }
    missing = [str(path) for path in font_files.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError("Required PDF fonts not found: " + ", ".join(missing))
    for name, path in font_files.items():
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(path)))
    pdfmetrics.registerFontFamily(
        "Arial", normal="Arial", bold="Arial-Bold",
        italic="Arial-Italic", boldItalic="Arial-BoldItalic",
    )


def parse_table(lines: list[str], styles: dict, available_width: float):
    raw_rows = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells):
            continue
        raw_rows.append(cells)
    if not raw_rows:
        return None
    columns = max(len(row) for row in raw_rows)
    rows = []
    for row_index, row in enumerate(raw_rows):
        row += [""] * (columns - len(row))
        style = styles["CellHeader"] if row_index == 0 else styles["Cell"]
        rows.append([Paragraph(inline_markup(cell), style) for cell in row])
    ratios = {
        2: [1.2, 4.6],
        3: [1.25, 1.5, 3.2],
        4: [1.15, 1.1, 1.15, 2.8],
        5: [1.0, 0.65, 1.35, 1.35, 2.6],
    }.get(columns, [1.0] * columns)
    ratios = ratios[:columns] if len(ratios) >= columns else ratios + [1.0] * (columns - len(ratios))
    ratio_sum = sum(ratios)
    table = LongTable(
        rows,
        colWidths=[available_width * ratio / ratio_sum for ratio in ratios],
        repeatRows=1,
        hAlign="LEFT",
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d2dce5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f8fa")]),
    ]))
    return table


def render_story() -> list[Flowable]:
    styles = build_styles()
    page_width = A4[0] - 36 * mm
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    story: list[Flowable] = [
        Paragraph("Contents", styles["TOCHeading"]),
    ]
    toc = TableOfContents()
    toc.levelStyles = [styles["TOC1"], styles["TOC2"]]
    story.extend([toc, PageBreak()])

    index = 0
    figure_no = 0
    table_no = 0
    in_code = False
    skip_markdown_contents = False

    def append_figure(key: str) -> None:
        nonlocal figure_no
        figure_no += 1
        image = ReportImage(
            str(FIGURES / FIGURE_FILES[key]),
            width=page_width,
            height=105 * mm,
            kind="proportional",
        )
        image.hAlign = "CENTER"
        story.append(image)
        story.append(
            Paragraph(
                f"Figure {figure_no}. {inline_markup(FIGURE_CAPTIONS[key])}",
                styles["Caption"],
            )
        )

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            index += 1
            continue
        if in_code or not stripped or stripped == "---":
            index += 1
            continue

        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            heading = stripped[level:].strip()
            if level == 2 and heading.lower() == "contents":
                skip_markdown_contents = True
                index += 1
                continue
            if skip_markdown_contents:
                skip_markdown_contents = False
            style = styles["Title"] if level == 1 else styles["Heading1"] if level == 2 else styles["Heading2"] if level == 3 else styles["Heading3"]
            story.append(Paragraph(inline_markup(heading), style))
            if level == 2 and heading == "2. Scope, method, and assumptions":
                append_figure("assessment")
            elif level == 2 and heading == "7. Technical lab results":
                append_figure("lab")
            elif level == 3 and heading.startswith("5.1 Lifecycle and register"):
                append_figure("lifecycle")
            index += 1
            continue
        if skip_markdown_contents:
            index += 1
            continue

        if stripped.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index])
                index += 1
            table = parse_table(table_lines, styles, page_width)
            if table:
                story.append(table)
                story.append(Spacer(1, 2 * mm))
                table_no += 1
                if table_no == 2:
                    append_figure("dependencies")
            continue

        if stripped.startswith("!["):
            match = re.search(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
            if match:
                target = Path(match.group(2)).name
                key = "roadmap" if target == "roadmap-gantt.svg" else next(
                    (name for name, filename in FIGURE_FILES.items() if filename == target),
                    None,
                )
                if key:
                    append_figure(key)
            index += 1
            continue

        if stripped.startswith(">"):
            quote_lines = []
            while index < len(lines) and lines[index].strip().startswith(">"):
                quote_lines.append(lines[index].strip().lstrip(">").strip())
                index += 1
            story.append(Paragraph(inline_markup(" ".join(quote_lines)), styles["Quote"]))
            continue

        if re.match(r"[-*]\s+", stripped):
            bullet = re.sub(r"^[-*]\s+", "", stripped)
            story.append(Paragraph(f"&#8226;&nbsp; {inline_markup(bullet)}", styles["Bullet"]))
            index += 1
            continue
        numbered = re.match(r"(\d+)\.\s+(.*)", stripped)
        if numbered:
            story.append(
                Paragraph(
                    f"{numbered.group(1)}.&nbsp;&nbsp;{inline_markup(numbered.group(2))}",
                    styles["Bullet"],
                )
            )
            index += 1
            continue

        paragraph_lines = [stripped]
        index += 1
        while index < len(lines):
            next_line = lines[index].strip()
            if (
                not next_line
                or next_line.startswith(("#", "|", ">", "![", "```"))
                or re.match(r"[-*]\s+|\d+\.\s+", next_line)
            ):
                break
            paragraph_lines.append(next_line)
            index += 1
        story.append(Paragraph(inline_markup(" ".join(paragraph_lines)), styles["Body"]))

    return story


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document = ReportDocument(OUTPUT, title="P4.2 Operational resilience framework")
    document.multiBuild(render_story())
    print(f"Created paginated report PDF: {OUTPUT}")


if __name__ == "__main__":
    main()
