"""Build the navigation from the numbered Noesis chapters."""
from pathlib import Path

from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parents[1]
DECK = "presentation/index.html"
PRESENTATIONS = (
    ("pitch", "protopipe-enterprise-pitch", "Enterprise Pitch",
     "How Protopipe connects strategy, delivery and organizational learning."),
    ("sdd", "protopipe-sdd", "Protopipe SDD",
     "Strategy, hypothesis and experiment alongside Specmatic, OpenSpec and AIUP."),
)
RUNTIME_ASSETS = (
    "assets/diagrams/*.svg",
    "assets/images/*.svg",
    "assets/logos/*.svg",
    "assets/mockups/ProtopipeCockpit.html",
    "assets/mockups/strategy-detail.html",
    "site_libs/**/*.js",
    "site_libs/**/*.css",
    "site_libs/revealjs/plugin/notes/speaker-view.html",
)


def add_presentation(files, config, route, slug):
    """Publish a rendered deck with its runtime dependencies and PDF."""
    output = ROOT / "dist/presentations" / slug / "_site"
    pdf = f"{slug}.pdf"
    if (output / pdf).is_file():
        files.append(File.generated(config, pdf, abs_src_path=str(output / pdf)))
    if not (output / DECK).is_file():
        return
    patterns = (DECK, *RUNTIME_ASSETS)
    if route == "sdd":
        patterns += ("assets/*.svg", "assets/business-originals/*.svg",
                     "site_libs/**/*.woff*", "site_libs/**/*.ttf")
    for pattern in patterns:
        for path in output.glob(pattern):
            if path.is_file() and path.resolve().is_relative_to(output.resolve()):
                url = f"{route}/{path.relative_to(output).as_posix()}"
                files.append(File.generated(config, url, abs_src_path=str(path)))


def on_files(files, config):
    radar = "dist/technology/tech-radar.md"
    files.append(File.generated(config, radar, abs_src_path=str(ROOT / radar)))

    chapters = {}
    roles = []
    for page in sorted(files.documentation_pages(), key=lambda f: f.src_uri):
        folder, _, name = page.src_uri.partition("/")
        if not name:
            if folder != "README.md":
                roles.append({Path(folder).stem.upper(): folder})
            continue
        if folder == "dist":
            continue
        section = chapters.setdefault(folder, [])
        if name == "README.md":
            section.insert(0, page.src_uri)
        else:
            section.append(page.src_uri)

    chapters["04_stakeholders"].append({"Roles": roles})
    config.nav = [{"Home": "README.md"}]
    for folder, pages in chapters.items():
        title = folder.split("_", 1)[-1].replace("-", " ").title()
        config.nav.append({title: pages})
    config.nav.append({"Tech Radar": radar})

    for route, slug, _, _ in PRESENTATIONS:
        add_presentation(files, config, route, slug)


def on_page_markdown(markdown, page, files, **kwargs):
    if page.file.src_uri != "README.md":
        return

    cards = []
    for route, slug, name, description in PRESENTATIONS:
        links = []
        if files.get_file_from_path(f"{route}/{DECK}"):
            links.append(f'<a class="noesis-card__open" href="{route}/presentation/">Open presentation</a>')
        if files.get_file_from_path(f"{slug}.pdf"):
            links.append(f'<a class="noesis-card__pdf" href="{slug}.pdf">Download PDF</a>')
        if links:
            cards.append(
                f'<article class="noesis-card"><h3>{name}</h3><p>{description}</p>'
                f'<div class="noesis-card__links">{"".join(links)}</div></article>'
            )
    marker = "<!-- noesis-presentations -->"
    presentations = (
        f'<section class="noesis-presentations" aria-label="Presentations">'
        f'<h2>Presentations</h2><div class="noesis-card-grid">{"".join(cards)}</div></section>'
        if cards else ""
    )
    return markdown.replace(marker, presentations, 1)
