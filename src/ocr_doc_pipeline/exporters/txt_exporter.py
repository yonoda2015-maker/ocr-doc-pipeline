"""Plain-text export. Writes atomically — a crash mid-write must never leave a
half-written file at the destination path."""
from __future__ import annotations

import os
from pathlib import Path

from ocr_doc_pipeline.models import DocumentResult


def export_txt(document: DocumentResult, output_path: Path) -> None:
    tmp_path = output_path.with_suffix(output_path.suffix + ".tmp")
    tmp_path.write_text(document.full_text, encoding="utf-8")
    os.replace(tmp_path, output_path)  # atomic on the same filesystem
