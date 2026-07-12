"""Builds a synthetic 'scanned' PDF (rendered text -> PNG -> PDF) for the
end-to-end smoke test — a real OCR pipeline needs a real image-based PDF input,
not just a copy-paste text PDF, or it wouldn't be testing OCR at all."""
from __future__ import annotations

import sys
from pathlib import Path

import img2pdf
from PIL import Image, ImageDraw, ImageFont


def make_fixture_pdf(output_path: Path, lines: list[str]) -> None:
    img = Image.new("RGB", (1700, 2200), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=48)
    y = 100
    for line in lines:
        draw.text((100, y), line, fill="black", font=font)
        y += 80

    png_path = output_path.with_suffix(".png")
    img.save(png_path)
    output_path.write_bytes(img2pdf.convert(str(png_path)))


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("fixtures/sample_scan.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)
    make_fixture_pdf(
        out,
        [
            "INVOICE NUMBER 48213",
            "Bill To: Acme Testing Corporation",
            "Amount Due: 1042 dollars and 50 cents",
            "Thank you for your business",
        ],
    )
    print(f"Wrote {out}")
