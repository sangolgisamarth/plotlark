# Third-party notices

Plotlark does not bundle these packages' source code, except where noted. They are
installed as dependencies and are covered by their own licences. Check each project's current
licence before redistributing.

| Package | Role | Licence (verify upstream) |
| --- | --- | --- |
| Matplotlib | drawing | Matplotlib licence (PSF-based) |
| Seaborn | statistical chart functions | BSD-3-Clause |
| NumPy, pandas | data | BSD-3-Clause |
| SciPy (optional) | significance tests | BSD-3-Clause |
| openpyxl (optional) | read `.xlsx` | MIT |
| Plotly (optional) | interactive charts; **offline dashboards embed `plotly.js`** | MIT |

Dashboards written with `offline=True` contain a copy of plotly.js. When you redistribute such
a file, keep Plotly's MIT licence notice with it.

All trademarks belong to their owners. Plotlark is not affiliated with them.
