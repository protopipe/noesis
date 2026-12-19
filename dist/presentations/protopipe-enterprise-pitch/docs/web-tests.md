# Interactive presentation checks

From the pitch directory, use the same Python dependencies, browser and fonts
as the PDF checks in the README. Render the site before running Playwright.

```bash
./scripts/render.sh
python scripts/check_web.py
```

To verify the copy built for GitHub Pages, run
`python scripts/check_web.py --site ../../../site/pitch`.

The test serves the chosen directory on a loopback port and opens the normal
Reveal.js presentation. It advances through every slide with the arrow keys,
goes back one slide, checks image loading and the cockpit frame, and checks
visible text and media for overlaps and slide or footer overflow. It repeats
this at 1600×900 and 1280×720. Transitions are disabled during the test.

Every regular run requires the reviewed images in `tests/web-approved/`.
Each slide at 1600×900 must match its screenshot using the same image thresholds
as the PDF checks. Missing, extra or mismatched images fail the check. The Pages
workflow uploads diagnostic images from `_site/web-diffs/` on failure.

## Review browser screenshots

```bash
python scripts/check_web.py --prepare /tmp/pitch-web-candidate
python scripts/check_web.py --compare /tmp/pitch-web-candidate
```

The first command creates one 1600×900 PNG per slide in a new directory.
The second checks repeatability against those candidates. Inspect the PNGs
alongside the interactive version. After explicit visual approval, replace
`tests/web-approved/` with the reviewed set, run `python scripts/check_web.py`
and review the Git diff including deleted images. Keep browser and PDF
approvals independent.
