# ocr-doc-pipeline

Converts a scanned (image-based) PDF into a searchable PDF, DOCX, TXT, and
Markdown — plus a QA report flagging any page whose OCR confidence is too low
to trust without a human looking at it.

Built as a portfolio piece for OCR/document-conversion job specs: scanned PDF in,
multiple clean output formats out, with an explicit quality gate rather than
silently trusting whatever Tesseract produces.

## Architecture

```
src/ocr_doc_pipeline/
  models.py                # PageResult/DocumentResult — frozen, validates page
                              # ordering and the 0-100 confidence range at construction
  pdf_to_images.py            # renders PDF pages to PNG via Poppler's pdftoppm/pdfinfo
                                # CLIs (subprocess, list args, never shell=True)
  ocr_engine.py                  # runs Tesseract in TSV mode to get per-word confidence,
                                    # not just text
  pipeline.py                       # orchestrates render -> OCR; both are injected
                                       # callables so unit tests need neither tool installed
  exporters/
    txt_exporter.py, md_exporter.py, docx_exporter.py    # atomic writes (tmp + os.replace)
    searchable_pdf_exporter.py                              # Tesseract's own per-page
                                                                # PDF text-layer output,
                                                                # merged via pypdf
  qa.py                               # confidence-threshold report: which pages need review
  cli.py                                # single `ocr-doc-pipeline in.pdf` entry point
tests/                                    # pipeline/models/exporters run with injected
                                            # fakes — no network, no subprocess
  test_integration_real_ocr.py                # the one test that shells out to the real
                                                 # pdftoppm/tesseract CLIs against a
                                                 # generated fixture PDF
scripts/make_fixture_pdf.py                       # builds a synthetic "scanned" PDF
                                                     # (rendered text -> PNG -> PDF) for
                                                     # the real-OCR test and manual runs
```

**Design choices, and why:**

- **Confidence is tracked per page, not just overall.** `PageResult.mean_confidence`
  comes from Tesseract's own TSV word-confidence output (0-100 scale). Tesseract
  emits `-1` for non-text regions (lines, blocks, paragraphs) — these are excluded
  from the mean rather than dragging it down as if they were low-confidence words,
  which would make every single page look worse than it actually OCR'd.
- **A QA report is a first-class output, not an afterthought.** `qa.py` flags any
  page below the confidence threshold by name — the point of measuring confidence
  is to say when OCR *shouldn't* be trusted, not just to produce a number nobody
  reads.
- **The searchable-PDF exporter needs the same images OCR ran against, not a
  second re-render.** `pipeline.run_ocr_pipeline()` accepts an optional
  `image_dir`; when given, it doesn't clean up the rendered images afterward, so
  the CLI can pass those same images straight into
  `searchable_pdf_exporter.export_searchable_pdf()` without rendering the PDF
  twice.
- **All subprocess calls are shelled out as argument lists, never
  `shell=True`.** A PDF filename with a space or a shell metacharacter in it can
  never be interpreted as shell syntax.
- **All file exports are atomic** (`tmp` path + `os.replace`) — a crash mid-write
  can never leave a half-written `.docx`/`.txt`/`.md` at the real output path.
- **Both render and OCR are injected callables in the pipeline**, so the entire
  unit test suite (models, pipeline orchestration, exporters, QA report) runs
  with zero external tool dependencies. A separate, explicitly-marked integration
  test (`test_integration_real_ocr.py`) is the only one that shells out to real
  Poppler/Tesseract, and it skips cleanly if those aren't installed rather than
  failing the whole suite.

## Install & run

Requires Poppler (`pdftoppm`, `pdfinfo`) and Tesseract OCR installed as system
binaries (this was built and tested against Tesseract 5.5 and Poppler via
Homebrew on macOS).

```bash
brew install poppler tesseract   # or your OS's package manager

python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest tests/ -q          # 17 tests: 15 offline + 2 real-OCR integration

.venv/bin/python scripts/make_fixture_pdf.py fixtures/sample_scan.pdf   # or use your own PDF
.venv/bin/ocr-doc-pipeline fixtures/sample_scan.pdf --output-dir output/
# -> output/sample_scan.{txt,md,docx}, output/sample_scan_searchable.pdf,
#    output/sample_scan_qa_report.md
```

## Status

All four export formats and the QA confidence report are implemented and
verified end-to-end against a real generated scan (OCR text matched the source
exactly; the searchable PDF's text layer was confirmed extractable via
`pdftotext`). Not yet implemented: a language-pack selector (currently
English-only, per the Homebrew Tesseract default) and a batch/directory mode
for converting many PDFs in one run.
