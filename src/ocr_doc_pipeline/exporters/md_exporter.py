"""Markdown export: one `## Page N` heading per page, so a reviewer can jump to
the page a given paragraph came from."""
from __future__ import annotations

import os
from pathlib import Path

from ocr_doc_pipeline.models import DocumentResult


def export_md(document: DocumentResult, output_path: Path) -> None:
    lines = [f"# {Path(document.source_path).name}", ""]
    for page in document.pages:
        lines.append(f"## Page {page.page_number}")
        if page.is_low_confidence:
            lines.append(f"> ⚠ low OCR confidence ({page.mean_confidence:.1f}%) — verify manually")
        lines.append("")
        lines.append(page.text)
        lines.append("")

    tmp_path = output_path.with_suffix(output_path.suffix + ".tmp")
    tmp_path.write_text("\n".join(lines), encoding="utf-8")
    os.replace(tmp_path, output_path)
