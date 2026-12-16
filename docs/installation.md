# Installation

Python 3.9 or newer. Core dependencies: Matplotlib 3.7+, Seaborn 0.13+, NumPy, pandas 2.0+.

```bash
pip install plotlark
```

| Extra | Adds | Needed for |
| --- | --- | --- |
| `scientific` | SciPy | `compare()` significance tests, `regression_summary()` p-values, Kendall correlation |
| `stats` | statsmodels | reserved for future statistical models (not required by any current chart) |
| `excel` | openpyxl | reading `.xlsx` |
| `interactive` | Plotly | `interactive()` charts and an offline `Dashboard` file |
| `all` | all of the above | |

Core dependencies are only Matplotlib, Seaborn, NumPy and Pandas. Reading `.xls` also needs `xlrd`.
After installing, nothing in the core package needs an internet connection.

Development: `pip install -e ".[test]"` then `pytest`.

## Verify
```bash
python -c "import plotlark; print(plotlark.__version__)"
plotlark --charts | head
```

## Headless servers and notebooks
- Servers without a display: set `MPLBACKEND=Agg`. Charts are not shown but can be saved.
- Jupyter: charts display inline; pass `show=False` to stop duplicate display when you also return the object.
