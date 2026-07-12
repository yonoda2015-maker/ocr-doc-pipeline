"""CLI: convert a scanned PDF into searchable PDF + DOCX + TXT + MD, plus a QA report."""
from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from ocr_doc_pipeline.exporters.docx_exporter import export_docx
from ocr_doc_pipeline.exporters.md_exporter import export_md
from ocr_doc_pipeline.exporters.searchable_pdf_exporter import export_searchable_pdf
from ocr_doc_pipeline.exporters.txt_exporter import export_txt
from ocr_doc_pipeline.ocr_engine import ocr_image
from ocr_doc_pipeline.pdf_to_images import render_pages
from ocr_doc_pipeline.pipeline import run_ocr_pipeline
from ocr_doc_pipeline.qa import export_qa_report


def _convert(pdf_path: Path, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = pdf_path.stem

    with tempfile.TemporaryDirectory(prefix="ocr_doc_pipeline_pdf_") as tmp:
        document, image_paths = run_ocr_pipeline(pdf_path, render_pages, ocr_image, Path(tmp))
        export_searchable_pdf(image_paths, output_dir / f"{stem}_searchable.pdf")

    export_txt(document, output_dir / f"{stem}.txt")
    export_md(document, output_dir / f"{stem}.md")
    export_docx(document, output_dir / f"{stem}.docx")
    export_qa_report(document, output_dir / f"{stem}_qa_report.md")

    print(f"Converted {pdf_path} -> {output_dir} ({len(document.pages)} pages, "
          f"{len(document.low_confidence_pages)} flagged for review)")


def main() -> None:
    parser = argparse.ArgumentParser(prog="ocr-doc-pipeline")
    parser.add_argument("pdf_file", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    args = parser.parse_args()
    _convert(args.pdf_file, args.output_dir)


if __name__ == "__main__":
    main()
