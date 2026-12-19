"""Build the navigation from the numbered Noesis chapters."""
from pathlib import Path

from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parents[1]
PITCH = ROOT / "dist/presentations/protopipe-enterprise-pitch/_site"
PDF = "protopipe-enterprise-pitch.pdf"
DECK = "presentation/index.html"


def add_pitch(files, config):
    """Preserve Quarto's relative URLs without copying its site-wide files."""
    if (PITCH / PDF).is_file():
        files.append(File.generated(config, PDF, abs_src_path=str(PITCH / PDF)))
    if not (PITCH / DECK).is_file():
        return

    # Only serve the deck and runtime assets. The build also contains test
    # diagnostics, source maps, Markdown notes and Quarto's own sitemap.
    for pattern in (
        DECK,
        "assets/diagrams/*.svg",
        "assets/images/*.svg",
        "assets/logos/*.svg",
        "assets/mockups/ProtopipeCockpit.html",
        "assets/mockups/strategy-detail.html",
        "site_libs/**/*.js",
        "site_libs/**/*.css",
        "site_libs/revealjs/plugin/notes/speaker-view.html",
    ):
        for path in PITCH.glob(pattern):
            if path.is_file() and path.resolve().is_relative_to(PITCH.resolve()):
                url = "pitch/" + path.relative_to(PITCH).as_posix()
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

    add_pitch(files, config)


def on_page_markdown(markdown, page, files, **kwargs):
    if page.file.src_uri != "README.md":
        return

    buttons = []
    if files.get_file_from_path(f"pitch/{DECK}"):
        buttons.append(f'[Open the interactive Enterprise Pitch](pitch/{DECK})'
                       '{ .md-button .md-button--primary target="_blank" rel="noopener" }')
    if files.get_file_from_path(PDF):
        buttons.append(f"[Download the Enterprise Pitch (PDF)]({PDF}){{ .md-button }}")
    if buttons:
        return markdown + "\n\n" + " ".join(buttons) + "\n"
