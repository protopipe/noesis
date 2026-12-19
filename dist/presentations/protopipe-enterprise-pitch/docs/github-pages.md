# Publishing the Enterprise Pitch

The repository's [Pages workflow](../../../../.github/workflows/pages.yml)
renders the presentation, checks the PDF and the interactive deck, and
publishes both together with the MkDocs documentation on pushes to `main`.

- [Interactive presentation](https://protopipe.github.io/noesis/pitch/presentation/)
- [PDF download](https://protopipe.github.io/noesis/protopipe-enterprise-pitch.pdf)

## Local preview

From the repository root, with the [presentation dependencies](../README.md)
and MkDocs Material installed, run the following commands.

```bash
dist/presentations/protopipe-enterprise-pitch/scripts/export-pdf.sh
mkdocs serve
```

The home page links to the available outputs. The interactive presentation
opens in a new tab so that Reveal.js controls navigation. The
[MkDocs hook](../../../../tooling/docs.py) preserves the Quarto directory
structure under `pitch/`. When adding new asset types or directories, include
them in the hook and verify the published layout from the home page.
