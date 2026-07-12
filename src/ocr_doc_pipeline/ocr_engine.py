"""OCR via the Tesseract CLI (TSV output, so we get per-word confidence — not
just text). Shelled out as a list of args, never shell=True."""
from __future__ import annotations

import subprocess
from pathlib import Path

_SUBPROCESS_TIMEOUT_SECONDS = 120


class OcrError(Exception):
    pass


def ocr_image(image_path: Path) -> tuple[str, float]:
    """Returns (text, mean_word_confidence). Confidence is tesseract's own 0-100
    scale, averaged over words tesseract considered actual words (confidence >= 0;
    tesseract emits -1 for non-text regions, which must be excluded from the mean
    rather than dragging it down as if it were a low-confidence word)."""
    assert image_path.exists(), f"image not found: {image_path}"

    result = subprocess.run(
        ["tesseract", str(image_path), "stdout", "--psm", "3", "tsv"],
        capture_output=True,
        text=True,
        timeout=_SUBPROCESS_TIMEOUT_SECONDS,
    )
    if result.returncode != 0:
        raise OcrError(f"tesseract failed on {image_path}: {result.stderr.strip()}")

    lines = result.stdout.splitlines()
    if not lines:
        raise OcrError(f"tesseract produced no output for {image_path}")

    header = lines[0].split("\t")
    conf_idx = header.index("conf")
    text_idx = header.index("text")

    words: list[str] = []
    confidences: list[float] = []
    for line in lines[1:]:
        fields = line.split("\t")
        if len(fields) <= max(conf_idx, text_idx):
            continue
        conf = float(fields[conf_idx])
        word = fields[text_idx].strip()
        if conf < 0 or not word:
            continue  # -1 means "not a word" (line/block/para markers), not zero confidence
        words.append(word)
        confidences.append(conf)

    text = " ".join(words)
    mean_confidence = sum(confidences) / len(confidences) if confidences else 0.0
    return text, mean_confidence
