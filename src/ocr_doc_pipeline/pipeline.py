"""Orchestrates render -> OCR -> DocumentResult. Both steps are injected callables
so unit tests never shell out to pdftoppm/tesseract."""
from __future__ import annotations

import tempfile
from collections.abc import Callable
from pathlib import Path

from ocr_doc_pipeline.models import DocumentResult, PageResult

Renderer = Callable[[Path, Path], list[Path]]
"""(pdf_path, output_dir) -> ordered list of page image paths."""

OcrFn = Callable[[Path], tuple[str, float]]
"""image_path -> (text, mean_confidence)."""


def run_ocr_pipeline(
    pdf_path: Path, render: Renderer, ocr: OcrFn, image_dir: Path | None = None
) -> tuple[DocumentResult, list[Path]]:
    """Returns (document, image_paths). If `image_dir` is given, rendered page
    images are kept there (caller's responsibility to clean up) — needed by the
    searchable-PDF exporter, which needs the same images OCR just ran against
    rather than re-rendering the PDF a second time."""
    if image_dir is not None:
        image_paths = render(pdf_path, image_dir)
        pages = _ocr_all(image_paths, ocr)
        return DocumentResult(source_path=str(pdf_path), pages=tuple(pages)), image_paths

    with tempfile.TemporaryDirectory(prefix="ocr_doc_pipeline_") as tmp:
        image_paths = render(pdf_path, Path(tmp))
        pages = _ocr_all(image_paths, ocr)
        return DocumentResult(source_path=str(pdf_path), pages=tuple(pages)), []


def _ocr_all(image_paths: list[Path], ocr: OcrFn) -> list[PageResult]:
    assert image_paths, "renderer produced no pages"
    return [
        PageResult(page_number=i, text=text, mean_confidence=confidence)
        for i, (text, confidence) in enumerate(
            (ocr(image_path) for image_path in image_paths), start=1
        )
    ]
