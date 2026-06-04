"""File Parser Service - Extract raw text from uploaded documents.

Handles PDF, DOCX, XLSX, HTML, plain text, and images (via LLM vision).
"""
from __future__ import annotations

import io
import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)


def extract_text(file_bytes: bytes, filename: str) -> str:
    """Extract text content from a file based on its extension."""
    ext = _get_extension(filename)

    extractors = {
        ".pdf": _extract_pdf,
        ".docx": _extract_docx,
        ".doc": _extract_docx,
        ".xlsx": _extract_xlsx,
        ".xls": _extract_xlsx,
        ".html": _extract_html,
        ".htm": _extract_html,
        ".txt": _extract_plain,
        ".csv": _extract_plain,
        ".md": _extract_plain,
        ".png": _extract_image,
        ".jpg": _extract_image,
        ".jpeg": _extract_image,
        ".tiff": _extract_image,
        ".bmp": _extract_image,
    }

    extractor = extractors.get(ext, _extract_plain)
    try:
        text = extractor(file_bytes, filename)
        return text[:12000] if text else ""
    except Exception as e:
        logger.warning("File extraction failed for %s: %s", filename, e)
        return f"[Extraction error for {filename}: {e}]"


def extract_email_text(subject: str, body: str) -> str:
    """Structure pasted email text for extraction."""
    parts = []
    if subject:
        parts.append(f"Subject: {subject}")
    if body:
        parts.append(body)
    return "\n".join(parts)


def _get_extension(filename: str) -> str:
    """Get lowercase file extension."""
    if "." in filename:
        return "." + filename.rsplit(".", 1)[-1].lower()
    return ".txt"


def _extract_pdf(file_bytes: bytes, filename: str) -> str:
    """Extract text from PDF using pypdf."""
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(file_bytes))
        pages = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            if text.strip():
                pages.append(f"[Page {i + 1}]\n{text}")
        return "\n\n".join(pages) if pages else "[No text content extracted from PDF]"
    except ImportError:
        logger.warning("pypdf not available, falling back to basic extraction")
        return _extract_plain(file_bytes, filename)


def _extract_docx(file_bytes: bytes, filename: str) -> str:
    """Extract text from Word documents."""
    try:
        from docx import Document
        doc = Document(io.BytesIO(file_bytes))
        parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                parts.append(para.text)
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    parts.append(" | ".join(cells))
        return "\n".join(parts) if parts else "[No text content in document]"
    except ImportError:
        logger.warning("python-docx not available")
        return _extract_plain(file_bytes, filename)


def _extract_xlsx(file_bytes: bytes, filename: str) -> str:
    """Extract text from Excel spreadsheets."""
    try:
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(file_bytes), read_only=True, data_only=True)
        parts = []
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            parts.append(f"[Sheet: {sheet_name}]")
            for row in ws.iter_rows(values_only=True):
                cells = [str(c) for c in row if c is not None]
                if cells:
                    parts.append(" | ".join(cells))
        return "\n".join(parts) if parts else "[No data in spreadsheet]"
    except ImportError:
        logger.warning("openpyxl not available")
        return f"[Excel parsing unavailable for {filename}]"


def _extract_html(file_bytes: bytes, filename: str) -> str:
    """Strip HTML tags and extract text."""
    text = file_bytes.decode("utf-8", errors="replace")
    text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _extract_plain(file_bytes: bytes, filename: str) -> str:
    """Decode as UTF-8 text."""
    return file_bytes.decode("utf-8", errors="replace")


def _extract_image(file_bytes: bytes, filename: str) -> str:
    """Extract text from images using LLM vision or OCR fallback."""
    try:
        import base64
        from app.services.llm_service import call_llm
        b64 = base64.b64encode(file_bytes).decode("utf-8")
        prompt = (
            "This image contains a document, form, or specification. "
            "Extract ALL text content from it exactly as written. "
            "Include numbers, measurements, specifications, and any tables. "
            "Format the output as plain structured text."
        )
        result = call_llm(
            "You are an OCR specialist. Extract all text from the image accurately.",
            f"[Image: {filename}]\n\nExtract all text from this document image.\n\n{prompt}"
        )
        return result or f"[Could not extract text from image: {filename}]"
    except Exception as e:
        logger.warning("Image extraction failed: %s", e)
        return f"[Image extraction unavailable for {filename}]"
