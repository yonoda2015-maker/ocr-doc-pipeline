import pytest

from ocr_doc_pipeline.models import DocumentResult, PageResult


def test_page_result_rejects_out_of_range_confidence():
    with pytest.raises(AssertionError):
        PageResult(page_number=1, text="x", mean_confidence=101.0)
    with pytest.raises(AssertionError):
        PageResult(page_number=1, text="x", mean_confidence=-1.0)


def test_low_confidence_flag():
    low = PageResult(page_number=1, text="x", mean_confidence=40.0)
    high = PageResult(page_number=1, text="x", mean_confidence=90.0)
    assert low.is_low_confidence is True
    assert high.is_low_confidence is False


def test_document_requires_pages_in_order():
    a = PageResult(page_number=2, text="a", mean_confidence=90)
    b = PageResult(page_number=1, text="b", mean_confidence=90)
    with pytest.raises(AssertionError):
        DocumentResult(source_path="x.pdf", pages=(a, b))


def test_document_rejects_duplicate_page_numbers():
    a = PageResult(page_number=1, text="a", mean_confidence=90)
    b = PageResult(page_number=1, text="b", mean_confidence=90)
    with pytest.raises(AssertionError):
        DocumentResult(source_path="x.pdf", pages=(a, b))


def test_full_text_joins_pages():
    doc = DocumentResult(
        source_path="x.pdf",
        pages=(
            PageResult(page_number=1, text="first", mean_confidence=90),
            PageResult(page_number=2, text="second", mean_confidence=90),
        ),
    )
    assert doc.full_text == "first\n\nsecond"


def test_low_confidence_pages_filters_correctly():
    doc = DocumentResult(
        source_path="x.pdf",
        pages=(
            PageResult(page_number=1, text="a", mean_confidence=40),
            PageResult(page_number=2, text="b", mean_confidence=90),
        ),
    )
    assert [p.page_number for p in doc.low_confidence_pages] == [1]
