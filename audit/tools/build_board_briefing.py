"""Build the 11-slide P4.2 board briefing; requires the optional python-pptx package."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "deliverables" / "P4.2" / "board-briefing.pptx"
NAVY = RGBColor(23, 43, 77)
TEAL = RGBColor(22, 125, 141)
CORAL = RGBColor(198, 90, 67)
PALE = RGBColor(245, 248, 250)
MUTED = RGBColor(82, 101, 122)
WHITE = RGBColor(255, 255, 255)

SLIDES = [
    ("Decision sought", [
        "Approve one operational-resilience framework built on the existing ISMS and continuity plans.",
        "Sponsor function owners, DORA register work, and a 12-month evidence-led roadmap.",
        "Confirm that all thresholds in this draft are provisional.",
    ], "Board action: name owners and authorize evidence gathering."),
    ("MedPay and the regulatory driver", [
        "Fictional institution: 40 banks, 15,000 merchants, card and instant payments, planned EU expansion.",
        "DORA applies from 17 January 2025.",
        "Resilience perimeter includes data centres, payment networks, HSM, cloud fraud scoring and fourth parties.",
    ], "Scope and legal-entity obligations require Compliance/Legal confirmation."),
    ("Four functions prioritized", [
        "Card authorisation and instant payments.",
        "Clearing and settlement.",
        "Merchant portal as an important supporting service.",
        "Dependencies and supplier shares in the lab are synthetic examples only.",
    ], "Start with customer, bank, merchant, settlement-cutoff and market-stability harm."),
    ("Proposed impact tolerances", [
        "Card authorisation: 15 minutes.",
        "Instant payments: 2 minutes.",
        "Clearing and settlement: 4 hours before settlement cut-off.",
        "Merchant portal: 8 hours.",
        "These are proposals, not measured capabilities or approved limits.",
    ], "Ask service owners and the board to validate against BIA evidence."),
    ("DORA pillar gap snapshot", [
        "ICT risk management: framework and evidence not supplied.",
        "Incident management/reporting and resilience testing: no MedPay evidence supplied.",
        "Third-party risk: critical providers noted in the case; register/contracts/exit evidence not supplied.",
        "Information sharing: no decision or participation evidence supplied.",
    ], "Not evidenced does not mean a control is absent."),
    ("Reuse ISO, close DORA-specific gaps", [
        "Reuse ISO 22301 context, BIA, strategies, plans, exercises and performance evaluation.",
        "Reuse ISO/IEC 27001 risk, supplier, cloud, incident and ICT continuity controls.",
        "Add DORA register, classification/reporting, testing, contract, concentration and oversight evidence.",
        "ISO alignment is not automatic DORA compliance.",
    ], "Map evidence to outcomes; do not rely on labels alone."),
    ("Third-party lifecycle and concentration", [
        "Screen criticality before procurement; assess fourth parties and substitutability.",
        "Maintain lifecycle, due-diligence, findings, monitoring and exit-owner data.",
        "The synthetic lab supports CRUD, search and CSV import/export; official RoI format is not implemented.",
        "Synthetic lab flags HSM, network, fraud-scoring and settlement dependencies for review.",
        "Obtain actual supplier, contract, architecture and scheme evidence before adopting findings.",
    ], "Prioritize dependencies that can outlast an approved function tolerance."),
    ("Exit strategy: settlement service", [
        "Define trigger, decision owner and risk approval; preserve and reconcile in-flight payments.",
        "Stage alternate connectivity, data/configuration portability and controlled cutover.",
        "Test rollback, communications, balances and tolerance headroom.",
        "Current design is conceptual; no actual provider or alternate was supplied.",
    ], "No live migration or supplier action is authorized by this case study."),
    ("Technical evidence: limits matter", [
        "Persistent Python/SQLite register with CRUD, validation, search and CSV import/export.",
        "Pandas-backed Flask API and local Streamlit register dashboard, packaged with Docker Compose.",
        "Incident results are training triage, not a DORA classification or notification decision.",
        "Localhost mock measures failure detection and recovery below a five-second demo threshold.",
        "No live payment flow, production code, database recovery, throughput or regulatory filing tested.",
        "RPO/data-loss behavior is not measured; mock nodes have no durable replicated state.",
    ], "A mock failover is not proof of end-to-end operational resilience."),
    ("12-month delivery and governance", [
        "Board/CRO sponsor; COO service owners; CIO/CISO, procurement, compliance and audit roles.",
        "M1–2 validate scope, functions and tolerances; M2–5 register, contracts and incident workflow.",
        "M6–10 recovery and supplier exercises; M10–12 independent assurance and board review.",
        "Prioritize actual tolerance breaches and single-provider exposures.",
    ], "Sequence and dependencies are in roadmap.csv and roadmap-gantt.svg."),
    ("Decisions and next steps", [
        "Name accountable owners; approve BIA and tolerance validation.",
        "Authorize access to institution-specific contracts, architecture, incident and recovery evidence.",
        "Approve controlled test scope separately before any live or supplier-connected exercise.",
        "Team/lecturer: review assumptions, finalize report/slides, present and submit.",
    ], "No production service, external account, or learning platform was accessed."),
]


def add_text(slide, text, x, y, w, h, size, color, bold=False):
    box = slide.shapes.add_textbox(x, y, w, h)
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.font.name = "Aptos"
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
    return box


def main():
    presentation = Presentation()
    presentation.slide_width = Inches(13.333)
    presentation.slide_height = Inches(7.5)
    blank = presentation.slide_layouts[6]

    for index, (title, bullets, takeaway) in enumerate(SLIDES, start=1):
        slide = presentation.slides.add_slide(blank)
        background = slide.background.fill
        background.solid()
        background.fore_color.rgb = NAVY if index == 1 else PALE

        if index == 1:
            add_text(slide, "P4.2  /  MEDPAY CASE STUDY", Inches(0.75), Inches(0.65),
                     Inches(10), Inches(0.45), 15, TEAL, True)
            add_text(slide, title, Inches(0.75), Inches(1.45), Inches(10.8),
                     Inches(1.1), 34, WHITE, True)
            add_text(slide, "Operational resilience framework", Inches(0.75), Inches(2.6),
                     Inches(10), Inches(0.65), 24, RGBColor(202, 221, 231), False)
            accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75),
                                            Inches(3.55), Inches(0.12), Inches(1.8))
            accent.fill.solid()
            accent.fill.fore_color.rgb = CORAL
            accent.line.fill.background()
            for bullet_index, bullet in enumerate(bullets):
                bullet_y = Inches(3.55 + bullet_index * 0.62)
                marker = slide.shapes.add_shape(
                    MSO_SHAPE.OVAL, Inches(1.1), bullet_y + Inches(0.17),
                    Inches(0.11), Inches(0.11)
                )
                marker.fill.solid()
                marker.fill.fore_color.rgb = TEAL
                marker.line.fill.background()
                add_text(slide, bullet, Inches(1.38), bullet_y,
                         Inches(10.4), Inches(0.48), 18, WHITE, False)
            add_text(slide, "Draft for academic review  •  29 November 2026",
                     Inches(0.75), Inches(6.6), Inches(10), Inches(0.35), 12,
                     RGBColor(202, 221, 231), False)
        else:
            add_text(slide, f"FIELD NOTE  /  {index:02d}", Inches(0.72), Inches(0.38),
                     Inches(5), Inches(0.3), 11, TEAL, True)
            add_text(slide, title, Inches(0.72), Inches(0.8), Inches(11.9),
                     Inches(0.85), 27, NAVY, True)
            y = 1.95
            for bullet in bullets:
                marker = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.9),
                                                Inches(y + 0.12), Inches(0.12), Inches(0.12))
                marker.fill.solid()
                marker.fill.fore_color.rgb = CORAL if "not" in bullet.lower() or "no " in bullet.lower() else TEAL
                marker.line.fill.background()
                add_text(slide, bullet, Inches(1.22), Inches(y), Inches(11.0),
                         Inches(0.63), 18, NAVY, False)
                y += 0.83 if len(bullet) > 102 else 0.72
            callout = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.72),
                                             Inches(6.25), Inches(11.9), Inches(0.65))
            callout.fill.solid()
            callout.fill.fore_color.rgb = WHITE
            callout.line.color.rgb = RGBColor(215, 224, 232)
            frame = callout.text_frame
            frame.clear()
            frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            paragraph = frame.paragraphs[0]
            paragraph.text = takeaway
            paragraph.alignment = PP_ALIGN.LEFT
            paragraph.font.name = "Aptos"
            paragraph.font.size = Pt(13)
            paragraph.font.bold = True
            paragraph.font.color.rgb = NAVY
            add_text(slide, f"FICTIONAL CASE  ·  DRAFT  ·  {index:02d} / {len(SLIDES):02d}  ·  DORA (EU) 2022/2554; see report §9",
                     Inches(0.75), Inches(7.02), Inches(11.9), Inches(0.22), 9, MUTED, False)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(OUTPUT)
    print(f"Created {len(presentation.slides)} slides: {OUTPUT}")


if __name__ == "__main__":
    main()
