# Privacy and security

Design rules, each enforced or tested:
- No AI integrations. No automatic dataset uploads. No telemetry. No hidden network calls (a test runs every chart
  with sockets blocked; another scans the core package for network and unsafe-code modules).
- No mandatory internet. Dashboards and `interactive(save=...)` embed Plotly by default. The CDN mode
  (`offline=False` / `cdn=True`) is opt-in, warns, loads a **pinned** Plotly version and sets a Subresource
  Integrity hash, so the browser refuses a tampered script. An offline dashboard without Plotly installed raises
  an error instead of quietly switching to the internet.
- No arbitrary code execution: chart names and options are validated against the registry; no `eval`/`exec`/dynamic imports.
- Columns are validated before use; malformed files raise `DataLoadError`.
- Files are never overwritten without `overwrite=True`.
- Untrusted text in HTML reports and dashboards is escaped; dashboard CSV export neutralises spreadsheet formulas.
- Sharing: `p.report(path, redact=True)` (CLI: `--report out.html --redact`) writes column names, types and missing
  counts only: no values, statistics, charts, findings or sample rows. A normal report embeds `describe()` output,
  the first 10 rows and chart images; a dashboard embeds the columns it uses.
- Untrusted files: `Plotter.from_file(path, max_bytes=...)` (CLI: `--max-mb`) refuses files above a size limit
  before parsing. The limit is on-disk size; compressed formats (xlsx, parquet) can expand in memory, so choose it
  with that in mind. There is no limit unless you set one.
- Dependencies: CI runs `pip-audit` (on every push and weekly) and Dependabot proposes updates. Run
  `pip install pip-audit && pip-audit` yourself in your environment for a local check.

Limits: local execution does not guarantee safety. Treat unknown data files and third-party packages carefully,
keep dependencies updated, and share dashboards/reports only if the embedded data may be shared.
