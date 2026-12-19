"""Check geometry in Chromium and verify the actual PDF produced by the export."""
from pathlib import Path
from unicodedata import normalize

from pypdf import PdfReader


def compact(text):
    # Chrome can emit ligatures and split words across PDF text runs.
    return "".join(c for c in normalize("NFKC", text).lower() if c.isalnum())


def check_layout(page, output):
    page.emulate_media(media="print")
    page.evaluate("document.fonts.ready")
    result = page.evaluate(Path(__file__).with_suffix(".js").read_text())
    issues = result["issues"]
    slides = result["slides"]
    pages = PdfReader(output).pages
    if not slides or len(pages) != len(slides):
        issues.append(f"Expected one PDF page per slide, got {len(pages)} for {len(slides)} slides")
    for index, (slide, pdf_page) in enumerate(zip(slides, pages), 1):
        box = pdf_page.mediabox
        if abs(float(box.width / box.height) - 16 / 9) > 0.01:
            issues.append(f"Page {index} is not 16:9")
        title = slide["title"]
        printed = compact(pdf_page.extract_text())
        if title and compact(title) not in printed:
            issues.append(f"Page {index} missing expected title: {title}")
        # During pagination Chromium may switch breakpoints and clip entire
        # cards even though the pre-print layout fits in the viewport.
        missing = [
            word for word in slide["text"].split()
            if len(compact(word)) >= 4 and compact(word) not in printed
        ]
        if missing:
            issues.append(f"Page {index} missing text in PDF, including {' '.join(missing[:5])}")
    if issues:
        raise AssertionError("\n".join(dict.fromkeys(issues)))
    print(f"Layout checks passed for {len(pages)} PDF pages")
