"""Build the navigation from the numbered Noesis chapters."""
from pathlib import Path

from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parents[1]
PDF = "protopipe-enterprise-pitch.pdf"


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

    pitch = ROOT / "dist/presentations/protopipe-enterprise-pitch/_site" / PDF
    if pitch.is_file():
        files.append(File.generated(config, PDF, abs_src_path=str(pitch)))


def on_page_markdown(markdown, page, files, **kwargs):
    if page.file.src_uri == "README.md" and files.get_file_from_path(PDF):
        return markdown + f"\n\n[Download the Enterprise Pitch (PDF)]({PDF}){{ .md-button }}\n"
