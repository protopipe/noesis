"""Exercise the live Reveal deck and optionally capture candidate screenshots."""
import argparse
import base64
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from shutil import which
from threading import Thread

from PIL import Image
from playwright.sync_api import sync_playwright

from compare_images import annotate_failures, compare_image

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
GEOMETRY = (ROOT / "scripts/check_layout.js").read_text()
APPROVED = ROOT / "tests/web-approved"


class SilentHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def diagnose(page, actual, number):
    """Expose text metrics on the runner when a screenshot changes."""
    session = page.context.new_cdp_session(page)
    session.send("DOM.enable")
    session.send("CSS.enable")
    root = session.send("DOM.getDocument")["root"]["nodeId"]
    node = session.send("DOM.querySelector", {
        "nodeId": root, "selector": "section.present > p",
    })["nodeId"]
    if node:
        fonts = session.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]
        rect = page.evaluate("""() => {
            const p = Reveal.getCurrentSlide().querySelector('p')
            const style = getComputedStyle(p)
            const rect = p.getBoundingClientRect()
            return [rect.x, rect.y, rect.width, rect.height, style.font, style.lineHeight]
        }""")
        print(f"::notice title=Slide {number} metrics::{fonts} {rect}", flush=True)
    session.detach()
    if number == 17:
        crop = BytesIO()
        actual.crop((40, 440, 620, 535)).convert("L").save(crop, format="PNG")
        encoded = base64.b64encode(crop.getvalue()).decode()
        print(f"::notice title=Slide 17 crop::{encoded}", flush=True)


def exercise(browser, url, width, height, *, candidate=None, reference=None):
    page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def check_image(response):
        if response.request.resource_type == "image" and not response.ok:
            errors.append(f"Image load failed: {response.url}")

    page.on("response", check_image)
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_function("window.Reveal && Reveal.isReady()")
    page.evaluate("Reveal.configure({transition:'none', backgroundTransition:'none'})")
    page.evaluate("document.fonts.ready")
    ids = page.evaluate("Reveal.getSlides().map(slide => slide.id)")
    if len(ids) < 2 or len(set(ids)) != len(ids) or "" in ids:
        raise AssertionError("Expected slides with unique IDs")
    if reference and len(list(reference.glob("slide-*.png"))) != len(ids):
        errors.append(f"Expected {len(ids)} reviewed screenshots in {reference}")
    for number, name in enumerate(ids, 1):
        if number > 1:
            page.keyboard.press("ArrowRight")
        page.wait_for_function("name => Reveal.getCurrentSlide().id === name", arg=name, timeout=5000)
        page.wait_for_function("""() => [...Reveal.getCurrentSlide().querySelectorAll('img')]
            .every(img => img.complete && img.naturalWidth)""", timeout=5000)
        if name == "cockpit-in-action":
            cockpit = page.frame_locator(".cockpit-demo-frame iframe")
            grid = cockpit.locator(".signal-quadrant")
            grid.first.wait_for(timeout=5000)
            if not grid.evaluate_all("""items => items.length === 4 && items.every(item => {
                const rect = item.getBoundingClientRect();
                return rect.width && rect.height && rect.left >= 0 && rect.top >= 0 &&
                       rect.right <= innerWidth && rect.bottom <= innerHeight;
            })"""):
                errors.append(f"Cockpit matrix clipped or incomplete at {width}x{height}")
        errors.extend(page.evaluate(GEOMETRY, True)["issues"])
        if candidate or reference:
            filename = f"slide-{number:02}.png"
            screenshot = page.screenshot(animations="disabled")
            if candidate:
                (candidate / filename).write_bytes(screenshot)
            if reference:
                with Image.open(BytesIO(screenshot)) as actual:
                    error = compare_image(actual, reference / filename, SITE / "web-diffs")
                    if error:
                        errors.append(error)
                        if number in (17, 18, 37):
                            diagnose(page, actual, number)
    page.keyboard.press("ArrowLeft")
    page.wait_for_function("name => Reveal.getCurrentSlide().id === name", arg=ids[-2], timeout=5000)
    page.close()
    print(f"Checked {len(ids)} slides at {width}x{height}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, default=SITE, help="Directory containing presentation/index.html")
    visual = parser.add_mutually_exclusive_group()
    visual.add_argument("--compare", type=Path, help="Require a match against this screenshot directory")
    visual.add_argument("--prepare", type=Path, help="Write candidate screenshots to a new directory")
    args = parser.parse_args()
    if args.prepare:
        args.prepare.mkdir(parents=True, exist_ok=False)
    reference = None if args.prepare else (args.compare or APPROVED)
    if reference and not reference.is_dir():
        parser.error(f"Missing screenshot directory: {reference}")
    binary = os.getenv("BROWSER_BIN") or which("google-chrome") or which("chromium")
    handler = partial(SilentHandler, directory=str(args.site))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/presentation/index.html"
        browser = pw.chromium.launch(executable_path=binary)
        errors = exercise(browser, url, 1600, 900, candidate=args.prepare, reference=reference)
        errors.extend(exercise(browser, url, 1280, 720))
        browser.close()
        server.shutdown()
    if errors:
        annotate_failures("Web", errors)
        raise AssertionError("\n".join(dict.fromkeys(errors)))


if __name__ == "__main__":
    main()
