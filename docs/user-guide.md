# User guide

## 1. The Plotter
```python
from plotlark import Plotter
p = Plotter(df)                     # DataFrame, Series, array, dict, list of records
p = Plotter.from_file("data.csv")   # csv tsv txt xlsx xls json parquet
p.use(other_df)                     # swap data, keep settings
```

## 2. Drawing a chart
```python
p.plot(chart, x=None, y=None, z=None, hue=None, size=None, style=None, column=None, data=None, **options)
```
`chart` is a name from the [catalog](chart-catalog.md) or an alias (`hist`, `reg`, `scatter3d`...).
Shortcut: `p.scatter("a", "b")` is `p.plot("scatter", "a", "b")`. List charts with `Plotter.charts()`.

| Argument | Meaning |
| --- | --- |
| `x`, `y`, `z` | column names |
| `hue` | colour by a column |
| `size` | a **column** controlling marker size (bubble). A `(w, h)` tuple is treated as `figsize`. |
| `style` | marker or line style by a column (Seaborn backend) |
| `column` | single-variable charts (alias of `x`) |
| `data` | a DataFrame for this call, or `"correlation"` / a matrix for matrix charts |

## 3. Settings: set once, override per chart
`theme context font_scale font_family palette color grid figsize dpi title xlabel ylabel legend
legend_loc rotate_x xlim ylim logx logy bar_labels despine figure_background axes_background
save overwrite show backend`

```python
p = Plotter(df, theme="darkgrid", palette="okabe_ito", figsize=(9, 5))
p.plot("bar", x="city", y="sales")                  # uses the defaults
p.plot("bar", x="city", y="sales", theme="white")   # this chart only
```
An unknown setting raises `InvalidOptionError` and lists the valid ones.

Column labels: strings, or integers when the table has integer column labels (for example a frame built from a
NumPy array). On such tables a literal integer argument such as `yerr=1` is read as column `1`; use a float (`1.0`)
or an array for a literal value. Duplicate column names are rejected with a `DataError`.

## 4. Chart-specific parameters
Consumed by Plotlark: `estimator` (bar, grouped_bar), `order` (regression), `hole` (donut),
`window` (rolling), `period`/`model` (seasonal_decomposition), `periods`/`degree` (forecast),
`fs` (spectrogram), `method` (correlation), `agg` (heatmap pivot), `kind` (jointplot, distribution).
All other keywords go to the underlying drawing function; an invalid one raises `InvalidOptionError`.

## 5. Backends
`backend="auto"` (default) uses the Seaborn implementation when a chart has one, otherwise Matplotlib.
Request one explicitly with `backend="matplotlib"` or `"seaborn"`; if the chart lacks it you get a
`BackendError` (nothing is substituted). The two implementations can differ visually: for example,
Matplotlib-backend histograms with `hue` use automatic bins per group.

## 6. Panels
`col=` / `row=` on `scatter line histogram kde ecdf bar count box violin strip swarm point regression`
switches to a grid (Seaborn backend) and returns a grid object:
```python
g = p.plot("scatter", x="sales", y="profit", col="city")
g.figure.savefig("panels.png")
```
Several different charts in one figure: `p.dashboard([("bar","city","sales"), ("hist","profit")], cols=2)`.
Quick overview of every column: `p.overview()`.

## 7. Saving and showing
```python
p.plot("line", x="date", y="sales", save="line.png")   # at draw time
p.save("line.pdf", dpi=300)                            # the last chart
```
Existing files raise `OverwriteError` unless `overwrite=True`. `show=False` suppresses display.
`p.close()` closes all open figures; do this in loops that draw many charts.

## 8. Working with the result
`ax = p.plot(...)` gives a Matplotlib `Axes` (3D charts: `Axes3D`; grids: Seaborn grid objects).
To draw into your own layout pass `ax=`:
```python
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2)
p.plot("hist", column="sales", ax=axes[0])
p.plot("box", x="city", y="sales", ax=axes[1])
```

## 9. Recommendations and questions
`p.recommend()` returns `(chart, arguments, reason)`; `p.auto_plot()` draws it.
`p.ask("average sales by city")` maps keywords to a chart using fixed rules. It raises `ValueError`
when no column name appears in the question.

## 10. Choosing a chart
| You want to show | Use |
| --- | --- |
| trend over time | `line`, `rolling`, `area`, `step` |
| relationship of two numbers | `scatter`, `regression`, `hexbin` (many points), `bubble` (third value) |
| distribution of one number | `histogram`, `kde`, `ecdf`, `box`, `violin` |
| compare groups | `bar`, `box`, `violin`, `strip`, `point`; `p.compare()` adds a test |
| share of a whole | `pie`, `donut`, `stacked_bar` (use bars when there are many categories) |
| many numeric columns | `correlation`, `pairplot`, `clustermap` |
| gridded or scientific data | `contour`, `pcolormesh`, `streamplot`, `quiver`, `3d_surface` |
