"""
Universal Analytics AI - File Parser Module
Handles parsing of various file formats: CSV, Excel, PDF, Word, PowerPoint.
Returns structured data (DataFrame for tabular, text for documents).
"""

import os
import pandas as pd
import pdfplumber
from docx import Document as DocxDocument
from pptx import Presentation


def parse_csv(file_path: str) -> pd.DataFrame:
    """Parse CSV file and return a pandas DataFrame."""
    try:
        df = pd.read_csv(file_path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(file_path, encoding="latin-1")
    return df


def parse_excel(file_path: str) -> dict[str, pd.DataFrame]:
    """
    Parse Excel file and return dict of sheet_name -> DataFrame.
    If only one sheet, returns {"Sheet1": DataFrame}.
    """
    xls = pd.ExcelFile(file_path, engine="openpyxl")
    sheets = {}
    for sheet_name in xls.sheet_names:
        sheets[sheet_name] = pd.read_excel(xls, sheet_name=sheet_name)
    return sheets


def parse_pdf(file_path: str) -> str:
    """Extract all text from a PDF file using pdfplumber."""
    text_parts = []
    with pdfplumber.open(file_path) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"--- Page {i} ---\n{page_text}")

            # Also try to extract tables from PDF
            tables = page.extract_tables()
            for j, table in enumerate(tables, 1):
                if table:
                    text_parts.append(f"\n[Table {j} on Page {i}]")
                    for row in table:
                        cleaned_row = [str(cell) if cell else "" for cell in row]
                        text_parts.append(" | ".join(cleaned_row))

    return "\n\n".join(text_parts) if text_parts else "(No text extracted from PDF)"


def parse_docx(file_path: str) -> str:
    """Extract all text from a Word (.docx) file."""
    doc = DocxDocument(file_path)
    text_parts = []

    for para in doc.paragraphs:
        if para.text.strip():
            text_parts.append(para.text)

    # Also extract text from tables
    for i, table in enumerate(doc.tables, 1):
        text_parts.append(f"\n[Table {i}]")
        for row in table.rows:
            row_text = [cell.text.strip() for cell in row.cells]
            text_parts.append(" | ".join(row_text))

    return "\n".join(text_parts) if text_parts else "(No text extracted from document)"


def parse_pptx(file_path: str) -> str:
    """Extract text from each slide of a PowerPoint (.pptx) file."""
    prs = Presentation(file_path)
    text_parts = []

    for i, slide in enumerate(prs.slides, 1):
        slide_texts = [f"--- Slide {i} ---"]
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    if paragraph.text.strip():
                        slide_texts.append(paragraph.text)

            # Handle tables in slides
            if shape.has_table:
                slide_texts.append("[Table]")
                for row in shape.table.rows:
                    row_text = [cell.text.strip() for cell in row.cells]
                    slide_texts.append(" | ".join(row_text))

        text_parts.append("\n".join(slide_texts))

    return "\n\n".join(text_parts) if text_parts else "(No text extracted from presentation)"


def auto_parse(file_path: str) -> dict:
    """
    Automatically detect file type and parse accordingly.

    Returns:
        dict with keys:
        - "type": "tabular" or "document"
        - "filename": original filename
        - "data": DataFrame (tabular) or str (document)
        - "sheets": dict of DataFrames (only for Excel with multiple sheets)
    """
    ext = os.path.splitext(file_path)[1].lower()
    filename = os.path.basename(file_path)

    if ext == ".csv":
        df = parse_csv(file_path)
        return {
            "type": "tabular",
            "filename": filename,
            "data": df,
            "sheets": None,
        }

    elif ext in (".xlsx", ".xls"):
        sheets = parse_excel(file_path)
        # Use first sheet as primary data
        first_sheet_name = list(sheets.keys())[0]
        return {
            "type": "tabular",
            "filename": filename,
            "data": sheets[first_sheet_name],
            "sheets": sheets if len(sheets) > 1 else None,
        }

    elif ext == ".pdf":
        text = parse_pdf(file_path)
        return {
            "type": "document",
            "filename": filename,
            "data": text,
            "sheets": None,
        }

    elif ext == ".docx":
        text = parse_docx(file_path)
        return {
            "type": "document",
            "filename": filename,
            "data": text,
            "sheets": None,
        }

    elif ext == ".pptx":
        text = parse_pptx(file_path)
        return {
            "type": "document",
            "filename": filename,
            "data": text,
            "sheets": None,
        }

    else:
        raise ValueError(f"Unsupported file format: {ext}")
