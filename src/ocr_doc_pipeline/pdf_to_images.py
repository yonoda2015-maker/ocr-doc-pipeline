"""Renders PDF pages to PNG via Poppler's `pdftoppm`/`pdfinfo` CLIs. Always invoked
as a list (never shell=True) so a filename can never be interpreted as shell syntax."""
from __future__ import annotations

import subprocess
from pathlib import Path

_MAX_PAGES = 500
_SUBPROCESS_TIMEOUT_SECONDS = 300


class PdfRenderError(Exception):
    pass


def page_count(pdf_path: Path) -> int:
    result = subprocess.run(
        ["pdfinfo", str(pdf_path)],
        capture_output=True,
        text=True,
        timeout=_SUBPROCESS_TIMEOUT_SECONDS,
    )
    if result.returncode != 0:
        raise PdfRenderError(f"pdfinfo failed: {result.stderr.strip()}")
    for line in result.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise PdfRenderError(f"pdfinfo output missing 'Pages:' line: {result.stdout!r}")


def render_pages(pdf_path: Path, output_dir: Path, dpi: int = 300) -> list[Path]:
    """Returns PNG paths in page order, 1-indexed filenames (`page-1.png`, ...)."""
    assert pdf_path.exists(), f"PDF not found: {pdf_path}"
    assert output_dir.exists(), f"output dir must exist: {output_dir}"
    assert 72 <= dpi <= 1200, f"dpi out of sane range: {dpi}"

    n_pages = page_count(pdf_path)
    if n_pages > _MAX_PAGES:
        raise PdfRenderError(f"{n_pages} pages exceeds the {_MAX_PAGES}-page ceiling")

    prefix = output_dir / "page"
    result = subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), str(pdf_path), str(prefix)],
        capture_output=True,
        text=True,
        timeout=_SUBPROCESS_TIMEOUT_SECONDS,
    )
    if result.returncode != 0:
        raise PdfRenderError(f"pdftoppm failed: {result.stderr.strip()}")

    pages = sorted(output_dir.glob("page-*.png"))
    assert len(pages) == n_pages, (
        f"pdftoppm produced {len(pages)} images but pdfinfo reported {n_pages} pages"
    )
    return pages
