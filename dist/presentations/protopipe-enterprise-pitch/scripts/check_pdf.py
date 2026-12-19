"""Compare the exported PDF against reviewed page images at 96 dpi."""

import argparse
import hashlib
import sys
from contextlib import closing
from pathlib import Path

import pypdfium2 as pdfium

from compare_images import annotate_failures, compare_image

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "tests" / "approved"
DEFAULT_PDF = ROOT / "_site" / "protopipe-enterprise-pitch.pdf"


def raster(page):
    return page.render(scale=96 / 72).to_pil().convert("RGB")


def prepare_reference(pdf, destination):
    # Require a fresh directory so this operation cannot replace an approval.
    destination.mkdir(parents=True, exist_ok=False)
    with closing(pdfium.PdfDocument(pdf)) as document:
        count = len(document)
        for index, page in enumerate(document, 1):
            raster(page).save(destination / f"page-{index:02}.png")
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    (destination / "source.sha256").write_text(digest + "\n")
    print(f"Prepared {count} pages from {pdf} ({digest}) in {destination}")


def check(pdf):
    artifacts = pdf.parent / "pdf-diffs"
    approved_count = len(list(BASELINE.glob("page-*.png")))
    failures = []
    with closing(pdfium.PdfDocument(pdf)) as document:
        count = len(document)
        if not count or count != approved_count:
            failures.append(f"Expected {approved_count} approved pages, received {count}")
        for index, page in enumerate(document, 1):
            reference = BASELINE / f"page-{index:02}.png"
            error = compare_image(raster(page), reference, artifacts)
            if error:
                failures.append(error)
    if failures:
        annotate_failures("PDF", failures)
        sys.exit("\n".join(failures) + f"\nReview PDF differences in {artifacts}")
    print(f"All {count} PDF pages match the approved layout")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, nargs="?")
    parser.add_argument("--prepare", type=Path, help="Write candidate images to a new directory")
    args = parser.parse_args()
    if args.prepare:
        if not args.pdf:
            parser.error("--prepare requires an explicit reviewed PDF")
        prepare_reference(args.pdf, args.prepare)
    else:
        check(args.pdf or DEFAULT_PDF)
