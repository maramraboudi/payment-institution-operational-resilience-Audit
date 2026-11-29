"""Build the P4.2 academic report as DOCX and editable LaTeX source."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from shutil import copyfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "deliverables" / "P4.2"
SOURCE = PACK / "main-report.md"
FIGURES = PACK / "figures"
OUTPUT_DOCX = PACK / "P4.2-academic-report.docx"
OUTPUT_TEX = PACK / "P4.2-academic-report.tex"
REFERENCE_IMAGE = FIGURES / "cover-reference.png"

NAVY = "#172b4d"
TEAL = "#167d8d"
CORAL = "#c65a43"
PALE = "#edf2f6"
MUTED = "#52657a"
WHITE = "#ffffff"

CHAPTER_TITLES = {
    "1. Executive summary": "1. Introduction and Executive Summary",
    "2. Scope, method, and assumptions": "2. Case Study, Scope and Methodology",
    "3. D1 — Critical functions and impact tolerances": "3. Critical Functions and Impact Tolerances (D1)",
    "4. D2 — DORA gap analysis and ISO mapping": "4. DORA Gap Analysis and ISO Mapping (D2)",
    "5. D3 — ICT third-party risk framework": "5. ICT Third-Party Risk Framework (D3)",
    "6. D4 — Governance and 12-month roadmap": "6. Governance and 12-Month Roadmap (D4)",
    "7. Technical lab results": "7. Synthetic Technical Lab and Results",
    "8. Evidence, limitations, and completion gates": "8. Discussion, Limitations and Completion Gates",
    "9. References": "10. References",
}

FIGURE_FILES = {
    "assessment": "p42-assessment-model.png",
    "dependencies": "p42-function-dependencies.png",
    "lifecycle": "p42-third-party-lifecycle.png",
    "roadmap": "p42-roadmap-gantt.png",
    "lab": "p42-lab-architecture.png",
    "control_center_home": "control-center-homepage-upstream-baseline.png",
    "control_center_payments": "control-center-payments-upstream-baseline.png",
    "control_center_payment_detail": "control-center-payment-detail-upstream-baseline.png",
}

FIGURE_CAPTIONS = {
    "assessment": "P4.2 assessment method and evidence boundary",
    "dependencies": "Illustrative critical-function dependency view",
    "lifecycle": "ICT third-party service lifecycle",
    "roadmap": "Proposed 12-month resilience delivery roadmap",
    "lab": "Synthetic technical lab architecture and boundaries",
    "control_center_home": "Upstream Control Center homepage visual-test baseline; not a MedPay interface",
    "control_center_payments": "Upstream Control Center payment-operations visual-test baseline; synthetic test record",
    "control_center_payment_detail": "Upstream Control Center payment-detail visual-test baseline; synthetic test record",
}

TABLE_TITLES = [
    "Draft critical/important functions and impact tolerances",
    "Function-to-dependency view (synthetic register)",
    "Evidence-based DORA gap register",
    "Requirement mapping matrix (references, not reproduced standard text)",
    "Proposed roles and decision rights",
    "12-month plan",
]


def _box(ax, xy, width, height, text, face, edge=NAVY, fontsize=10):
    patch = FancyBboxPatch(
        xy,
        width,
        height,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        facecolor=face,
        edgecolor=edge,
        linewidth=1.5,
    )
    ax.add_patch(patch)
    ax.text(
        xy[0] + width / 2,
        xy[1] + height / 2,
        text,
        ha="center",
        va="center",
        color=NAVY,
        fontsize=fontsize,
        wrap=True,
    )


def _arrow(ax, start, end, color=TEAL):
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops={"arrowstyle": "->", "lw": 1.8, "color": color},
    )


def build_figures():
    FIGURES.mkdir(parents=True, exist_ok=True)
    screenshot_dir = ROOT / "audit" / "evidence" / "screenshots"
    screenshots = {
        "control_center_home": "control-center-homepage-v2-upstream-playwright.png",
        "control_center_payments": "control-center-payments-upstream-playwright.png",
        "control_center_payment_detail": "control-center-payment-detail-upstream-playwright.png",
    }
    for key, filename in screenshots.items():
        copyfile(screenshot_dir / filename, FIGURES / FIGURE_FILES[key])

    fig, ax = plt.subplots(figsize=(11, 4.4))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    nodes = [
        (0.25, 2.55, 2.0, 1.05, "Case facts +\nexplicit assumptions", "#f7f9fb"),
        (2.9, 2.55, 2.0, 1.05, "Critical functions +\nimpact tolerances", "#e7f2f4"),
        (5.55, 2.55, 2.0, 1.05, "DORA pillars +\nISO evidence mapping", "#e7f2f4"),
        (8.2, 2.55, 2.35, 1.05, "Governance, supplier\ncontrols + roadmap", "#f8eee9"),
    ]
    for x, y, w, h, text, face in nodes:
        _box(ax, (x, y), w, h, text, face)
    for x in (2.25, 4.9, 7.55):
        _arrow(ax, (x, 3.08), (x + 0.62, 3.08))
    _box(
        ax,
        (2.1, 0.55),
        6.8,
        1.0,
        "Synthetic lab evidence: register arithmetic, incident triage and localhost mock failover\n"
        "Supports tool verification only — not institutional control or compliance evidence",
        "#fff4df",
        edge=CORAL,
        fontsize=9,
    )
    _arrow(ax, (5.5, 1.55), (5.5, 2.42), color=CORAL)
    ax.text(
        5.5,
        0.18,
        "Evidence boundary: no MedPay policies, contracts, architecture, interviews or live tests supplied",
        ha="center",
        color=MUTED,
        fontsize=8,
    )
    fig.tight_layout()
    fig.savefig(FIGURES / FIGURE_FILES["assessment"], dpi=220, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 3.8))
    ax.axis("off")
    dependency_rows = [
        ["Card authorisation", "HSM / key management; fraud scoring; network", "85% HSM; 65% fraud scoring"],
        ["Instant payments", "Payment network; ledger/database; time sync", "92% network share"],
        ["Clearing & settlement", "Settlement provider; ledger; bank/scheme links", "100% sole provider; 96 h substitution"],
        ["Merchant portal", "Cloud hosting; identity; network; monitoring", "Isolation from payment path must be proven"],
    ]
    table = ax.table(
        cellText=dependency_rows,
        colLabels=["Function", "Illustrative dependencies", "Synthetic concentration signal"],
        colWidths=[.22, .39, .39],
        cellLoc="left",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 2.0)
    for (row, _column), cell in table.get_celld().items():
        cell.set_edgecolor("#d2dce5")
        if row == 0:
            cell.set_facecolor(NAVY)
            cell.get_text().set_color(WHITE)
            cell.get_text().set_weight("bold")
        else:
            cell.set_facecolor("#f5f8fa" if row % 2 == 0 else WHITE)
            cell.get_text().set_color(NAVY)
    fig.tight_layout()
    fig.savefig(FIGURES / FIGURE_FILES["dependencies"], dpi=220, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10.5, 4.3))
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 4.3)
    ax.axis("off")
    _box(ax, (0.25, 2.55), 2.0, 1.0, "Synthetic CSV + JSON\nfixtures", "#f7f9fb")
    _box(ax, (2.95, 2.55), 2.0, 1.0, "Persistent SQLite register\n+ Pandas analysis", "#e7f2f4")
    _box(ax, (5.65, 2.55), 1.8, 1.0, "Flask local\nCRUD API", "#e7f2f4")
    _box(ax, (8.1, 2.55), 2.0, 1.0, "Streamlit\nregister desk", "#f8eee9")
    for start, end in ((2.25, 2.95), (4.95, 5.65), (7.45, 8.1)):
        _arrow(ax, (start, 3.05), (end, 3.05))
    _box(ax, (1.3, 0.6), 3.1, 0.9, "Expanded Python unit tests\nAPI + lab behavior", "#f1f5f8")
    _box(ax, (6.1, 0.6), 3.1, 0.9, "Separate localhost mock\n(two-node failover)", "#fff4df", edge=CORAL)
    ax.text(
        5.25,
        0.18,
        "Docker Compose: internal-only service network; dashboard intended for loopback publication",
        ha="center",
        color=MUTED,
        fontsize=8,
    )
    fig.tight_layout()
    fig.savefig(FIGURES / FIGURE_FILES["lab"], dpi=220, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.set_xlim(0.5, 12.5)
    ax.set_xticks(range(1, 13), [f"M{i}" for i in range(1, 13)])
    ax.set_xlabel("Relative month (Month 1 begins after board sponsorship)")
    ax.grid(axis="x", color=PALE, linewidth=1)
    rows = []
    with (PACK / "roadmap.csv").open(newline="", encoding="utf-8") as file:
        for item in csv.DictReader(file):
            rows.append(item)
    rows.reverse()
    colors = {"Critical": CORAL, "High": TEAL}
    for y, item in enumerate(rows):
        start, end = int(item["Start month"]), int(item["End month"])
        ax.barh(
            y,
            end - start + 1,
            left=start - 0.5,
            height=0.58,
            color=colors.get(item["Priority"], TEAL),
        )
    ax.set_yticks(range(len(rows)), [r["Action"] for r in rows], fontsize=7.5)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color("#cdd7df")
    ax.set_title("12-month evidence-led implementation sequence", loc="left", color=NAVY, weight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES / FIGURE_FILES["roadmap"], dpi=220, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10.2, 2.8))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 2.8)
    ax.axis("off")
    stages = [
        "Plan &\ncriticality",
        "Due\ndiligence",
        "Contract &\napproval",
        "Onboard &\nregister",
        "Monitor &\nreassess",
        "Renew, exit\nor transition",
    ]
    xs = [0.12, 1.82, 3.52, 5.22, 6.92, 8.62]
    for i, (x, label) in enumerate(zip(xs, stages)):
        face = "#e7f2f4" if i % 2 == 0 else "#f7f9fb"
        _box(ax, (x, 1.12), 1.42, 0.95, label, face, fontsize=8.5)
        if i < len(xs) - 1:
            _arrow(ax, (x + 1.42, 1.6), (xs[i + 1], 1.6))
    ax.annotate(
        "",
        xy=(0.82, 0.62),
        xytext=(9.3, 0.62),
        arrowprops={"arrowstyle": "->", "lw": 1.1, "color": CORAL, "connectionstyle": "arc3,rad=-0.16"},
    )
    ax.text(5.1, 0.05, "Continuous risk ownership, register updates and evidence retention", ha="center", color=MUTED, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / FIGURE_FILES["lifecycle"], dpi=220, bbox_inches="tight")
    plt.close(fig)

    if not REFERENCE_IMAGE.exists():
        raise FileNotFoundError(
            f"Cover reference image is missing: {REFERENCE_IMAGE}. "
            "Place the supplied cover image there before rebuilding."
        )
    source = Image.open(REFERENCE_IMAGE).convert("RGB")
    source_width, source_height = source.size
    left = source.crop((int(source_width * .095), int(source_height * .095),
                        int(source_width * .255), int(source_height * .145)))
    right = source.crop((int(source_width * .78), int(source_height * .075),
                         int(source_width * .92), int(source_height * .17)))
    left.save(FIGURES / "tekup-logo.png")
    right.save(FIGURES / "tunisia-emblem.png")


def strip_markdown(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    text = re.sub(r"<(https?://[^>]+)>", r"\1", text)
    text = text.replace("**", "").replace("*", "").replace("`", "")
    return text.strip()


def _set_cell_shading(cell, fill):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=70, start=80, bottom=70, end=80):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def _set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    tr_pr.append(repeat)


def _add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Page ")
    run.font.size = Pt(8)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    paragraph._p.append(fld)


def _add_field(paragraph, instruction, fallback="Update field in Word"):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    code = OxmlElement("w:instrText")
    code.set(qn("xml:space"), "preserve")
    code.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = fallback
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend((begin, code, separate, text, end))


def _inline_docx(paragraph, text):
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    text = re.sub(r"<(https?://[^>]+)>", r"\1", text)
    token_re = re.compile(r"(\*\*.*?\*\*|`.*?`|\*.*?\*)")
    for token in token_re.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            run.bold = True
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(8)
        elif token.startswith("*") and token.endswith("*"):
            paragraph.add_run(token[1:-1]).italic = True
        else:
            paragraph.add_run(token)


def _set_run_font(run, name="Cambria", size=10.5, color=NAVY, bold=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color.lstrip("#").upper())
    if bold is not None:
        run.bold = bold


def setup_document():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(.72)
    section.bottom_margin = Inches(.72)
    section.left_margin = Inches(.82)
    section.right_margin = Inches(.82)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Cambria"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(NAVY.lstrip("#").upper())
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12
    for style_name, size, color in (
        ("Heading 1", 17, NAVY),
        ("Heading 2", 12.5, TEAL),
        ("Heading 3", 11, NAVY),
    ):
        style = styles[style_name]
        style.font.name = "Cambria"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color.lstrip("#").upper())
        style.paragraph_format.keep_with_next = True
    styles["Caption"].font.name = "Cambria"
    styles["Caption"].font.size = Pt(9)
    styles["Caption"].font.italic = True
    styles["Caption"].font.color.rgb = RGBColor.from_string(MUTED.lstrip("#").upper())

    # Keep a clean cover section without running header or footer.
    cover = doc.sections[0]
    cover.different_first_page_header_footer = True
    return doc


def add_cover(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)

    table = doc.add_table(rows=1, cols=3)
    table.autofit = False
    table.columns[0].width = Inches(1.35)
    table.columns[1].width = Inches(3.9)
    table.columns[2].width = Inches(1.25)
    cells = table.rows[0].cells
    cells[0].width = Inches(1.35)
    cells[1].width = Inches(3.9)
    cells[2].width = Inches(1.25)
    for c in cells:
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    lp = cells[0].paragraphs[0]
    lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    lp.add_run().add_picture(str(FIGURES / "tekup-logo.png"), width=Inches(1.15))
    cp = cells[1].paragraphs[0]
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.line_spacing = 1.0
    for line, size, bold in (
        ("Republic of Tunisia", 10, False),
        ("Ministry of Higher Education and Scientific Research", 9.5, False),
        ("", 3, False),
        ("Private Higher School of Technology & Engineering", 10, True),
    ):
        run = cp.add_run(line + "\n")
        _set_run_font(run, "Cambria", size, NAVY, bold)
    rp = cells[2].paragraphs[0]
    rp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rp.add_run().add_picture(str(FIGURES / "tunisia-emblem.png"), width=Inches(.85))
    for row in table.rows:
        for cell in row.cells:
            tc_pr = cell._tc.get_or_add_tcPr()
            borders = OxmlElement("w:tcBorders")
            for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
                node = OxmlElement(f"w:{edge}")
                node.set(qn("w:val"), "nil")
                borders.append(node)
            tc_pr.append(borders)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(32)
    p.paragraph_format.space_after = Pt(4)
    _set_run_font(p.add_run("REPORT: Operational Resilience Project"), size=15, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(24)
    _set_run_font(p.add_run("DORA and ICT Resilience in a Payment Institution"), size=11)

    _add_rule(doc.add_paragraph())
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.05
    title = "OPERATIONAL RESILIENCE FRAMEWORK\nFOR A PAYMENT INSTITUTION"
    _set_run_font(p.add_run(title), size=20, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    _set_run_font(p.add_run("DORA Alignment, Third-Party Risk and Technical Resilience Lab"), size=11, bold=True)
    _add_rule(doc.add_paragraph())

    details = [
        ("Academic supervisor:", "Hale Kammoun"),
        ("Prepared by:", "Wejden Cherif and Maram Rabboudi"),
        ("Course:", "Operational Resilience in Payment Institutions"),
        ("Case study:", "Fictional MedPay payment institution"),
    ]
    info = doc.add_table(rows=len(details), cols=2)
    info.autofit = False
    info.columns[0].width = Inches(2.0)
    info.columns[1].width = Inches(4.2)
    for i, (label, value) in enumerate(details):
        row = info.rows[i]
        row.cells[0].width = Inches(2.0)
        row.cells[1].width = Inches(4.2)
        for j, text in enumerate((label, value)):
            para = row.cells[j].paragraphs[0]
            para.paragraph_format.space_after = Pt(4)
            _set_run_font(para.add_run(text), size=10, bold=(j == 0))
    for row in info.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            _set_cell_margins(cell, top=50, bottom=50)
            tc_pr = cell._tc.get_or_add_tcPr()
            borders = OxmlElement("w:tcBorders")
            for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
                node = OxmlElement(f"w:{edge}")
                node.set(qn("w:val"), "nil")
                borders.append(node)
            tc_pr.append(borders)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(98)
    _set_run_font(p.add_run("Academic Year: 2026–2027"), size=9, color=MUTED)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_run_font(p.add_run("Draft for academic review · 29 November 2026"), size=8.5, color=MUTED)


def _add_rule(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), NAVY.lstrip("#").upper())
    borders.append(bottom)
    p_pr.append(borders)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.space_before = Pt(2)


def add_content_section(doc):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(.78)
    section.bottom_margin = Inches(.72)
    section.left_margin = Inches(.82)
    section.right_margin = Inches(.82)
    section.header_distance = Inches(.35)
    section.footer_distance = Inches(.35)
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header.add_run("P4.2  |  OPERATIONAL RESILIENCE")
    _set_run_font(run, size=8, color=MUTED, bold=True)
    footer = section.footer.paragraphs[0]
    _add_page_number(footer)
    start = OxmlElement("w:pgNumType")
    start.set(qn("w:start"), "1")
    section._sectPr.append(start)

    p = doc.add_paragraph()
    p.style = "Title"
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_run_font(p.add_run("Abstract"), size=18, bold=True)
    abstract = (
        "This academic case study develops an operational-resilience framework for MedPay, "
        "a fictional payment institution, in the context of the Digital Operational Resilience "
        "Act (DORA). It proposes impact tolerances for four critical or important functions, "
        "maps DORA obligations to reusable ISO 22301 and ISO/IEC 27001 evidence, defines an "
        "ICT third-party lifecycle and conceptual exit strategy, and presents governance and "
        "a 12-month implementation roadmap. A synthetic technical lab exercises provider "
        "concentration screening, persistent register CRUD and CSV exchange, a Flask API, an "
        "editable Streamlit dashboard, training-only incident triage, and a measured two-node "
        "localhost failover mock packaged with Docker Compose. The report uses "
        "an evidence-aware method: where the case materials do not establish control operation, "
        "the finding is recorded as not evidenced rather than absent. All provider records, "
        "thresholds, incidents, and measurements are illustrative. No live MedPay, Hyperswitch, "
        "supplier, payment, regulatory, or production environment was tested. The resulting "
        "framework is a structured academic proposal, not a legal opinion, DORA attestation, "
        "or proof of operational effectiveness. The named source TDR was not present in the "
        "checkout, so exact line-by-line specification traceability remains pending."
    )
    p = doc.add_paragraph(abstract)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Inches(.25)
    p.paragraph_format.space_after = Pt(10)
    p = doc.add_paragraph()
    _set_run_font(p.add_run("Keywords: "), size=9, bold=True)
    _set_run_font(
        p.add_run("DORA; operational resilience; payment institution; ICT third-party risk; impact tolerance; synthetic lab"),
        size=9,
    )

    doc.add_page_break()
    doc.add_heading("Contents", level=1)
    p = doc.add_paragraph()
    _add_field(p, 'TOC \\o "1-3" \\h \\z \\u', "Right-click and update the table of contents in Word")
    doc.add_page_break()
    doc.add_heading("List of Figures", level=1)
    figure_order = (
        "assessment", "dependencies", "lifecycle", "roadmap", "lab",
        "control_center_home", "control_center_payments", "control_center_payment_detail",
    )
    for i, key in enumerate(figure_order, start=1):
        doc.add_paragraph(f"Figure {i}. {FIGURE_CAPTIONS[key]}", style="List Bullet")
    doc.add_heading("List of Tables", level=1)
    for i, title in enumerate(TABLE_TITLES, start=1):
        doc.add_paragraph(f"Table {i}. {title}", style="List Bullet")
    doc.add_page_break()


def _chapter_title(markdown_title):
    if markdown_title in CHAPTER_TITLES:
        return CHAPTER_TITLES[markdown_title]
    return strip_markdown(markdown_title)


def _latex_heading_title(markdown_title):
    return re.sub(r"^\d+(?:\.\d+)*\.?\s*[—–-]?\s*", "", _chapter_title(markdown_title))


def _add_figure_docx(doc, key, figure_no=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    width = Inches(6.3 if key != "roadmap" else 6.45)
    run.add_picture(str(FIGURES / FIGURE_FILES[key]), width=width)
    caption = doc.add_paragraph(style="Caption")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    number = f"Figure {figure_no}. " if figure_no else ""
    caption.add_run(number + FIGURE_CAPTIONS[key])


def _parse_table_rows(lines):
    rows = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", c.replace(" ", "")) for c in cells):
            continue
        rows.append(cells)
    return rows


def _add_table_docx(doc, rows, caption=None):
    if not rows:
        return
    if caption:
        p = doc.add_paragraph(style="Caption")
        p.add_run(strip_markdown(caption))
    cols = max(map(len, rows))
    table = doc.add_table(rows=1, cols=cols)
    table.style = "Table Grid"
    table.autofit = True
    for ri, row_data in enumerate(rows):
        row = table.rows[0] if ri == 0 else table.add_row()
        if ri == 0:
            _set_repeat_table_header(row)
        for ci in range(cols):
            cell = row.cells[ci]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            _set_cell_margins(cell)
            if ri == 0:
                _set_cell_shading(cell, NAVY.lstrip("#").upper())
            elif ri % 2 == 0:
                _set_cell_shading(cell, "F5F8FA")
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            text = row_data[ci] if ci < len(row_data) else ""
            _inline_docx(p, text)
            for run in p.runs:
                _set_run_font(
                    run,
                    size=7.5,
                    color=WHITE if ri == 0 else NAVY,
                    bold=True if ri == 0 else None,
                )
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def _latex_escape(text):
    replace = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replace.get(char, char) for char in text)


def inline_latex(text):
    links = []

    def store_link(label, target):
        links.append((label, target))
        return f"LATEXLINK{len(links) - 1}TOKEN"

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
    text = _latex_escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\\emph{\1}", text)
    text = re.sub(r"`([^`]+)`", r"\\texttt{\1}", text)
    for i, (label, target) in enumerate(links):
        token = f"LATEXLINK{i}TOKEN"
        if target.startswith("#"):
            out = rf"\hyperref[{_latex_escape(target[1:])}]{{{_latex_escape(label)}}}"
        elif target.startswith(("https://", "http://")):
            out = rf"\href{{{_latex_escape(target)}}}{{{_latex_escape(label)}}}"
        else:
            out = _latex_escape(label)
        text = text.replace(token, out)
    return text


def _latex_figure(key, number):
    filename = FIGURE_FILES[key]
    label = f"fig:{key}"
    return (
        "\\begin{figure}[htbp]\n\\centering\n"
        f"\\includegraphics[width=\\textwidth,height=0.72\\textheight,keepaspectratio]{{figures/{filename}}}\n"
        f"\\caption{{{_latex_escape(FIGURE_CAPTIONS[key])}}}\\label{{{label}}}\n"
        "\\end{figure}\n"
    )


def _markdown_figure_key(line):
    match = re.search(r"!\[([^\]]*)\]\(([^)]+)\)", line)
    if not match:
        return None
    target = Path(match.group(2)).name
    if target == "roadmap-gantt.svg":
        return "roadmap"
    return next(
        (key for key, filename in FIGURE_FILES.items() if filename == target),
        None,
    )


def _latex_table(rows, caption):
    if not rows:
        return ""
    cols = max(map(len, rows))
    width = f"0.96\\textwidth/{cols}"
    spec = " ".join([f"p{{\\dimexpr {width}\\relax}}" for _ in range(cols)])
    caption = re.sub(r"^\s*Table\s+\d+\s*[—–-]\s*", "", strip_markdown(caption))
    output = [
        "\\begin{longtable}{" + spec + "}\n",
        "\\caption{" + inline_latex(caption) + "}\\\\\n",
        "\\toprule\n",
    ]
    for i, row in enumerate(rows):
        row = row + [""] * (cols - len(row))
        values = [inline_latex(cell).replace("\n", " ") for cell in row]
        if i == 0:
            values = [rf"\textbf{{{value}}}" for value in values]
        output.append(" & ".join(values) + r" \\" + "\n")
        if i == 0:
            output.append("\\midrule\n\\endfirsthead\n")
            output.append("\\toprule\n")
            output.append(" & ".join(values) + r" \\" + "\n")
            output.append("\\midrule\n\\endhead\n")
    output.extend(["\\bottomrule\n", "\\end{longtable}\n\\normalsize\n"])
    return "".join(output)


def generate_latex():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    body = []
    in_code = False
    skip_contents = False
    table_caption = None
    figure_no = 0
    skip_until = -1
    added_assessment = added_dependencies = added_lifecycle = added_lab = False
    conclusion = r"""
\chapter{Conclusion and Recommendations}
This report translates the fictional MedPay case into a proposed operational-resilience framework aligned to DORA. It organizes the work around four functions, evidence-aware gap analysis, ICT third-party lifecycle controls, governance, and a sequenced delivery roadmap. The main recommendation is to establish accountable ownership and institution-specific evidence before treating any proposed threshold or control conclusion as approved.

The case material supports a structured assessment, not an operating-effectiveness conclusion. Accordingly, the report uses the status \emph{not evidenced} when records were not supplied. All synthetic supplier, transaction, tolerance, incident, and failover inputs are retained as training artifacts only. The lab validates limited software behavior; it does not demonstrate MedPay or Hyperswitch resilience or DORA compliance.

The next work should be performed by authorized owners: confirm legal-entity scope; validate the function inventory and tolerances using a business-impact analysis; reconcile the DORA register of information to real source records; review contracts and exit options; approve incident and testing governance; and obtain independent assurance. Any supplier-connected or production test, regulatory notification, or academic submission remains a separately authorized manual activity.
"""
    for i, line in enumerate(lines):
        if i <= skip_until:
            continue
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not stripped or stripped == "---":
            continue
        if stripped.lower() == "## contents":
            skip_contents = True
            continue
        if stripped.startswith("## "):
            title = stripped[3:].strip()
            if skip_contents:
                skip_contents = False
            if title == "9. References":
                body.append(conclusion)
            if title not in CHAPTER_TITLES and title != "Contents":
                continue
            chapter = _latex_heading_title(title)
            body.append(rf"\chapter{{{inline_latex(chapter)}}}" + "\n")
            if title == "2. Scope, method, and assumptions" and not added_assessment:
                figure_no += 1
                body.append(_latex_figure("assessment", figure_no))
                added_assessment = True
            if title == "7. Technical lab results" and not added_lab:
                figure_no += 1
                body.append(_latex_figure("lab", figure_no))
                added_lab = True
            continue
        if skip_contents:
            continue
        if stripped.startswith("### "):
            body.append(rf"\section{{{inline_latex(_latex_heading_title(stripped[4:].strip()))}}}" + "\n")
            if stripped.startswith("### 5.1") and not added_lifecycle:
                figure_no += 1
                body.append(_latex_figure("lifecycle", figure_no))
                added_lifecycle = True
            continue
        if stripped.startswith("#### "):
            body.append(rf"\subsection{{{inline_latex(_latex_heading_title(stripped[5:].strip()))}}}" + "\n")
            continue
        if stripped.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            rows = _parse_table_rows(table_lines)
            body.append(_latex_table(rows, table_caption or "Project evidence table"))
            table_caption = None
            skip_until = i - 1
            continue
        if stripped.startswith("!["):
            figure_key = _markdown_figure_key(stripped)
            if figure_key:
                figure_no += 1
                body.append(_latex_figure(figure_key, figure_no))
            continue
        if stripped.startswith(">"):
            quote = " ".join(part.strip().lstrip(">").strip() for part in [stripped])
            body.append("\\begin{quote}\n" + inline_latex(quote[1:].strip()) + "\n\\end{quote}\n")
            continue
        if stripped.startswith("**Table ") and "**" in stripped[2:]:
            table_caption = stripped.strip("*")
            if "Table 2 caption" in table_caption and not added_dependencies:
                figure_no += 1
                body.append(_latex_figure("dependencies", figure_no))
                added_dependencies = True
            body.append(inline_latex(stripped) + "\n\n")
            continue
        if re.match(r"[-*]\s+", stripped):
            body.append("\\begin{itemize}\n")
            while i < len(lines) and re.match(r"\s*[-*]\s+", lines[i]):
                body.append("\\item " + inline_latex(re.sub(r"^\s*[-*]\s+", "", lines[i].strip())) + "\n")
                i += 1
            body.append("\\end{itemize}\n")
            skip_until = i - 1
            continue
        numbered = re.match(r"(\d+)\.\s+(.*)", stripped)
        if numbered:
            body.append("\\begin{enumerate}\n")
            while i < len(lines) and re.match(r"\s*\d+\.\s+", lines[i]):
                item = re.sub(r"^\s*\d+\.\s+", "", lines[i].strip())
                body.append("\\item " + inline_latex(item) + "\n")
                i += 1
            body.append("\\end{enumerate}\n")
            skip_until = i - 1
            continue
        if stripped.startswith("**Table 2 caption"):
            continue
        if stripped.startswith("**Available in this repository:**") or stripped.startswith("**Not established:**"):
            body.append("\\paragraph{" + inline_latex(stripped.strip("*: ")) + "}\n")
            continue
        body.append(inline_latex(stripped) + "\n\n")

    preamble = r"""\documentclass[12pt,a4paper,oneside]{book}
\usepackage[a4paper,margin=25mm,headheight=15pt]{geometry}
\usepackage{fontspec}
\setmainfont{Cambria}
\usepackage{graphicx}
\usepackage{longtable,booktabs,array}
\usepackage{xcolor}
\definecolor{navy}{HTML}{172B4D}
\definecolor{teal}{HTML}{167D8D}
\usepackage{titlesec}
\usepackage{fancyhdr}
\usepackage{enumitem}
\usepackage{hyperref}
\hypersetup{colorlinks=true,linkcolor=teal,urlcolor=teal,citecolor=navy}
\setlength{\parskip}{5pt}
\setlength{\parindent}{1.2em}
\setlength{\LTleft}{0pt}
\setlength{\LTright}{0pt}
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.18}
\titleformat{\chapter}[display]{\bfseries\color{navy}\Huge}{\chaptername\ \thechapter}{8pt}{\Huge}
\titleformat{\section}{\bfseries\color{teal}\Large}{\thesection}{0.7em}{}
\titleformat{\subsection}{\bfseries\color{navy}\large}{\thesubsection}{0.7em}{}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[R]{\small P4.2 \textbar\ Operational Resilience}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\begin{document}
\begin{titlepage}
\thispagestyle{empty}
\noindent
\begin{minipage}[c]{0.22\textwidth}\includegraphics[width=0.88\linewidth]{figures/tekup-logo.png}\end{minipage}
\begin{minipage}[c]{0.56\textwidth}\centering
Republic of Tunisia\\
Ministry of Higher Education and Scientific Research\\[4pt]
\textbf{Private Higher School of Technology \& Engineering}
\end{minipage}
\begin{minipage}[c]{0.19\textwidth}\raggedleft\includegraphics[width=0.66\linewidth]{figures/tunisia-emblem.png}\end{minipage}

\vspace{22mm}
\begin{center}
{\Large\bfseries REPORT: Operational Resilience Project}\\[5pt]
{\normalsize DORA and ICT Resilience in a Payment Institution}\\[16pt]
\rule{0.88\textwidth}{0.5pt}\\[9pt]
{\LARGE\bfseries OPERATIONAL RESILIENCE FRAMEWORK\\FOR A PAYMENT INSTITUTION}\\[8pt]
{\large DORA Alignment, Third-Party Risk and Technical Resilience Lab}\\[9pt]
\rule{0.88\textwidth}{0.7pt}
\end{center}
\vspace{12mm}
\begin{center}
\begin{tabular}{p{0.30\textwidth}p{0.54\textwidth}}
\textbf{Academic supervisor:} & Hale Kammoun\\[5pt]
\textbf{Prepared by:} & Wejden Cherif and Maram Rabboudi\\[5pt]
\textbf{Course:} & Operational Resilience in Payment Institutions\\[5pt]
\textbf{Case study:} & Fictional MedPay payment institution
\end{tabular}
\end{center}
\vfill
\begin{center}
Academic Year: 2026--2027\\[4pt]
\small Draft for academic review \textbullet\ 29 November 2026
\end{center}
\end{titlepage}
\frontmatter
\chapter*{Abstract}
This academic case study develops an operational-resilience framework for MedPay, a fictional payment institution, in the context of the Digital Operational Resilience Act (DORA). It proposes impact tolerances for four critical or important functions, maps DORA obligations to reusable ISO 22301 and ISO/IEC 27001 evidence, defines an ICT third-party lifecycle and conceptual exit strategy, and presents governance and a 12-month implementation roadmap. A synthetic technical lab exercises provider concentration screening, persistent register CRUD and CSV exchange, a Flask API, an editable Streamlit dashboard, training-only incident triage, and a measured two-node localhost failover mock packaged with Docker Compose. The report uses an evidence-aware method: where the case materials do not establish control operation, the finding is recorded as not evidenced rather than absent. All provider records, thresholds, incidents, and measurements are illustrative. No live MedPay, Hyperswitch, supplier, payment, regulatory, or production environment was tested. The resulting framework is a structured academic proposal, not a legal opinion, DORA attestation, or proof of operational effectiveness. The named source TDR was not present in the checkout, so exact line-by-line specification traceability remains pending.

\noindent\textbf{Keywords:} DORA; operational resilience; payment institution; ICT third-party risk; impact tolerance; synthetic lab
\tableofcontents
\listoffigures
\listoftables
\mainmatter
"""
    return preamble + "\n".join(body) + "\n\\backmatter\n\\end{document}\n"


def add_conclusion_docx(doc):
    doc.add_heading("9. Conclusion and Recommendations", level=1)
    paragraphs = [
        "This report translates the fictional MedPay case into a proposed operational-resilience framework aligned to DORA. It organizes the work around four functions, evidence-aware gap analysis, ICT third-party lifecycle controls, governance, and a sequenced delivery roadmap. The main recommendation is to establish accountable ownership and institution-specific evidence before treating any proposed threshold or control conclusion as approved.",
        "The case material supports a structured assessment, not an operating-effectiveness conclusion. Accordingly, the report uses the status not evidenced when records were not supplied. All synthetic supplier, transaction, tolerance, incident, and failover inputs are training artifacts only. The lab validates limited software behavior; it does not demonstrate MedPay or Hyperswitch resilience or DORA compliance.",
        "The next work should be performed by authorized owners: confirm legal-entity scope; validate the function inventory and tolerances using a business-impact analysis; reconcile the DORA register of information to real source records; review contracts and exit options; approve incident and testing governance; and obtain independent assurance. Any supplier-connected or production test, regulatory notification, or academic submission remains a separately authorized manual activity.",
    ]
    for text in paragraphs:
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Inches(.25)


def add_evidence_appendix(doc):
    doc.add_page_break()
    doc.add_heading("Appendix A — Evidence Register and Reproduction", level=1)
    rows = [
        ["Artifact", "Purpose", "Evidence boundary"],
        ["main-report.md", "Editable narrative source", "Case-study analysis and proposals"],
        ["assumptions-log.csv", "Assumptions and owners for validation", "No assumption is institutional fact"],
        ["roadmap.csv / roadmap-gantt.svg", "Action sequence, dependencies and timeline", "Relative plan; begins after sponsorship"],
        ["evidence/concentration-analysis.csv", "Provider share and concentration screening", "Synthetic input and screening rules only"],
        ["evidence/incident-classifications.json", "Incident case outputs and decision fields", "Training thresholds; human confirmation required"],
        ["evidence/two-node-failover.json", "Observed localhost failover result", "Mock nodes; no real service or durable state"],
        ["lab-log.md", "Commands, test outcomes and environment limits", "Reproducibility record, not compliance evidence"],
    ]
    _add_table_docx(doc, rows, "Appendix Table A1. Core report evidence and limits")
    doc.add_heading("Appendix B — Reproduction Commands", level=1)
    commands = [
        "python audit\\tools\\p4_2_lab.py init-register --csv audit\\tools\\data\\third_party_register.csv --db deliverables\\P4.2\\evidence\\third-party-register.sqlite",
        "python audit\\tools\\p4_2_lab.py analyze-register --db deliverables\\P4.2\\evidence\\third-party-register.sqlite --tolerances audit\\tools\\data\\impact_tolerances.json --out deliverables\\P4.2\\evidence\\concentration-analysis.csv",
        "python audit\\tools\\p4_2_lab.py classify-incidents --input audit\\tools\\data\\incident_cases.json --thresholds audit\\tools\\data\\incident_thresholds.json --out deliverables\\P4.2\\evidence\\incident-classifications.json",
        "python audit\\tools\\p4_2_lab.py demo-failover --tolerance-seconds 5 --out deliverables\\P4.2\\evidence\\two-node-failover.json",
        "python -m unittest discover -s audit\\tests -v",
        "docker compose -f audit\\tools\\docker-compose.yml config --quiet",
        "python audit\\tools\\build_academic_report.py",
    ]
    for command in commands:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(.2)
        run = p.add_run(command)
        run.font.name = "Consolas"
        run.font.size = Pt(8)


def build_docx():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    doc = setup_document()
    add_cover(doc)
    add_content_section(doc)
    in_code = False
    skip_contents = False
    table_caption = None
    table_no = 0
    figure_no = 0
    skip_until = -1
    added_assessment = added_dependencies = added_lifecycle = added_lab = False

    for i, line in enumerate(lines):
        if i <= skip_until:
            continue
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not stripped or stripped == "---":
            continue
        if stripped.lower() == "## contents":
            skip_contents = True
            continue
        if stripped.startswith("## "):
            title = stripped[3:].strip()
            if skip_contents:
                skip_contents = False
            if title not in CHAPTER_TITLES and title != "Contents":
                continue
            if title == "9. References":
                doc.add_page_break()
                add_conclusion_docx(doc)
                doc.add_page_break()
                doc.add_heading("10. References", level=1)
            else:
                doc.add_page_break()
                doc.add_heading(_chapter_title(title), level=1)
                if title == "2. Scope, method, and assumptions" and not added_assessment:
                    figure_no += 1
                    _add_figure_docx(doc, "assessment", figure_no)
                    added_assessment = True
                if title == "7. Technical lab results" and not added_lab:
                    figure_no += 1
                    _add_figure_docx(doc, "lab", figure_no)
                    added_lab = True
            continue
        if skip_contents:
            continue
        if stripped.startswith("### "):
            doc.add_heading(strip_markdown(stripped[4:]), level=2)
            if stripped.startswith("### 5.1") and not added_lifecycle:
                figure_no += 1
                _add_figure_docx(doc, "lifecycle", figure_no)
                added_lifecycle = True
            continue
        if stripped.startswith("#### "):
            doc.add_heading(strip_markdown(stripped[5:]), level=3)
            continue
        if stripped.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            rows = _parse_table_rows(table_lines)
            table_no += 1
            _add_table_docx(doc, rows, table_caption)
            table_caption = None
            if table_no == 2 and not added_dependencies:
                figure_no += 1
                _add_figure_docx(doc, "dependencies", figure_no)
                added_dependencies = True
            skip_until = i - 1
            continue
        if stripped.startswith("!["):
            figure_key = _markdown_figure_key(stripped)
            if figure_key:
                figure_no += 1
                _add_figure_docx(doc, figure_key, figure_no)
            continue
        if stripped.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(.25)
            p.paragraph_format.right_indent = Inches(.25)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            run = p.add_run(strip_markdown(stripped.lstrip("> ").strip()))
            run.italic = True
            run.font.color.rgb = RGBColor.from_string(MUTED.lstrip("#").upper())
            continue
        if stripped.startswith("**Table ") and "**" in stripped[2:]:
            table_caption = strip_markdown(stripped)
            if "Table 2 caption" in table_caption and not added_dependencies:
                figure_no += 1
                _add_figure_docx(doc, "dependencies", figure_no)
                added_dependencies = True
            continue
        if re.match(r"[-*]\s+", stripped):
            p = doc.add_paragraph(style="List Bullet")
            _inline_docx(p, re.sub(r"^[-*]\s+", "", stripped))
            while i + 1 < len(lines) and re.match(r"\s*[-*]\s+", lines[i + 1]):
                i += 1
                p = doc.add_paragraph(style="List Bullet")
                _inline_docx(p, re.sub(r"^\s*[-*]\s+", "", lines[i].strip()))
            skip_until = i
            continue
        numbered = re.match(r"\d+\.\s+(.*)", stripped)
        if numbered:
            p = doc.add_paragraph(style="List Number")
            _inline_docx(p, numbered.group(1))
            while i + 1 < len(lines) and re.match(r"\s*\d+\.\s+", lines[i + 1]):
                i += 1
                p = doc.add_paragraph(style="List Number")
                _inline_docx(p, re.sub(r"^\s*\d+\.\s+", "", lines[i].strip()))
            skip_until = i
            continue
        p = doc.add_paragraph()
        _inline_docx(p, stripped)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if len(stripped) > 160:
            p.paragraph_format.first_line_indent = Inches(.22)

    add_evidence_appendix(doc)
    settings = doc.settings._element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)
    doc.core_properties.title = "Operational Resilience Framework for a Payment Institution"
    doc.core_properties.subject = "P4.2 academic case study: DORA, third-party risk and resilience lab"
    doc.core_properties.author = "Wejden Cherif; Maram Rabboudi"
    doc.core_properties.keywords = "DORA, operational resilience, payment institution, MedPay"
    doc.save(OUTPUT_DOCX)


def main():
    build_figures()
    OUTPUT_TEX.write_text(generate_latex(), encoding="utf-8")
    build_docx()
    print(f"Created DOCX: {OUTPUT_DOCX}")
    print(f"Created LaTeX source: {OUTPUT_TEX}")
    print(f"Created report figures in: {FIGURES}")


if __name__ == "__main__":
    main()
