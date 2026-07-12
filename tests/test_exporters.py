import docx

from ocr_doc_pipeline.exporters.docx_exporter import export_docx
from ocr_doc_pipeline.exporters.md_exporter import export_md
from ocr_doc_pipeline.exporters.txt_exporter import export_txt
from ocr_doc_pipeline.models import DocumentResult, PageResult
from ocr_doc_pipeline.qa import build_qa_report, export_qa_report


def _doc():
    return DocumentResult(
        source_path="report.pdf",
        pages=(
            PageResult(page_number=1, text="Hello world", mean_confidence=95.0),
            PageResult(page_number=2, text="Blurry page", mean_confidence=30.0),
        ),
    )


def test_txt_export_writes_full_text(tmp_path):
    out = tmp_path / "out.txt"
    export_txt(_doc(), out)
    content = out.read_text()
    assert "Hello world" in content
    assert "Blurry page" in content


def test_md_export_includes_page_headings_and_warning(tmp_path):
    out = tmp_path / "out.md"
    export_md(_doc(), out)
    content = out.read_text()
    assert "## Page 1" in content
    assert "## Page 2" in content
    assert "low OCR confidence" in content
    assert "30.0%" in content


def test_docx_export_produces_readable_document(tmp_path):
    out = tmp_path / "out.docx"
    export_docx(_doc(), out)
    assert out.exists()
    doc = docx.Document(str(out))
    all_text = "\n".join(p.text for p in doc.paragraphs)
    assert "Hello world" in all_text
    assert "Blurry page" in all_text


def test_qa_report_flags_low_confidence_page():
    report = build_qa_report(_doc())
    assert "Page 2" in report
    assert "Needs manual review" in report


def test_qa_report_clean_when_all_pages_pass():
    clean_doc = DocumentResult(
        source_path="clean.pdf",
        pages=(PageResult(page_number=1, text="ok", mean_confidence=99.0),),
    )
    report = build_qa_report(clean_doc)
    assert "no manual review flagged" in report


def test_export_qa_report_writes_file(tmp_path):
    out = tmp_path / "qa.md"
    export_qa_report(_doc(), out)
    assert out.exists()
    assert "Page 2" in out.read_text()
