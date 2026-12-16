# Troubleshooting

| Message / symptom | Cause and fix |
| --- | --- |
| `ColumnNotFoundError: Column 'x' ... Did you mean ...` | Column name typo; the message lists available columns. |
| `ColumnTypeError ... must be numeric` | The column holds text. Convert: `df["c"] = pd.to_numeric(df["c"])`. |
| `InvalidOptionError: Invalid option for chart ...` | A keyword the drawing function does not accept; check spelling and the chart's docs. |
| `BackendError ... not available on the 'x' backend` | Choose another backend or use `backend="auto"`. |
| `DataError ... complete regular grid` | Grid charts need every x/y combination. Use `contour`/`3d_surface` for scattered points. |
| `DataError: Duplicate column name(s)` | Rename: `df = df.loc[:, ~df.columns.duplicated()]`. |
| `InvalidValueError` | An option has an unsupported value (unknown aggregation, format, theme, frequency). The message lists valid choices. |
| `OverwriteError` | File exists; pass `overwrite=True`. |
| `OptionalDependencyError` | Install the named extra, for example `pip install "plotlark[scientific]"`. |
| Nothing is displayed | Headless backend (`Agg`). Save with `save=`, or use an interactive backend. |
| Warning: more than 20 figures open | Call `p.close()` or `plt.close("all")` in loops. |
| Dashboard is slow or huge | Reduce rows/columns before building, or lower the number of charts. |
