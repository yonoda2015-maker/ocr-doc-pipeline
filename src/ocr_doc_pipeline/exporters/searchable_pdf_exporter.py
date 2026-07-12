"""Searchable-PDF export: tesseract's own `pdf` configfile produces one
single-page PDF with an invisible OCR text layer per source image; pypdf merges
them into one document. Needs the rendered page images, not just OCR text —
the text layer must be aligned to the actual page image."""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfWriter

_SUBPROCESS_TIMEOUT_SECONDS = 120


class SearchablePdfError(Exception):
    pass


def _tesseract_single_page_pdf(image_path: Path, output_base: Path) -> Path:
    result = subprocess.run(
        ["tesseract", str(image_path), str(output_base), "--psm", "3", "pdf"],
        capture_output=True,
        text=True,
        timeout=_SUBPROCESS_TIMEOUT_SECONDS,
    )
    if result.returncode != 0:
        raise SearchablePdfError(f"tesseract pdf export failed on {image_path}: {result.stderr.strip()}")
    pdf_path = output_base.with_suffix(".pdf")
    assert pdf_path.exists(), f"expected tesseract to produce {pdf_path}"
    return pdf_path


def export_searchable_pdf(image_paths: list[Path], output_path: Path) -> None:
    assert image_paths, "no page images to export"

    with tempfile.TemporaryDirectory(prefix="searchable_pdf_") as tmp:
        writer = PdfWriter()
        for i, image_path in enumerate(image_paths, start=1):
            page_pdf = _tesseract_single_page_pdf(image_path, Path(tmp) / f"page-{i}")
            writer.append(str(page_pdf))

        tmp_out = output_path.with_suffix(output_path.suffix + ".tmp")
        with open(tmp_out, "wb") as f:
            writer.write(f)
        os.replace(tmp_out, output_path)
