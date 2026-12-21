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
    """Verify the captions, accessibility and label bounds of the two BPM maps."""
    issues = page.evaluate("""async () => {
        const issues = [];
        const figures = [...document.querySelectorAll('.bpm-stack11 figure')];
        if (figures.length !== 2) return ['Expected a write-only map and a feedback map'];
        for (const figure of figures) {
            const image = figure.querySelector('img');
            if (!image?.alt || !image.complete || !image.naturalWidth ||
                !figure.querySelector('figcaption')?.textContent.trim()) {
                issues.push('Missing process map, caption or text alternative');
                continue;
            }
            const source = await fetch(image.src).then(response => response.text());
            const parsed = new DOMParser().parseFromString(source, 'image/svg+xml');
            const svg = document.importNode(parsed.documentElement, true);
            svg.style.cssText = 'position:fixed;left:-10000px;top:0;width:1520px;visibility:hidden';
            document.body.append(svg);
            const view = svg.viewBox.baseVal;
            for (const label of svg.querySelectorAll('text')) {
                const box = label.getBBox();
                const rect = label.previousElementSibling;
                const frame = rect?.localName === 'rect' ? rect.getBBox() : view;
                if (box.x < frame.x || box.y < frame.y ||
                    box.x + box.width > frame.x + frame.width ||
                    box.y + box.height > frame.y + frame.height)
                    issues.push('Overflowing BPM label ' + label.textContent);
            }
            svg.remove();
        }
        return issues;
    }""")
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
