# Exports

Formats: PNG, JPG/JPEG, SVG, PDF, TIFF. `p.save("chart.pdf", dpi=300)` or `p.plot(..., save="chart.png")`.

- Existing files are **never overwritten** unless `overwrite=True` (`OverwriteError` otherwise).
- Unknown formats and missing folders raise `ExportError`.
- `p.report("report.html")` writes one self-contained HTML file (findings, overview chart, tables). All text is
  HTML-escaped and the file makes no external requests.
- `p.report(..., redact=True)` writes a schema-only report (no values, charts, findings or rows) for sharing.
- The optional `Dashboard.save()` and `interactive(save="x.html")` embed Plotly by default (works offline).
  `offline=False` (dashboard) or `cdn=True` (interactive) load a pinned Plotly build from a CDN with a
  Subresource Integrity hash, and emit a warning because opening the file then needs internet.
