"""Bundle the rendered web presentation and its local entry point."""

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
ENTRY_POINT = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=presentation/index.html">
<title>Choosing a framework for AI-assisted delivery</title>
<a href="presentation/index.html">Open the presentation</a>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Path to the web ZIP")
    args = parser.parse_args()
    if not (SITE / "presentation/index.html").is_file():
        parser.error("Run ./scripts/render.sh first")

    with ZipFile(args.output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("index.html", ENTRY_POINT)
        archive.write(ROOT / "README.md", "README.md")
        archive.write(SITE / "presentation/index.html", "presentation/index.html")
        for directory in ("assets", "site_libs"):
            for path in sorted((SITE / directory).rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(SITE))


if __name__ == "__main__":
    main()
