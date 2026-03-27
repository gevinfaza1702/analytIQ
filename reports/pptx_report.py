"""
Universal Analytics AI - PowerPoint Report Generator
Generates professional PPTX presentations using python-pptx.
"""

import os
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from config import APP_NAME, DATA_DIR


# ---- Color Scheme (Dark Professional) ----
COLOR_BG_DARK = RGBColor(0x1A, 0x1A, 0x2E)
COLOR_BG_MID = RGBColor(0x16, 0x21, 0x3E)
COLOR_ACCENT = RGBColor(0x0F, 0x34, 0x60)
COLOR_HIGHLIGHT = RGBColor(0x53, 0x3C, 0xA6)
COLOR_TEXT_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_TEXT_LIGHT = RGBColor(0xCC, 0xCC, 0xCC)
COLOR_TEXT_ACCENT = RGBColor(0x72, 0x9E, 0xFF)


def generate_pptx_report(
    analysis_results: dict,
    filename: str = None,
    data_overview: str = "",
) -> str:
    """
    Generate a professional PowerPoint report from analysis results.

    Args:
        analysis_results: dict with keys: analysis, insights, strategy, report
        filename: output filename (auto-generated if None)
        data_overview: short description of the data source

    Returns:
        Path to the generated PPTX file
    """
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"analytics_report_{timestamp}.pptx"

    output_path = os.path.join(DATA_DIR, filename)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # ---- Slide 1: Title ----
    _add_title_slide(prs, data_overview)

    # ---- Slide 2: Executive Summary ----
    if analysis_results.get("report"):
        _add_content_slide(
            prs,
            "📋 Executive Summary",
            analysis_results["report"],
        )

    # ---- Slide 3: Data Analysis ----
    if analysis_results.get("analysis"):
        _add_content_slide(
            prs,
            "📊 Data Analysis",
            analysis_results["analysis"],
        )

    # ---- Slide 4: Business Insights ----
    if analysis_results.get("insights"):
        _add_content_slide(
            prs,
            "💡 Key Business Insights",
            analysis_results["insights"],
        )

    # ---- Slide 5: Strategic Recommendations ----
    if analysis_results.get("strategy"):
        _add_content_slide(
            prs,
            "🎯 Strategic Recommendations",
            analysis_results["strategy"],
        )

    # ---- Slide 6: Closing ----
    _add_closing_slide(prs)

    prs.save(output_path)
    return output_path


def _set_slide_bg(slide, color: RGBColor):
    """Set slide background to a solid color."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_title_slide(prs: Presentation, data_overview: str):
    """Create a dark-themed title slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    _set_slide_bg(slide, COLOR_BG_DARK)

    # Title
    txBox = slide.shapes.add_textbox(
        Inches(1), Inches(2), Inches(11.333), Inches(1.5)
    )
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f"🧠 {APP_NAME}"
    p.font.size = Pt(40)
    p.font.color.rgb = COLOR_TEXT_WHITE
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER

    # Subtitle
    txBox2 = slide.shapes.add_textbox(
        Inches(1), Inches(3.5), Inches(11.333), Inches(1)
    )
    tf2 = txBox2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    p2.text = "Autonomous Data Analysis Report"
    p2.font.size = Pt(22)
    p2.font.color.rgb = COLOR_TEXT_ACCENT
    p2.alignment = PP_ALIGN.CENTER

    # Date and data source
    txBox3 = slide.shapes.add_textbox(
        Inches(1), Inches(5), Inches(11.333), Inches(1)
    )
    tf3 = txBox3.text_frame
    tf3.word_wrap = True
    date_str = datetime.now().strftime("%B %d, %Y")
    info_text = f"Generated: {date_str}"
    if data_overview:
        info_text += f"  |  Data: {data_overview}"

    p3 = tf3.paragraphs[0]
    p3.text = info_text
    p3.font.size = Pt(14)
    p3.font.color.rgb = COLOR_TEXT_LIGHT
    p3.alignment = PP_ALIGN.CENTER


def _add_content_slide(prs: Presentation, title: str, content: str):
    """
    Add a content slide with a title and body text.
    Splits long content across multiple slides.
    """
    max_chars_per_slide = 1500
    chunks = _split_text(content, max_chars_per_slide)

    for i, chunk in enumerate(chunks):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        _set_slide_bg(slide, COLOR_BG_MID)

        # Title bar
        slide_title = title
        if len(chunks) > 1:
            slide_title += f" ({i + 1}/{len(chunks)})"

        txBox = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.3), Inches(12.333), Inches(0.8)
        )
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = slide_title
        p.font.size = Pt(28)
        p.font.color.rgb = COLOR_TEXT_WHITE
        p.font.bold = True

        # Accent line
        line = slide.shapes.add_shape(
            1, Inches(0.5), Inches(1.15), Inches(12.333), Inches(0.03)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = COLOR_HIGHLIGHT
        line.line.fill.background()

        # Body content
        txBox2 = slide.shapes.add_textbox(
            Inches(0.5), Inches(1.4), Inches(12.333), Inches(5.5)
        )
        tf2 = txBox2.text_frame
        tf2.word_wrap = True

        # Clean up content and split into paragraphs
        lines = chunk.strip().split("\n")
        for j, line_text in enumerate(lines):
            line_text = line_text.strip()
            if not line_text:
                continue

            # Clean markdown
            line_text = line_text.replace("**", "").replace("*", "")
            is_heading = line_text.startswith("#")
            line_text = line_text.lstrip("#").strip()

            if j == 0:
                p = tf2.paragraphs[0]
            else:
                p = tf2.add_paragraph()

            p.text = line_text
            p.space_after = Pt(4)

            if is_heading:
                p.font.size = Pt(16)
                p.font.color.rgb = COLOR_TEXT_ACCENT
                p.font.bold = True
            else:
                p.font.size = Pt(12)
                p.font.color.rgb = COLOR_TEXT_LIGHT


def _add_closing_slide(prs: Presentation):
    """Add a closing slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(slide, COLOR_BG_DARK)

    txBox = slide.shapes.add_textbox(
        Inches(1), Inches(2.5), Inches(11.333), Inches(1.5)
    )
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Thank You"
    p.font.size = Pt(44)
    p.font.color.rgb = COLOR_TEXT_WHITE
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER

    txBox2 = slide.shapes.add_textbox(
        Inches(1), Inches(4), Inches(11.333), Inches(1)
    )
    tf2 = txBox2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    p2.text = f"Powered by {APP_NAME} 🧠"
    p2.font.size = Pt(18)
    p2.font.color.rgb = COLOR_TEXT_ACCENT
    p2.alignment = PP_ALIGN.CENTER


def _split_text(text: str, max_chars: int) -> list[str]:
    """Split long text into chunks at paragraph boundaries."""
    if len(text) <= max_chars:
        return [text]

    chunks = []
    current_chunk = ""
    paragraphs = text.split("\n\n")

    for para in paragraphs:
        if len(current_chunk) + len(para) + 2 > max_chars and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = para
        else:
            current_chunk += "\n\n" + para if current_chunk else para

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks if chunks else [text]
