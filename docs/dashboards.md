# Dashboards and data analysis tools

*Optional extra for offline dashboards: `pip install "plotlark[interactive]"`.*

A `Dashboard` writes **one self-contained HTML file**: KPI cards, slicers (filters), charts with
click-to-filter and drill-down, and sortable tables. Buttons in the file reset filters, export the
filtered rows as CSV, switch theme and print.

```python
from plotlark import Dashboard
d = Dashboard(df, title="Sales", theme="light", palette="deep", locale="en-US", max_rows=100_000, height=320)
d.kpi("Revenue", "sum", "sales", prefix="$", target=1_000_000)
d.kpi("Margin", "sum", ratio=("profit", "sales"), fmt="pct")
d.slicer("city"); d.slicer("date")
d.chart("bar",  x="city", y="sales", color="channel", top=10)
d.chart("line", x="date", y="sales", grain="month", span=8)
d.chart("bar",  x=["region", "city"], y="sales")           # click a bar to drill down
d.table("city", {"sales": "sum", "profit": "sum"})
d.save("dashboard.html")                                   # offline=True embeds Plotly (~4.5 MB)
```
Automatic version: `Dashboard.auto(df)` or `p.bi("out.html", overwrite=False)`.

## Methods
| Method | Purpose |
| --- | --- |
| `kpi(label, agg, col, ratio, fmt, prefix, suffix, target, good, spark)` | number card; `agg` in sum, mean, count, distinct, min, max, median; `fmt` in auto, int, dec1, dec2, pct, compact, inr; `target` colours the card |
| `slicer(col, label)` | checkbox list (text), min/max (numbers), date range |
| `chart(kind, x, y, agg, color, title, span, top, sort, stack, horizontal, grain, value, bins, size, path, height, ylabel)` | kind in bar, line, area, pie, donut, treemap, scatter, hist, box, heatmap; `span` is width 1-12 of a 12-column grid; `grain` day/week/month/quarter/year |
| `table(rows, values, title, top, span)` | grouped table with data bars and totals |
| `to_html(offline, plotly_js)` / `save(path, offline)` | output; `offline=False` loads a pinned, integrity-checked Plotly from a CDN and needs internet; `offline=True` without Plotly installed raises `OptionalDependencyError` |

## Time and pivot tools
```python
p.time_table("date", "sales", freq="M")       # period, previous, change_pct, yoy_pct, ytd, rolling_3
p.pivot("city", "channel", "sales", totals=True, heat=True)
```

## Data model (small star schema)
```python
from plotlark import Model
m = Model().add("sales", sales).add("customers", cust)
m.relate("sales.customer_id", "customers.id")      # the "one" side must be unique
flat = m.flatten("sales")
m.measure("Margin", lambda d: d.profit.sum() / d.sales.sum())
m.eval("Margin", flat, by="segment")
```

## Limits to know
- The file contains your data. Share it only if the data may be shared.
- Above `max_rows` a **random sample** is used. The file shows a notice ("random sample of N of M rows") and a Python warning is raised; totals describe the sample. Raise `max_rows` for exact totals.
- `theme` must be `light`, `dark`, `auto` or a Plotlark theme name; anything else raises `InvalidValueError`.
- "Export CSV" prefixes text cells beginning with `= + - @` with a quote so spreadsheets do not run them as formulas.
- Everything is computed in the browser; very large files become slow.
