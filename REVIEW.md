# Plotlark 0.6.0: code review

Scope: all 111 files in the archive (about 4,000 lines of Python, 360 lines of dashboard JavaScript,
13 test files, docs). Method: read everything, ran the test suite (Python 3.12, Matplotlib 3.11,
pandas 3.0, Seaborn 0.13.2), then wrote probe scripts to reproduce each finding.
"Reproduced" means I ran it; "code reading" means the code path is unambiguous but I did not execute it.

## Fix status (update)
Fixed with regression tests (`tests/test_regressions.py`, 30 tests, written first and confirmed failing): **B1** (now disclosed in
the file, sampling itself unchanged), **B2**, **B3**, **S1**, **S2**, **B6**, **B7**, **B8**, **B9**, **B10**, **B13**
(dashboard/overview), **B15**, and **S1-S6** (`tests/test_security.py`). Suite: 668 passed, 18 skipped (not-applicable parametrised cases); the existing browser
test now runs because jsdom is installed. **Still open:** B4, B5, B11, B12, B14, B16, B17, B18, B19 and all of
sections 4-5 (visual defaults, performance).

## 1. Structure: good
Clean `src/` layout with `core / data / visualization / backends / themes / statistics / exports /
interactive / utils`. The registry (`ChartSpec`) driving 58 charts, aliases, status, and a generic
test per chart is the best design decision in the project: adding a chart is cheap and tested.
**620 tests pass, 19 skipped.** Strict validation, "no silent substitution", overwrite protection, and a test that
bans network and `eval/exec` in the core are real strengths.

Structural nits: `registry.add` is defined twice (identical copy); dead `if ...: pass` block in
`backends/seaborn_backend.py`; unused `utils.colors.n_colors`, `utils.formatting.fmt_num`, `visualization/_common.sorted_by`;
the dashboard lives in a module called `bi.py` (rename `dashboard.py`); `Plotter` mixes plotting, data cleaning,
statistics and reporting (about 25 public methods).

## 2. Bugs and errors (ordered by impact)

| # | Severity | Finding | Status |
| --- | --- | --- | --- |
| B1 | High | **Dashboard silently samples data.** Above `max_rows` (100,000) the HTML shows KPIs and totals of a random sample. 300,000 rows of `1` gives `sum = 100,000`. Only a Python warning is emitted; the file shows nothing. | Reproduced |
| B2 | High | **Integer column names bypass validation.** `plot("scatter", x=0, y=9)` on a 2-column frame draws a chart instead of raising `ColumnNotFoundError`. `column_names()` only accepts `str`. Frames built from arrays or `header=None` CSVs use integer names. | Reproduced |
| B3 | High | **Slicer "(blank)" option never matches.** Option value is the string `(blank)` but rows hold `null`, so selecting it hides everything. | Code reading |
| B4 | Medium | **Matplotlib-backend heatmap/correlation uses a different scale than Seaborn.** Seaborn: diverging, fixed -1..1. Matplotlib: viridis, auto range (colorbar 0.82 to 1.0 in my test), no annotations: visually misleading for correlations. | Reproduced |
| B5 | Medium | **Any matrix with values in [-1, 1] is treated as a correlation matrix** (diverging colours, fixed range), e.g. a table of proportions. | Reproduced |
| B6 | Medium | **Figures leak.** Each call opens a pyplot figure that is never closed, including when the call fails (3 failed calls left 3 figures). Loops hit Matplotlib's "more than 20 figures" warning (visible in your own test run) and grow memory. | Reproduced |
| B7 | Medium | **Errors outside `PlotlarkError`**, contradicting the docs ("all derive from PlotlarkError"): `regression_summary` (`KeyError`, `ValueError`), `correlation(columns=[bad])` (`KeyError`), `clean_missing(columns=[bad])` (`KeyError`), `ask()` (`ValueError`, and a CLI traceback instead of exit code 2), `Dashboard.kpi/chart` (`ValueError`), `time_table`, `Model`. | Reproduced |
| B8 | Medium | **`ask("show d")` crashes with `IndexError`** when only a date column matches (`nums[0]` on an empty list). | Reproduced |
| B9 | Medium | **`Plotter.report()` fails on frames without numeric or low-cardinality text columns** (`ValueError: Number of rows must be a positive integer, not 0`) and with a missing folder (`FileNotFoundError`). | Reproduced |
| B10 | Medium | **Duplicate column names crash** with an unhelpful pandas error ("truth value of a Series is ambiguous"). | Reproduced |
| B11 | Medium | **`interactive("kde")` draws a histogram** with a rug (type `histogram`), `heatmap` ignores x/y, `bar` always uses the mean. This breaks the project's own rule "nothing is silently substituted". | Reproduced |
| B12 | Medium | **`Dashboard.save()` and `interactive(save=...)` overwrite existing files**, unlike every other export. `interactive` also writes a CDN dependency by default. | Reproduced |
| B13 | Low | `overview(nonsense=1)` and `dashboard(...)` silently ignore unknown options (only `plot()` is strict). | Reproduced |
| B14 | Low | `Dashboard.table({"city": "sum"})` and ratio KPIs accept text columns; the browser then concatenates strings. | Reproduced |
| B15 | Low | `profile()` on an empty `Plotter()` raises `KeyError: 'column'`. | Reproduced |
| B16 | Low | Matplotlib-backend `histogram` with `hue` uses automatic bins per group (bin widths 0.2 vs 6.4 in my test), so groups cannot be compared. | Reproduced |
| B17 | Low | Missing-engine hint for `.parquet`/`.xls` always says "install plotlark[excel]" (no extra provides `pyarrow`/`xlrd`). | Code reading |
| B18 | Low | `compare()` colours the dots from `p.defaults["theme"]`, ignoring a per-call `theme=`; `outliers()` and `trend()` accept `**options` that are forwarded but cannot set `ax`. | Code reading |
| B19 | Low | The "midnight" theme does not apply its palette unless `palette="midnight"` is also passed (line chart stayed default blue). | Reproduced |

## 3. Security

No network, `eval`, `exec`, `pickle`, or `subprocess` in the core (verified by your test and my grep). The report HTML escapes
text. Findings:

| # | Severity | Finding |
| --- | --- | --- |
| S1 | Medium | **CSV formula injection.** "Export CSV" in the dashboard writes cell values unchanged. A value such as `=HYPERLINK(...)` in a text column executes when the export is opened in Excel/Sheets. Prefix cells starting with `= + - @` with `'` (OWASP guidance). |
| S2 | Low | **Unescaped HTML in dashboard JS.** KPI `prefix`/`suffix` go into `innerHTML` without `esc()`. `theme` is written unescaped into `data-theme="..."` (reproduced: `x" onload="...` survives). Exploitable only when those values come from untrusted input, but trivial to fix: escape, and validate `theme` against `light/dark/auto`. |
| S3 | Low (fixed: `report(redact=True)`, `--redact`, documented) | Dashboards and reports embed the whole dataset, including columns you did not chart (only used columns are embedded in dashboards, but the report embeds `describe()` and the first 10 rows). Document it (done) and consider a `--redact` option. |
| S4 | Low (fixed: pinned URL + SRI; `interactive` saves offline by default; CDN opt-in) | `offline=False` and `interactive()` pull Plotly from a CDN with no Subresource Integrity hash. Add `integrity=` or default to offline. |
| S5 | Info (fixed: `pip-audit` in CI weekly + Dependabot; clean run on 49 packages) | `read_json`, `read_excel`, `read_parquet` parse untrusted files with third-party parsers; keep dependencies updated. Add `pip-audit` and Dependabot in CI. |
| S6 | Info (fixed: `max_bytes` / `--max-mb`, opt-in) | No size limit when loading files (denial of service by huge file). Add an optional `max_bytes`. |

## 4. Plotting features and visual quality

**Coverage is broad and honest** (58 charts: 57 tested, 1 experimental). Strengths: sensible defaults,
`did_you_mean` errors, colour-blind palette (`okabe_ito`), themes applied in a context (no global leakage; I
confirmed `rcParams` is unchanged after a failed call).

Rendered output (bar with `bar_labels`, pie, line in `midnight`, Matplotlib heatmap):
1. **Bar labels collide** with each other and with the error bars; value text overlaps neighbouring labels.
2. **X tick labels overlap** with 8 categories; there is no automatic rotation or wrapping (`rotate_x` must be set by hand).
3. **Categories are unsorted** (order of appearance); `bar`/`pie` should offer `sort="value"`.
4. **Pie** with 8 slices has no grouping of small slices; use bars above about 6 categories.
5. **Heatmap (Matplotlib backend)** has no annotations and a misleading scale (B4).
6. Seaborn `bar` shows error bars by default, which a reader may not expect; document or expose `errorbar=None`.
7. `figsize`, `dpi`, `font_scale` defaults are fine for notebooks but small for publication; add a `context="paper"` preset with 300 dpi.
8. No annotation helpers, reference lines, or number formatting (thousands separators, currency, %). `ask()`
   titles use the question text capitalised, which is rarely a good chart title.

## 5. Performance
Measured here (Matplotlib 3.11, Agg):

| Operation | 10k rows | 200k rows |
| --- | --- | --- |
| Plotlark `scatter` (including draw) | 0.05 s | 0.28 s |
| Seaborn `scatterplot` directly | 0.08 s | 0.59 s |
| `histogram` | 0.05 s | 0.09 s |
| `insights()` | 0.01 s | 0.12 s |
| `import plotlark` | 1.13 s | (Matplotlib + Seaborn + pandas alone: 1.1 s, so import overhead is negligible) |

Wrapper overhead is small, so the library is fine for typical data. Improvements:
- **Dashboard JavaScript is O(rows x visuals) per interaction:** `rows()` is recomputed for each visual and series filtering re-scans arrays. Pre-compute a filtered index once per interaction and bucket by series once.
- Dashboard data is embedded as JSON arrays of numbers/strings; use column dictionaries for text and typed arrays for numbers to shrink files 3-5x.
- Add `rasterized=True` and automatic switch to `hexbin`/`hist2d` (or a sampling warning) above ~100k scatter points.
- `insights()` computes Pearson and Spearman matrices separately and loops pairs in Python; fine now, vectorise for wide frames.
- `swarm` is quadratic in points per category; warn above a threshold (Seaborn already warns at runtime).
- Optional: lazy-import Seaborn so `import plotlark` for the CLI `--charts` is faster.

## 6. Documentation and README
Before: accurate and honest, but thin. Missing: user guide, dashboard guide (the `Dashboard` API was undocumented
outside its docstring), CLI guide, troubleshooting, third-party notices, per-parameter API tables, a changelog entry
format, and a copyright line (README said "add your own"). `pyproject.toml` has no authors, URLs, `Typing :: Typed`,
or Python version classifiers. `docs/index.md` and the README described the library by reference to other libraries; the code
and `CHANGELOG` described the dashboard as "Power BI style".

Done in this delivery: new README, user guide, dashboards, CLI, troubleshooting, expanded API reference, THIRD_PARTY_NOTICES,
and removal of the "Power BI" and "built on / layer over" wording from README, docs, docstrings and CHANGELOG.
Features are now described on their own terms. Dependencies are still listed plainly under "Requirements and licences":
that is factual attribution and is not the same as marketing comparison.
Note on trademarks: "Power BI" is Microsoft's trademark, so avoid it (and "Tableau", "Looker", etc.) as feature names. Describing
interoperability factually ("opens `.xlsx`") is fine. This is general guidance, not legal advice.

Still to do: a docs site (MkDocs Material); docstring-generated
API pages; screenshots of each chart family in the catalog (`.gitignore` currently excludes `*.png` except `docs/*.png`).

## 7. Roadmap to a professional library

**Release blockers (do first)**
1. Fix B1 (show a visible sampling notice, or aggregate in Python for large data), B2, B3, S1, S2.
2. Wrap all public errors in `PlotlarkError` subclasses (B7, B8, B9, B10).
3. Close figures on error and add `p.close()` guidance / context manager (B6).
4. Add CI: GitHub Actions matrix (Python 3.9-3.13, Linux/Windows/macOS, oldest and latest dependencies), `ruff`, `mypy`, coverage, `pip-audit`.
5. Fill metadata: authors, URLs, copyright header; publish to TestPyPI first.

**Quality**
6. Type hints and `py.typed`; a `ChartSpec`-derived API page generated automatically.
7. Image-comparison tests (`pytest-mpl`) for visual regressions; the current tests check that a figure exists, not that it looks right.
8. Smarter defaults: auto-rotate/wrap tick labels, non-overlapping bar labels, `sort=` for bar/pie, thousands separators, a `paper` preset, colour-blind-safe default palette.
9. Split `Plotter` into mixins or helper objects (`p.data`, `p.stats`) and keep the current methods as thin aliases.
10. Browser tests for the dashboard (Playwright), replacing the single Node smoke test.

**Features**
11. Small multiples and annotation helpers, reference lines, dual axes, themes for print/slides.
12. Export a dashboard to PDF/PNG; multi-chart PDF report; Excel export of analysis tables.
13. Proper time-series models (statsmodels ETS/ARIMA) to replace the experimental `forecast`.
14. Plugin entry point so third parties can register charts.
