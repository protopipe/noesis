# Protopipe Enterprise Pitch Deck

**Augmented Product Development Platform**

This directory is a non-canonical presentation project derived from Noesis.
It is intended for Quarto, Reveal.js, VS Code, GitHub, and GitHub Pages.

The deck is structured like a software project:

- `presentation/` contains the Quarto entry point and chapter files.
- `theme/` contains the Reveal.js theme and reusable SCSS modules.
- `assets/` contains images, logos, and font notes.
- `diagrams/` contains source diagrams and generated exports.
- `scripts/` contains local rendering helpers.
- `docs/` contains authoring, deployment, and extension guidance.

Noesis remains the canonical reasoning space. This deck may interpret,
sequence, and package Protopipe for an audience, but it must not introduce
canonical facts without moving them back into `doc/`.

Narrative scope:

Golden Circle / Purpose -> Strategy -> Product -> Architecture -> Development
-> Monitoring and Observations -> Learning -> Decision

## Quick Start

```bash
cd dist/presentations/protopipe-enterprise-pitch
quarto preview presentation/index.qmd
```

Render static output:

```bash
./scripts/render.sh
```

The rendered site is written to `_site/`.

Export a color PDF with Python 3, Playwright (`python3 -m pip install playwright`) and Chrome or Chromium. Set `BROWSER_BIN` for a custom executable.

```bash
./scripts/export-pdf.sh
```

The PDF is written to `_site/protopipe-enterprise-pitch.pdf`. Print styles
preserve slide colors and place transparent SVG diagrams on a dark neutral
surface.

### Test the PDF and interactive presentation

Use Python 3.12, Quarto 1.11.9, Chrome/Chromium 156, Liberation Sans and
DejaVu Sans Mono to reproduce the reviewed Linux rendering. Set
`BROWSER_BIN` if multiple browsers are installed. Run from this directory.

```bash
python3 -m pip install -r tests/requirements.txt
CHECK_PITCH_LAYOUT=1 ./scripts/export-pdf.sh
python3 scripts/check_pdf.py
python3 scripts/check_web.py
```

Playwright checks print-media text, images and iframe bounds for overlap,
overflow and intrusion into the 40 px footer. The export checks one 16:9
page per slide, its heading and visible words of at least four letters or
digits. The [interactive checks](docs/web-tests.md) use the same build.

The PDF comparison rasterizes each exported page at 96 dpi using PDFium.
The test fails on a page count or dimension change, a missing reference,
or more than 16 pixels on one page differing by over 16 in any RGB channel.
On failure, inspect `_site/pdf-diffs/` for expected and actual images and
a grayscale view with changes in pink. The Pages workflow includes these
files and the current PDF in the `presentation-diagnostics` artifact.

#### Approve an intentional layout change

Review the exported PDF and all changed pages first. Once approved, use
the exact reviewed file to generate a candidate set in a new directory.
The comparison command and CI only read the approved images.

```bash
python3 scripts/check_pdf.py /path/to/reviewed.pdf --prepare _site/pdf-candidate
```

Check the candidate PNGs and verify `source.sha256` against the reviewed
file. To promote the complete approved set, move the previous set to a
fresh backup location and stage the replacement for review.

```bash
mv -T tests/approved _site/pdf-previous
mv -T _site/pdf-candidate tests/approved
python3 scripts/check_pdf.py
git add -A tests/approved
git diff --cached --stat -- tests/approved
```

Manual fallback:

1. Start `./scripts/preview.sh`.
2. Append `?print-pdf` to the presentation URL.
3. Print from Chromium and enable **Background graphics**.

Render PlantUML diagrams with Podman:

```bash
./scripts/render-plantuml.sh
```

Or:

```bash
podman compose run --rm plantuml
```

The render script defaults to Podman. To use Docker explicitly:

```bash
CONTAINER_RUNTIME=docker ./scripts/render-plantuml.sh
```
