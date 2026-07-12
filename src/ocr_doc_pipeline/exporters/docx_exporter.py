"""DOCX export via python-docx. One page-break-separated section per source page."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

import docx

from ocr_doc_pipeline.models import DocumentResult


def export_docx(document: DocumentResult, output_path: Path) -> None:
    doc = docx.Document()
    for i, page in enumerate(document.pages):
        if i > 0:
            doc.add_page_break()
        doc.add_heading(f"Page {page.page_number}", level=2)
        if page.is_low_confidence:
            doc.add_paragraph(
                f"⚠ Low OCR confidence ({page.mean_confidence:.1f}%) — verify manually"
            )
        doc.add_paragraph(page.text)

    fd, tmp_name = tempfile.mkstemp(suffix=".docx", dir=output_path.parent)
    os.close(fd)
    doc.save(tmp_name)
    os.replace(tmp_name, output_path)
