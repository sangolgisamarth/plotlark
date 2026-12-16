# Quickstart

```python
from plotlark import Plotter

p = Plotter.from_file("sales.csv")            # or Plotter(dataframe)
p.plot("line", x="date", y="sales")
p.plot("scatter", x="sales", y="profit", hue="city", title="Sales and profit")
```

## Settings: set once, override per chart
```python
p = Plotter(df, theme="midnight", palette="viridis", figsize=(9, 5))
p.plot("bar", x="city", y="sales")                          # uses the defaults
p.plot("bar", x="city", y="sales", theme="whitegrid")       # overrides for this chart
```
Settings: `theme context font_scale font_family palette color grid figsize dpi title xlabel ylabel legend
legend_loc rotate_x xlim ylim logx logy bar_labels despine figure_background axes_background save
overwrite show backend`.

`show=True` is the default. In a non-interactive (headless) Matplotlib backend nothing is displayed
and the call returns normally.

## Any other keyword goes to the underlying function
`p.plot("histogram", x="sales", bins=30, kde=True)`, `p.plot("line", x="date", y="sales", marker="o")`.
An option the underlying function does not accept raises `InvalidOptionError`.

## Multiple panels with `col=` / `row=`
`p.plot("scatter", x="a", y="b", col="city")` returns a Seaborn `FacetGrid` (Seaborn backend only).

## Recommendations (deterministic rules)
| Data | Suggested chart |
| --- | --- |
| date + numeric | line |
| two numeric | scatter |
| one numeric | histogram |
| category + numeric | box (many rows per category) or bar |
| several numeric | correlation heatmap |
| category only | count |

```python
p.recommend(x="date", y="sales")   # ('line', {...}, 'date and numeric column -> trend')
p.auto_plot(x="date", y="sales")   # draws it; you can always choose another chart yourself
```

## Analysis helpers
`p.correlation()`, `p.outliers("sales")`, `p.trend("date", "sales", window=7)`,
`p.compare("city", "sales")`, `p.regression_summary("ad", "sales")`, `p.insights()`.
Results name their method and assumptions. Correlation is not proof of cause.
