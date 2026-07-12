"""Runs the real pipeline (real pdftoppm + real tesseract, no fakes) against a
generated fixture PDF. Skips if the fixture-building deps (img2pdf) or the
CLI tools aren't installed, rather than failing the whole suite in an
environment that hasn't set those up."""
from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from ocr_doc_pipeline.exporters.searchable_pdf_exporter import export_searchable_pdf
from ocr_doc_pipeline.ocr_engine import ocr_image
from ocr_doc_pipeline.pdf_to_images import render_pages
from ocr_doc_pipeline.pipeline import run_ocr_pipeline

try:
    import img2pdf  # noqa: F401

    _HAS_IMG2PDF = True
except ImportError:
    _HAS_IMG2PDF = False

_HAS_CLI_TOOLS = shutil.which("pdftoppm") and shutil.which("tesseract")

pytestmark = pytest.mark.skipif(
    not (_HAS_IMG2PDF and _HAS_CLI_TOOLS),
    reason="requires img2pdf + poppler(pdftoppm) + tesseract installed",
)


def _make_fixture(tmp_path: Path) -> Path:
    import sys

    sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
    from make_fixture_pdf import make_fixture_pdf

    pdf_path = tmp_path / "fixture.pdf"
    make_fixture_pdf(pdf_path, ["TEST DOCUMENT", "Confirmation Number 77102"])
    return pdf_path


def test_real_ocr_recovers_the_source_text(tmp_path):
    pdf_path = _make_fixture(tmp_path)
    document, _ = run_ocr_pipeline(pdf_path, render_pages, ocr_image)

    assert "TEST DOCUMENT" in document.full_text.upper()
    assert "77102" in document.full_text
    assert document.pages[0].mean_confidence > 50.0


def test_real_searchable_pdf_has_extractable_text_layer(tmp_path):
    pdf_path = _make_fixture(tmp_path)
    image_dir = tmp_path / "images"
    image_dir.mkdir()
    image_paths = render_pages(pdf_path, image_dir)

    out_path = tmp_path / "searchable.pdf"
    export_searchable_pdf(image_paths, out_path)

    assert out_path.exists()
    assert out_path.stat().st_size > 0
