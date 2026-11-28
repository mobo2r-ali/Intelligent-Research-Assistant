
from datetime import datetime
from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

FONT_REGULAR = Path("/mnt/c/Windows/Fonts/arial.ttf")
FONT_BOLD = Path("/mnt/c/Windows/Fonts/arialbd.ttf")


def _register_fonts():
    if not FONT_REGULAR.exists():
        raise FileNotFoundError(
            f"Regular font not found: {FONT_REGULAR}"
        )

    if not FONT_BOLD.exists():
        raise FileNotFoundError(
            f"Bold font not found: {FONT_BOLD}"
        )

    if "Arial" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont("Arial", str(FONT_REGULAR))
        )

    if "Arial-Bold" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont("Arial-Bold", str(FONT_BOLD))
        )


def _prepare_text(value):
    text = str(value)
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


def _safe_paragraph(value, style):
    from xml.sax.saxutils import escape

    text = escape(_prepare_text(value))
    return Paragraph(text, style)


def export_pdf(
    records: list[dict],
    output_path: str | Path,
    title: str = "Research Report",
) -> Path:
    """
    Export research records to a formatted PDF report.

    Supports Persian and English text.
    """

    if not isinstance(records, list):
        raise TypeError("records must be a list.")

    if not all(isinstance(record, dict) for record in records):
        raise TypeError("Every record must be a dictionary.")

    if not isinstance(title, str):
        raise TypeError("title must be a string.")

    if not title.strip():
        raise ValueError("title cannot be empty.")

    output_path = Path(output_path)

    if output_path.suffix.lower() != ".pdf":
        raise ValueError("Output file must have a .pdf extension.")

    _register_fonts()

    output_path.parent.mkdir(parents=True, exist_ok=True)

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontName="Arial-Bold",
        fontSize=18,
        leading=26,
        textColor=colors.HexColor("#1F4E78"),
        alignment=TA_RIGHT,
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["Normal"],
        fontName="Arial",
        fontSize=10,
        leading=16,
        alignment=TA_RIGHT,
        spaceAfter=5,
    )

    label_style = ParagraphStyle(
        "ReportLabel",
        parent=body_style,
        fontName="Arial-Bold",
        textColor=colors.HexColor("#1F4E78"),
    )

    english_style = ParagraphStyle(
        "ReportEnglish",
        parent=body_style,
        alignment=TA_LEFT,
    )

    story = []

    story.append(
        _safe_paragraph(title, title_style)
    )

    story.append(Spacer(1, 8))

    generated_at = datetime.now().astimezone().strftime(
        "%Y-%m-%d %H:%M:%S %Z"
    )

    story.append(
        _safe_paragraph(
            f"Generated at: {generated_at}",
            english_style,
        )
    )

    story.append(
        _safe_paragraph(
            f"Total records: {len(records)}",
            english_style,
        )
    )

    story.append(Spacer(1, 15))

    if not records:
        story.append(
            _safe_paragraph(
                "No research records available.",
                body_style,
            )
        )

    for index, record in enumerate(records, start=1):
        story.append(
            _safe_paragraph(
                f"Record {index}",
                label_style,
            )
        )

        fields = [
            ("Title", record.get("title")),
            ("Source", record.get("source")),
            ("URL", record.get("url")),
            ("Author", record.get("author")),
            ("Published Date", record.get("published_date")),
            ("Language", record.get("language")),
            ("Relevance Score", record.get("relevance_score")),
            ("Snippet", record.get("snippet")),
        ]

        for label, value in fields:
            if value is not None and value != "":
                story.append(
                    _safe_paragraph(
                        f"{label}: {value}",
                        body_style,
                    )
                )

        story.append(Spacer(1, 10))

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Arial", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawCentredString(
            A4[0] / 2,
            10 * mm,
            f"Page {doc.page}",
        )
        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    return output_path
