"""Compare rendered slide images without ever editing the reviewed images."""

import os

from PIL import Image, ImageChops


def annotate_failures(label, errors):
    if os.environ.get("GITHUB_ACTIONS") == "true":
        summary = " | ".join(dict.fromkeys(errors))
        escaped = summary.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::error title={label} layout::{escaped}", flush=True)


def difference(expected, actual):
    # Allow faint antialiasing noise. A page-wide percentage would hide
    # changes to small labels and arrows.
    red, green, blue = ImageChops.difference(expected, actual).split()
    strongest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    return strongest.point(lambda value: 255 if value > 16 else 0)


def compare_image(actual, reference, artifacts):
    """Return an error message and save diagnostic images on mismatch."""
    name = reference.stem
    actual = actual.convert("RGB")
    if not reference.is_file():
        artifacts.mkdir(parents=True, exist_ok=True)
        actual.save(artifacts / f"{name}-actual.png")
        return f"{name}: missing approval"

    with Image.open(reference) as source:
        expected = source.convert("RGB")
    if expected.size == actual.size:
        mask = difference(expected, actual)
        changed = mask.histogram()[255]
        if changed <= 16:
            return None
        ratio = changed / (actual.width * actual.height)
        error = f"{name}: {changed} changed pixels ({ratio:.4%}) in {mask.getbbox()}"
        marked = actual.convert("L").convert("RGB")
        marked.paste((255, 0, 75), mask=mask)
    else:
        error = f"{name}: expected {expected.size}, received {actual.size}"
        marked = None

    artifacts.mkdir(parents=True, exist_ok=True)
    expected.save(artifacts / f"{name}-expected.png")
    actual.save(artifacts / f"{name}-actual.png")
    if marked:
        marked.save(artifacts / f"{name}-diff.png")
    return error
