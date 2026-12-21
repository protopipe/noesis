"""Check the rendered team deck in Chromium and in the exported PDF."""

import argparse
import os
import sys
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
from threading import Thread

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
PDF = SITE / "protopipe-team-frameworks.pdf"

# Keep browser navigation, PDF text checks and screenshot tolerances consistent
# with the Enterprise Pitch, while keeping each deck's images separate.
sys.path.insert(0, str(ROOT.parent / "protopipe-enterprise-pitch" / "scripts"))
from check_layout import check_layout
from check_pdf import prepare_reference
from check_web import SilentHandler, exercise
from compare_images import compare_image


def check_diagrams(page, *, printing=False):
    """Verify the two process maps and keep both timing diagrams stable."""
    if not printing:
        page.wait_for_function("window.Reveal && Reveal.isReady()")
        page.evaluate("Reveal.configure({transition:'none', backgroundTransition:'none'})")
    page.evaluate("document.fonts.ready")
    issues = page.evaluate("""printing => {
        const issues = [];
        const maps = [];
        const slides = Reveal.getSlides();
        const processMaps = document.querySelectorAll('.bpm-stack11 figure');
        if (processMaps.length !== 2 || [...processMaps].some(figure => {
            const image = figure.querySelector('img');
            return !image?.alt || !image.complete || !image.naturalWidth ||
                !figure.querySelector('figcaption')?.textContent.trim();
        })) issues.push('Expected two loaded process maps with captions and text alternatives');
        for (const slide of slides) {
            const diagram = slide.querySelector('.connections');
            if (!diagram) continue;
            if (!printing) Reveal.slide(slides.indexOf(slide));
            const origin = slide.getBoundingClientRect();
            for (const node of diagram.querySelectorAll(':scope > div')) {
                // Measure text only. The arrows intentionally extend beyond each node.
                const box = node.getBoundingClientRect();
                const range = document.createRange();
                const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
                for (let text = walker.nextNode(); text; text = walker.nextNode()) {
                    if (!text.textContent.trim()) continue;
                    range.selectNodeContents(text);
                    for (const r of range.getClientRects()) {
                        if (r.left < box.left - 1 || r.right > box.right + 1 ||
                            r.top < box.top - 1 || r.bottom > box.bottom + 1)
                            issues.push(slide.id + ' overflowing label ' + text.textContent);
                    }
                }
            }
            if (['case-timing-before', 'case-timing-after'].includes(slide.id)) {
                maps.push(Array.from(diagram.children, node => {
                    const r = node.getBoundingClientRect();
                    return [r.left - origin.left, r.top - origin.top, r.width, r.height].map(Math.round);
                }));
            }
        }
        if (maps.length !== 2 || maps[0].length !== 6 || JSON.stringify(maps[0]) !== JSON.stringify(maps[1]))
            issues.push('The three- and five-second constraints must use the same six node positions');
        return issues;
    }""", printing)
    if issues:
        raise AssertionError("\n".join(issues))
    print(f"Diagram checks passed for {'print' if printing else page.viewport_size}")


def check_deck(candidates):
    handler = partial(SilentHandler, directory=str(SITE))
    binary = os.getenv("BROWSER_BIN") or which("google-chrome") or which("chromium")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/presentation/index.html"
        browser = pw.chromium.launch(executable_path=binary)
        web = candidates / "web" if candidates else None
        if web:
            web.mkdir()
        errors = exercise(browser, url, 1600, 900, candidate=web)
        errors.extend(exercise(browser, url, 1280, 720))
        page = browser.new_page(viewport={"width": 1696, "height": 954})
        page.goto(url + "?print-pdf", wait_until="domcontentloaded")
        page.wait_for_selector(".pdf-page")
        page.wait_for_function("Array.from(document.images).every(img => img.complete && img.naturalWidth)")
        check_layout(page, PDF)
        check_diagrams(page, printing=True)
        for width, height in ((1600, 900), (1280, 720)):
            screen = browser.new_page(viewport={"width": width, "height": height})
            screen.goto(url, wait_until="domcontentloaded")
            check_diagrams(screen)
            screen.close()
        browser.close()
        server.shutdown()
    if errors:
        raise AssertionError("\n".join(dict.fromkeys(errors)))
    if candidates:
        prepare_reference(PDF, candidates / "pdf")


def compare(candidates, reference):
    errors = []
    for mode in ("web", "pdf"):
        expected = {p.name for p in (reference / mode).glob("*.png")}
        actual = sorted((candidates / mode).glob("*.png"))
        if not expected or expected != {p.name for p in actual}:
            errors.append(f"Unexpected {mode} image set in {reference / mode}")
        for path in actual:
            with Image.open(path) as image:
                error = compare_image(image, reference / mode / path.name, SITE / "diffs" / mode)
                if error:
                    errors.append(error)
    if errors:
        raise AssertionError("\n".join(errors))
    print("All browser and PDF images match the reviewed presentation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    visual = parser.add_mutually_exclusive_group()
    visual.add_argument("--prepare", type=Path, help="Create a new directory of review images")
    visual.add_argument("--compare", type=Path, help="Compare against previously reviewed images")
    args = parser.parse_args()
    if not PDF.is_file() or not (SITE / "presentation/index.html").is_file():
        parser.error("Run ./scripts/export-pdf.sh first")
    if args.compare:
        with TemporaryDirectory() as temp:
            check_deck(Path(temp))
            compare(Path(temp), args.compare)
    else:
        if args.prepare:
            args.prepare.mkdir(parents=True, exist_ok=False)
        check_deck(args.prepare)


if __name__ == "__main__":
    main()
