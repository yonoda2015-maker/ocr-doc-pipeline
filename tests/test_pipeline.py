from pathlib import Path

import pytest

from ocr_doc_pipeline.models import DocumentResult
from ocr_doc_pipeline.pipeline import run_ocr_pipeline


def _fake_render(pdf_path: Path, output_dir: Path) -> list[Path]:
    paths = []
    for i in range(1, 4):
        p = output_dir / f"page-{i}.png"
        p.write_bytes(b"")  # content never matters — ocr is faked too
        paths.append(p)
    return paths


def _fake_ocr_factory(confidences):
    calls = {"n": 0}

    def _ocr(image_path: Path) -> tuple[str, float]:
        i = calls["n"]
        calls["n"] += 1
        return f"text for {image_path.name}", confidences[i]

    return _ocr


def test_pipeline_assembles_document_from_injected_render_and_ocr(tmp_path):
    ocr = _fake_ocr_factory([95.0, 90.0, 30.0])
    document, image_paths = run_ocr_pipeline(tmp_path / "in.pdf", _fake_render, ocr)

    assert isinstance(document, DocumentResult)
    assert len(document.pages) == 3
    assert document.pages[0].page_number == 1
    assert document.pages[2].is_low_confidence is True
    assert image_paths == []  # no image_dir given -> temp dir already cleaned up


def test_pipeline_keeps_images_when_image_dir_given(tmp_path):
    ocr = _fake_ocr_factory([95.0, 90.0, 80.0])
    image_dir = tmp_path / "images"
    image_dir.mkdir()
    document, image_paths = run_ocr_pipeline(tmp_path / "in.pdf", _fake_render, ocr, image_dir)

    assert len(image_paths) == 3
    assert all(p.exists() for p in image_paths)  # not cleaned up, unlike the no-image_dir case


def test_pipeline_rejects_renderer_producing_no_pages(tmp_path):
    def empty_render(pdf_path, output_dir):
        return []

    with pytest.raises(AssertionError):
        run_ocr_pipeline(tmp_path / "in.pdf", empty_render, _fake_ocr_factory([]))
