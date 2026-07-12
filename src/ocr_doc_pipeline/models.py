"""Core data types. Frozen dataclasses so a DocumentResult can't be assembled
with an internally-inconsistent page count or a page missing its confidence."""
from __future__ import annotations

from dataclasses import dataclass

_MAX_PAGES_PER_DOCUMENT = 500  # a document over this is almost certainly the wrong input
_LOW_CONFIDENCE_THRESHOLD = 60.0  # tesseract's own 0-100 mean-word-confidence scale


@dataclass(frozen=True, slots=True)
class PageResult:
    page_number: int
    text: str
    mean_confidence: float

    def __post_init__(self) -> None:
        assert self.page_number >= 1, "page_number is 1-indexed"
        assert 0.0 <= self.mean_confidence <= 100.0, "confidence must be a 0-100 percentage"

    @property
    def is_low_confidence(self) -> bool:
        return self.mean_confidence < _LOW_CONFIDENCE_THRESHOLD


@dataclass(frozen=True, slots=True)
class DocumentResult:
    source_path: str
    pages: tuple[PageResult, ...]

    def __post_init__(self) -> None:
        assert self.source_path, "source_path must not be empty"
        assert self.pages, "a document must have at least one page"
        assert len(self.pages) <= _MAX_PAGES_PER_DOCUMENT, (
            f"{len(self.pages)} pages exceeds the {_MAX_PAGES_PER_DOCUMENT}-page ceiling"
        )
        page_numbers = [p.page_number for p in self.pages]
        assert page_numbers == sorted(page_numbers), "pages must be in order"
        assert len(set(page_numbers)) == len(page_numbers), "duplicate page_number"

    @property
    def full_text(self) -> str:
        return "\n\n".join(p.text for p in self.pages)

    @property
    def low_confidence_pages(self) -> tuple[PageResult, ...]:
        return tuple(p for p in self.pages if p.is_low_confidence)
