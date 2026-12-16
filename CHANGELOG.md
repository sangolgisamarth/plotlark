# Changelog

## Unreleased (0.6.1)
Reliability fixes from the 0.6.0 review. Each has a regression test in `tests/test_regressions.py`.

### Fixed
- Dashboards built from more than `max_rows` rows now show a visible notice in the file
  ("random sample of N of M rows"). Previously totals silently described the sample.
- Integer column labels (frames from arrays or header-less files) are validated: a missing one raises
  `ColumnNotFoundError` instead of drawing a chart. `x=0` is no longer treated as "not given".
- Dashboard slicer: the "(blank)" option now matches empty values.
- `jinja2` is now declared (`style`, `all`, `test` extras); `pivot(heat=True)` raises a clear ImportError without it.
- `contour`, `contourf` and `3d_contour` reject unknown options on every matplotlib version (older ones ignored them silently).
- Tests decode subprocess output as UTF-8 so they pass on Windows; CI sets `PYTHONUTF8` and `MPLBACKEND`.
- Failed chart calls (and `dashboard()` / `overview()`) close the figures they opened.
- Public methods now raise `PlotlarkError` subclasses (still catchable as `ValueError`): `regression_summary`,
  `correlation(columns=)`, `clean_missing(columns=)`, `duplicates/remove_duplicates(subset=)`, `ask()`,
  `time_table`, and every `Dashboard` / `Model` validation error. New class `InvalidValueError`.
- `ask()` with only a date column matched raised `IndexError`; it now raises `DataError` with advice.
- Duplicate column names raise `DataError` with a fix hint.
- `report()` works on data without chartable columns (omits the overview) and raises `ExportError` for a missing folder.
- `profile()` on an empty `Plotter` returns an empty table.

### Security
- Dashboard "Export CSV" prefixes text cells that start with `= + - @` (spreadsheet formula injection).
- KPI prefix/suffix are HTML-escaped; `Dashboard(theme=...)` is validated against known names.

- Plotly CDN mode is pinned to plotly.js 2.35.2 with a Subresource Integrity hash and `crossorigin`/`no-referrer`.
  `interactive(save="x.html")` now embeds Plotly (offline) by default; `cdn=True` opts in to the CDN. An offline
  dashboard without Plotly installed raises `OptionalDependencyError` instead of silently using the internet.
- `Plotter.from_file(..., max_bytes=)`, `load(..., max_bytes=)` and CLI `--max-mb` refuse oversized files.
- `report(..., redact=True)` and CLI `--redact` write a schema-only report (no values) for sharing.
- CI workflow (tests on Python 3.9-3.13, three operating systems, `pip-audit`) and Dependabot configuration.

### Changed
- `overview()` / `dashboard()` reject unknown options instead of ignoring them.
- `overview()` raises `DataError` when nothing can be charted.

## 0.6.0
Rebuilt to follow the Plotlark specification.

- `src/` package layout with core, data, visualization, backends, themes, statistics, exports, utils.
- Chart registry: every chart has a family, backends and a status (planned / implemented / tested / experimental). 58 charts; 57 tested, 1 experimental (`forecast`).
- Unified `p.plot(chart, ...)` plus native access with `p.matplotlib(...)` and `p.seaborn(...)`.
- Strict validation: unknown options, unsupported arguments, wrong column types, empty data and unavailable
  backends raise specific errors (all derive from `PlotlarkError`).
- New charts: bubble, hexbin, hist2d, kde2d, residual, correlation, distribution, grouped_bar, stackplot,
  rolling, seasonal_decomposition, forecast (experimental), errorbar, stem, quiver, vector_field,
  streamplot, contour, contourf, eventplot, spectrogram, imshow, pcolormesh, matrix and six 3D charts.
- Data tools: `profile`, `missing_values`, `duplicates`, `describe`, `clean_missing`, `remove_duplicates`
  (return new objects; never modify the original unless `inplace=True`).
- Exports: PNG, JPG, SVG, PDF, TIFF; refuses to overwrite files unless `overwrite=True`.
- `recommend()` / `auto_plot()` with documented deterministic rules.
- Plotly interactive charts and the interactive HTML dashboard are now an optional add-on
  (`pip install plotlark[interactive]`).

### Behaviour changes from 0.5
- `size=` is now a data column (as in the spec). A `(width, height)` tuple is still accepted and means `figsize`.
- `labels=True/False` still toggles value labels on bars; `labels="column"` is the pie-chart labels column.
- Errors changed class (they still inherit `ValueError`/`TypeError` as before).
- `dashboard`, `overview` and `auto` are methods, not chart names.
- Existing files are no longer overwritten by default.
