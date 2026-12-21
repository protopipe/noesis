"""Print the paginated Reveal.js presentation in Chromium."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import which
from threading import Thread

from playwright.sync_api import sync_playwright

site = Path(__file__).resolve().parents[1] / "_site"
output = site / "protopipe-team-frameworks.pdf"
browser_bin = os.getenv("BROWSER_BIN") or which("google-chrome") or which("chromium")
handler = partial(SimpleHTTPRequestHandler, directory=str(site))
with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=browser_bin)
    page = browser.new_page(viewport={"width": 1696, "height": 954})
    page.goto(f"http://127.0.0.1:{server.server_port}/presentation/index.html?print-pdf",
              wait_until="domcontentloaded")
    page.wait_for_selector(".pdf-page")
    page.wait_for_function("Reveal.getSlides().length === document.querySelectorAll('.pdf-page').length")
    page.evaluate("document.fonts.ready")
    page.wait_for_function("Array.from(document.images).every(img => img.complete && img.naturalWidth)")
    page.pdf(path=output, print_background=True, prefer_css_page_size=True)
    print(f"Printed {page.locator('.pdf-page').count()} slides to {output}")
    browser.close()
    server.shutdown()
