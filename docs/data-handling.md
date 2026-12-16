# Data handling

Inputs: CSV/TSV/TXT, Excel (`openpyxl`), JSON, Parquet, DataFrame, Series, NumPy arrays (1D/2D; use
`data=array` for images and matrices), dict, list of records.

Inspection: `profile()` (type, missing, unique, min/max/mean per column), `missing_values()`, `duplicates()`, `describe()`.

Cleaning returns a **new** `Plotter`; the original data is never modified unless you pass `inplace=True`:
```python
clean = p.clean_missing(strategy="median")        # drop, mean, median, mode, ffill, bfill, zero
unique = p.remove_duplicates()
p.clean_missing("drop", inplace=True)             # explicit instruction
```
Malformed or missing files raise `DataLoadError`; a missing optional engine raises `OptionalDependencyError`.
Grid charts (`pcolormesh`, `streamplot`, `3d_wireframe`, `3d_contour`) need a complete x/y grid and say so if not.
