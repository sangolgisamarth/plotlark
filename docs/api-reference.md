# API reference

## `Plotter(data=None, **settings)`
`data`: DataFrame, Series, NumPy array (1D/2D), dict or list of records. `Plotter.from_file(path, read_options=None, **settings)`
reads csv, tsv, txt, xlsx, xls, json, parquet.

## `Plotter.plot(chart_type, x, y, z, data, column, hue, size, style, title, xlabel, ylabel, figsize, backend, theme, palette, save, show, **options)`
- `column=` is accepted for single-variable charts (alias of `x`; of `y` for box/violin/boxen).
- `data=`: a DataFrame replaces the table for this call; for matrix charts (`heatmap`, `matrix`, `correlation`,
  `clustermap`, `imshow`) it is `"correlation"` or a matrix/array.
- `size=`: a column name (bubble size). A `(w, h)` tuple is accepted as `figsize` for backward compatibility.
- `backend`: `"auto"` (default), `"seaborn"`, `"matplotlib"`. *Deviation from the draft spec, which names `seaborn` as
  the default: `auto` uses Seaborn whenever the chart has a Seaborn implementation, and otherwise Matplotlib, so
  Matplotlib-only charts (pie, 3D, hexbin...) work without extra flags.*
- Chart-specific parameters (consumed by plotlark): e.g. `window`, `periods`, `period`, `model`, `degree`, `fs`,
  `hole`, `order`, `estimator`, `method`, `agg`, `kind`.
- Other keywords go to the Matplotlib/Seaborn function.

## What each call returns
| Chart type | Returns |
| --- | --- |
| Axes-level (scatter, line, bar, histogram, box, heatmap, pie, contour...) | `matplotlib.axes.Axes` |
| 3D charts | `mpl_toolkits.mplot3d.Axes3D` |
| Figure-level (`pairplot`, `jointplot`, `lmplot`, `relplot`, `displot`, `cat`, `clustermap`, and any chart given `col=`/`row=`) | Seaborn `PairGrid` / `JointGrid` / `FacetGrid` / `ClusterGrid` |
| `seasonal_decomposition`, `dashboard()`, `overview()` | `matplotlib.figure.Figure` |

`p.last` always holds the latest result; `p.save(path)` saves its figure.

## Exceptions (all inherit `PlotlarkError`)
`ColumnNotFoundError`, `ColumnTypeError`, `DataError`, `EmptyDataError`, `DataLoadError`, `UnknownChartError`,
`InvalidOptionError`, `InvalidValueError`, `BackendError`, `OptionalDependencyError`, `ExportError`, `OverwriteError`.
They also inherit `ValueError`/`TypeError`/`ImportError`/`FileExistsError` where that was the natural type.

## Other methods
Native: `matplotlib(name, ...)`, `seaborn(name, ...)`. Catalog: `Plotter.charts(status=None, family=None)`.
Recommend: `recommend()`, `auto_plot()`. Data: `profile() missing_values() duplicates() describe()
clean_missing(strategy, columns, inplace) remove_duplicates(subset, inplace) use(data)`.
Analysis: `correlation() regression_summary() insights() outliers() trend() compare() ask()`.
Panels: `dashboard(specs, cols)`, `overview()`. Export: `save()`, `report()`.
Optional (Plotly): `interactive()`, `bi()`, `time_table()`, `pivot()`; classes `Dashboard`, `Model`.

## Analysis methods
| Method | Returns |
| --- | --- |
| `correlation(method="pearson", columns=None, plot=False)` | correlation DataFrame (`pearson`, `spearman`, `kendall`) |
| `regression_summary(x, y)` | dict: slope, intercept, r_squared, n, method, assumptions (+ p_value, slope_stderr with SciPy) |
| `outliers(col, by=None)` | `(Axes, DataFrame of outlier rows)` using the 1.5 x IQR rule |
| `trend(x, y, forecast=0, window=None)` | `Axes`; details in `p.stats` |
| `compare(cat, num)` | box plot with test result in `p.stats` (Welch t / Mann-Whitney / ANOVA / Kruskal-Wallis; needs SciPy) |
| `insights(max_items=15)` | list of plain-English findings |
| `profile()`, `missing_values()`, `duplicates(subset)`, `describe()` | DataFrames |
| `time_table(date, value, freq, agg)`, `pivot(rows, cols, values, agg, totals, heat)` | DataFrame / Styler |

## `Dashboard`, `Model`
See [Dashboards](dashboards.md).

## Module-level
`plotlark.plot(data, chart, x, y, **options)` one-shot helper; `catalog()`; `THEMES`, `available_themes()`; `KINDS`.
