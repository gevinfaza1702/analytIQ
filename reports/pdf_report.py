"""
Universal Analytics AI - PDF Report Generator
Generates professional PDF reports using ReportLab.
"""

import os
import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, Image
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from config import APP_NAME, DATA_DIR


def generate_pdf_report(
    analysis_results: dict,
    filename: str = None,
    data_overview: str = "",
) -> str:
    """
    Generate a professional PDF report from analysis results.

    Args:
        analysis_results: dict with keys: analysis, insights, strategy, report
        filename: output filename (auto-generated if None)
        data_overview: short data summary for the header

    Returns:
        Path to the generated PDF file
    """
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"analytics_report_{timestamp}.pdf"

    output_path = os.path.join(DATA_DIR, filename)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=25 * mm,
        leftMargin=25 * mm,
        topMargin=30 * mm,
        bottomMargin=25 * mm,
    )

    # Custom styles
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=24,
        spaceAfter=20,
        textColor=colors.HexColor("#1a1a2e"),
        alignment=TA_CENTER,
    )

    subtitle_style = ParagraphStyle(
        "CustomSubtitle",
        parent=styles["Normal"],
        fontSize=12,
        spaceAfter=30,
        textColor=colors.HexColor("#666666"),
        alignment=TA_CENTER,
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading1"],
        fontSize=16,
        spaceBefore=20,
        spaceAfter=10,
        textColor=colors.HexColor("#16213e"),
        borderWidth=1,
        borderColor=colors.HexColor("#0f3460"),
        borderPadding=5,
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        spaceAfter=8,
        alignment=TA_JUSTIFY,
    )

    # Build document content
    elements = []

    # ---- Cover Page ----
    elements.append(Spacer(1, 80))
    elements.append(Paragraph(APP_NAME, title_style))
    elements.append(Paragraph("Autonomous Data Analysis Report", subtitle_style))
    elements.append(
        HRFlowable(
            width="80%", thickness=2, color=colors.HexColor("#0f3460"),
            spaceBefore=10, spaceAfter=20,
        )
    )

    date_str = datetime.now().strftime("%B %d, %Y — %H:%M")
    elements.append(Paragraph(f"Generated on: {date_str}", subtitle_style))

    if data_overview:
        elements.append(Spacer(1, 20))
        elements.append(Paragraph(f"Data Source: {data_overview}", subtitle_style))

    elements.append(PageBreak())

    # ---- Table of Contents ----
    elements.append(Paragraph("Table of Contents", heading_style))
    toc_items = [
        "1. Executive Summary",
        "2. Data Analysis",
        "3. Business Insights",
        "4. Strategic Recommendations",
        "5. Conclusion",
    ]
    for item in toc_items:
        elements.append(Paragraph(item, body_style))
    elements.append(PageBreak())

    # ---- Section: Executive Summary / Full Report ----
    if analysis_results.get("report"):
        elements.append(Paragraph("1. Executive Summary", heading_style))
        _add_text_section(elements, analysis_results["report"], body_style)
        elements.append(PageBreak())

    # ---- Section: Data Analysis ----
    if analysis_results.get("analysis"):
        elements.append(Paragraph("2. Data Analysis", heading_style))
        _add_text_section(elements, analysis_results["analysis"], body_style)
        elements.append(PageBreak())

    # ---- Section: Business Insights ----
    if analysis_results.get("insights"):
        elements.append(Paragraph("3. Business Insights", heading_style))
        _add_text_section(elements, analysis_results["insights"], body_style)
        elements.append(PageBreak())

    # ---- Section: Strategic Recommendations ----
    if analysis_results.get("strategy"):
        elements.append(Paragraph("4. Strategic Recommendations", heading_style))
        _add_text_section(elements, analysis_results["strategy"], body_style)
        elements.append(PageBreak())

    # ---- Conclusion ----
    elements.append(Paragraph("5. Conclusion", heading_style))
    elements.append(
        Paragraph(
            "This report was generated autonomously by Universal Analytics AI "
            "using multi-agent analysis powered by advanced language models. "
            "The insights and strategies presented are data-driven recommendations "
            "that should be validated with domain experts before implementation.",
            body_style,
        )
    )

    # Build PDF
    doc.build(elements)
    return output_path


def _add_text_section(elements: list, text: str, style):
    """Add a text section, splitting by paragraphs for proper formatting."""
    paragraphs = text.split("\n\n")
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        # Handle markdown-style headings
        if para.startswith("###"):
            para = para.lstrip("#").strip()
            heading_sub = ParagraphStyle(
                "SubHeading", parent=style, fontSize=12, fontName="Helvetica-Bold",
                spaceBefore=10, spaceAfter=5,
            )
            elements.append(Paragraph(para, heading_sub))
        elif para.startswith("##"):
            para = para.lstrip("#").strip()
            heading_sub = ParagraphStyle(
                "SubHeading2", parent=style, fontSize=13, fontName="Helvetica-Bold",
                spaceBefore=12, spaceAfter=6,
            )
            elements.append(Paragraph(para, heading_sub))
        elif para.startswith("#"):
            para = para.lstrip("#").strip()
            heading_sub = ParagraphStyle(
                "SubHeading3", parent=style, fontSize=14, fontName="Helvetica-Bold",
                spaceBefore=15, spaceAfter=8,
            )
            elements.append(Paragraph(para, heading_sub))
        else:
            # Clean up markdown bold/italic for ReportLab
            para = para.replace("**", "<b>").replace("*", "<i>")
            # Fix unbalanced tags (simple approach)
            if para.count("<b>") % 2 != 0:
                para = para.replace("<b>", "", 1)
            if para.count("<i>") % 2 != 0:
                para = para.replace("<i>", "", 1)

            try:
                elements.append(Paragraph(para, style))
            except Exception:
                # Fallback: strip all XML/HTML tags
                import re
                clean = re.sub(r"<[^>]+>", "", para)
                elements.append(Paragraph(clean, style))

    elements.append(Spacer(1, 10))
