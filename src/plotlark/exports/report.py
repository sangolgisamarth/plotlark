import base64
import html
import io

import matplotlib.pyplot as plt

from ..data.profiling import insights as _insights

_CSS = """:root{--bg:#fff;--fg:#1b1b1f;--card:#f4f5f8;--line:#d8dbe3}
@media(prefers-color-scheme:dark){:root{--bg:#15161a;--fg:#e8e8ee;--card:#1f2026;--line:#34363f}}
body{font:16px/1.55 system-ui,sans-serif;background:var(--bg);color:var(--fg);max-width:1000px;margin:auto;padding:24px}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:18px 0}
img{max-width:100%;height:auto;border-radius:8px}.scroll{overflow-x:auto}
table{border-collapse:collapse;font-size:14px}td,th{border:1px solid var(--line);padding:4px 8px;text-align:right}
li{margin:6px 0}small{opacity:.7}"""


def _png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def report(p, path="report.html", title="Data report", overwrite=False, redact=False):
    """One self-contained HTML file (no external requests). All text is HTML-escaped.

    redact=True: schema only (names, types, missing counts). No cell values, statistics, charts,
    findings or sample rows are written."""
    from pathlib import Path
    from ..exceptions import OverwriteError
    if Path(path).exists() and not overwrite:
        raise OverwriteError(f"'{path}' already exists. Pass overwrite=True to replace it.")
    from ..exceptions import DataError, ExportError
    if not Path(path).resolve().parent.is_dir():
        raise ExportError(f"Folder '{Path(path).resolve().parent}' does not exist.")
    df = p.df
    if redact:
        return _write(path, title, _redacted_parts(df, title))
    found = _insights(df, max_items=30)
    try:
        fig = p.overview(title="Overview", save=None, show=False)
    except DataError:
        fig = None                                    # nothing chartable: report without charts
    esc = html.escape
    parts = [f"<h1>{esc(title)}</h1><small>Generated locally by plotlark</small>",
             "<section><h2>Key findings</h2><ul>" + "".join(f"<li>{esc(t)}</li>" for t in found) + "</ul></section>",
             (f'<section><h2>Overview</h2><img alt="overview charts" src="data:image/png;base64,{_png(fig)}"></section>'
              if fig is not None else ""),
             '<section><h2>Summary statistics</h2><div class="scroll">'
             + df.describe(include="all").round(3).to_html(na_rep="", escape=True) + "</div></section>",
             '<section><h2>First rows</h2><div class="scroll">' + df.head(10).to_html(index=False, escape=True)
             + "</div></section>"]
    return _write(path, title, parts)


def _redacted_parts(df, title):
    esc = html.escape
    rows = "".join(f"<tr><td style='text-align:left'>{esc(str(c))}</td><td>{esc(str(t))}</td>"
                   f"<td>{int(df[c].isna().sum())}</td></tr>"
                   for c, t in zip(df.columns, df.dtypes))
    return [f"<h1>{esc(title)}</h1><small>Redacted: schema only, no values. Generated locally by plotlark</small>",
            f"<section><h2>Shape</h2><p>{len(df):,} rows, {df.shape[1]} columns</p></section>",
            "<section><h2>Columns</h2><div class='scroll'><table><tr><th>column</th><th>type</th>"
            f"<th>missing</th></tr>{rows}</table></div></section>"]


def _write(path, title, parts):
    esc = html.escape
    doc = ('<!doctype html><html lang="en"><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           f"<title>{esc(title)}</title><style>{_CSS}</style><body>" + "".join(parts) + "</body></html>")
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    return path
