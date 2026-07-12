"""QA report: which pages need a human to actually look at them. The point of
tracking confidence isn't to silently accept low-quality OCR — it's to say so."""
from __future__ import annotations

import os
from pathlib import Path

from ocr_doc_pipeline.models import DocumentResult


def build_qa_report(document: DocumentResult) -> str:
    lines = [f"# QA report: {Path(document.source_path).name}", ""]
    lines.append(f"Pages: {len(document.pages)}")
    lines.append(f"Low-confidence pages: {len(document.low_confidence_pages)}")
    lines.append("")

    if document.low_confidence_pages:
        lines.append("## Needs manual review")
        for page in document.low_confidence_pages:
            lines.append(f"- Page {page.page_number}: {page.mean_confidence:.1f}% confidence")
    else:
        lines.append("All pages passed the confidence threshold — no manual review flagged.")

    return "\n".join(lines)


def export_qa_report(document: DocumentResult, output_path: Path) -> None:
    tmp_path = output_path.with_suffix(output_path.suffix + ".tmp")
    tmp_path.write_text(build_qa_report(document), encoding="utf-8")
    os.replace(tmp_path, output_path)
