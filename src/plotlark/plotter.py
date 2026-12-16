import numbers

import pandas as pd

from .config import DEFAULTS
from .core import registry
from .core.engine import render
from .core.registry import all_names, catalog as _catalog
from .data import (clean_missing as _clean, describe as _describe, duplicates as _dups,
                   insights as _insights, load, missing_values as _missing, profile as _profile,
                   remove_duplicates as _dedupe, to_frame)
from .exceptions import InvalidOptionError
from .exports.image import save_figure
from .utils.helpers import did_you_mean


def _normalise_settings(d):
    """Back-compat: size=(w, h) meant figure size; spec uses figsize and size=<column>."""
    d = dict(d)
    size = d.get("size")
    if isinstance(size, (tuple, list)) and len(size) == 2 and all(isinstance(v, numbers.Real) for v in size):
        d["figsize"] = tuple(size)
        del d["size"]
    return d


class Plotter:
    """Set defaults once, draw any chart with one call.

        p = Plotter.from_file("sales.csv", theme="midnight")
        p.plot("scatter", x="sales", y="profit", hue="city")
        p.matplotlib("hist", column="sales")      # native Matplotlib
        p.seaborn("boxplot", x="city", y="sales") # native Seaborn
    """

    def __init__(self, data=None, **defaults):
        defaults = _normalise_settings(defaults)
        unknown = set(defaults) - set(DEFAULTS)
        if unknown:
            raise InvalidOptionError(
                f"Unknown setting(s): {', '.join(sorted(unknown))}. Valid settings: {', '.join(DEFAULTS)}")
        self.df = to_frame(data)
        self.defaults = {**DEFAULTS, **defaults}
        self.last = None
        self.explanation = None
        self.stats = None

    @classmethod
    def from_file(cls, path, read_options=None, max_bytes=None, **defaults):
        """Plotter.from_file("sales.csv") for csv, tsv, xlsx, xls, json or parquet.

        max_bytes refuses files larger than that many bytes (default: no limit)."""
        return cls(load(path, max_bytes=max_bytes, **(read_options or {})), **defaults)

    # ---- the main interface -------------------------------------------------------------
    def plot(self, chart_type, x=None, y=None, z=None, data=None, column=None, hue=None, size=None,
             style=None, title=None, xlabel=None, ylabel=None, figsize=None, backend=None,
             theme=None, palette=None, save=None, show=None, **options):
        """Draw one chart. See Plotter.charts() for the list; unknown options raise clear errors."""
        if isinstance(size, (tuple, list)):
            figsize, size = size, None
        for key, val in (("title", title), ("xlabel", xlabel), ("ylabel", ylabel), ("figsize", figsize),
                         ("backend", backend), ("theme", theme), ("palette", palette),
                         ("save", save), ("show", show)):
            if val is not None:
                options[key] = val
        args = {"x": x, "y": y, "z": z, "data": data, "column": column, "hue": hue, "size": size,
                "style": style}
        for k in ("labels", "values", "columns", "u", "v", "yerr"):
            if k in options:
                args[k] = options.pop(k)
        return render(self, chart_type, args, options)

    def matplotlib(self, name, x=None, y=None, z=None, **options):
        """Call a native Matplotlib function with columns: p.matplotlib("scatter", x="a", y="b")."""
        from .backends import matplotlib_native
        return matplotlib_native(self, name, self._native_args(x, y, z, options), options)

    def seaborn(self, name, x=None, y=None, **options):
        """Call a native Seaborn function by name: p.seaborn("boxplot", x="city", y="sales")."""
        from .backends import seaborn_native
        return seaborn_native(self, name, self._native_args(x, y, None, options), options)

    @staticmethod
    def _native_args(x, y, z, options):
        args = {"x": x, "y": y, "z": z}
        for k in ("data", "column", "hue", "size", "style", "labels", "values", "columns", "u", "v", "yerr"):
            if k in options:
                args[k] = options.pop(k)
        return args

    def __getattr__(self, name):
        if name.startswith("_") or name in ("df", "defaults", "last", "explanation", "stats"):
            raise AttributeError(name)
        if name in all_names():
            return lambda x=None, y=None, **options: self.plot(name, x, y, **options)
        raise AttributeError(f"'Plotter' has no chart or method '{name}'.{did_you_mean(name, all_names())} "
                             "Use Plotter.charts() to list charts.")

    @staticmethod
    def charts(status=None, family=None):
        """Table of every chart with family, backends and status."""
        return _catalog(status, family)

    # ---- automatic recommendations --------------------------------------------------------
    def recommend(self, x=None, y=None, columns=None):
        """(chart, arguments, reason) from column types; draws nothing."""
        from .visualization.specialized import recommend
        return recommend(self.df, x, y, columns)

    def auto_plot(self, x=None, y=None, columns=None, **options):
        """Draw the recommended chart. A suggestion, not a guarantee: you can always pick yourself."""
        chart, kw, reason = self.recommend(x, y, columns)
        if chart == "correlation" and columns is not None:
            kw = {**kw, "columns": list(columns)}
        self.explanation = f"{reason} [{chart}]"
        return self.plot(chart, **{**kw, **options})

    def auto(self, x, y=None, **options):
        return self.auto_plot(x, y, **options)

    # ---- data tools (never modify the original unless inplace=True) -------------------------
    def use(self, data):
        """Swap the data but keep every default."""
        self.df = to_frame(data)
        return self

    def profile(self):
        return _profile(self.df)

    def missing_values(self):
        return _missing(self.df)

    def duplicates(self, subset=None):
        return _dups(self.df, subset)

    def describe(self):
        return _describe(self.df)

    def clean_missing(self, strategy="drop", columns=None, inplace=False):
        out = _clean(self.df, strategy, columns)
        return self._result(out, inplace)

    def remove_duplicates(self, subset=None, inplace=False):
        return self._result(_dedupe(self.df, subset), inplace)

    def _result(self, df, inplace):
        if inplace:
            self.df = df
            return self
        new = Plotter(df)
        new.defaults = dict(self.defaults)
        return new

    # ---- analytics --------------------------------------------------------------------------
    def correlation(self, method="pearson", columns=None, plot=False, **options):
        """Correlation matrix (a DataFrame). plot=True also draws it."""
        from .statistics import correlation
        m = correlation(self.df, method, columns)
        if plot:
            self.plot("correlation", method=method, columns=columns, **options)
        return m

    def regression_summary(self, x, y):
        from .statistics import regression_summary
        return regression_summary(self.df, x, y)

    def insights(self, max_items=15):
        """Plain-English findings from offline rules (not an AI model)."""
        return _insights(self.df, max_items)

    def outliers(self, col, by=None, **options):
        from .statistics import outliers
        return outliers(self, col, by, **options)

    def trend(self, x, y, forecast=0, window=None, **options):
        from .statistics import trend
        return trend(self, x, y, forecast, window, **options)

    def compare(self, cat, num, **options):
        """Box plot + automatically chosen significance test (result in p.stats). Needs SciPy."""
        from .statistics import compare
        return compare(self, cat, num, **options)

    def ask(self, question, **options):
        """Keyword matcher: 'average sales by city' -> chart. Fixed rules, offline, not AI."""
        from .utils.ask import ask
        return ask(self, question, **options)

    # ---- multi-panel ------------------------------------------------------------------------
    def dashboard(self, specs, cols=2, **options):
        from .visualization.specialized import dashboard
        return dashboard(self, specs, cols, **options)

    def overview(self, max_numeric=6, **options):
        from .visualization.specialized import overview
        return overview(self, max_numeric, **options)

    # ---- export / display -----------------------------------------------------------------
    def save(self, path, dpi=None, overwrite=False, **kwargs):
        """Save the last chart as PNG, JPG, SVG, PDF or TIFF."""
        if self.last is None:
            raise InvalidOptionError("Nothing to save yet: draw a chart first.")
        from .core.result import figure_of
        return save_figure(figure_of(self.last), path, dpi=dpi or self.defaults["dpi"],
                           overwrite=overwrite, **kwargs)

    def report(self, path="report.html", title="Data report", overwrite=False, redact=False):
        """One self-contained HTML report (findings, overview charts, tables).

        redact=True writes a schema-only report (column names, types, missing counts): no values,
        charts, findings or sample rows, so the file is safer to share."""
        from .exports.report import report
        return report(self, path, title, overwrite, redact)

    def show(self):
        import matplotlib.pyplot as plt
        plt.show()

    def close(self):
        import matplotlib.pyplot as plt
        plt.close("all")

    # ---- optional add-ons (Plotly) -----------------------------------------------------------
    def interactive(self, kind, x=None, y=None, **options):
        """Zoom/hover Plotly chart (optional: pip install plotlark[interactive])."""
        from .interactive.plotly_charts import interactive
        return interactive(self, kind, x, y, **options)

    def bi(self, path=None, title="Dashboard", overwrite=False, **options):
        """Interactive HTML dashboard generated from your columns. Returns a Dashboard."""
        from pathlib import Path
        from .exceptions import OverwriteError
        from .interactive import Dashboard
        d = Dashboard.auto(self.df, title=title, theme=self.defaults["theme"],
                           palette=self.defaults["palette"], **options)
        if path:
            if Path(path).exists() and not overwrite:
                raise OverwriteError(f"'{path}' already exists. Pass overwrite=True to replace it.")
            d.save(path)
        return d

    def time_table(self, date, value, freq="M", agg="sum"):
        from .interactive import time_table
        return time_table(self.df, date, value, freq, agg)

    def pivot(self, rows, cols=None, values=None, agg="sum", totals=True, heat=False):
        from .interactive import pivot
        return pivot(self.df, rows, cols, values, agg, totals, heat)


def plot(data, chart_type, x=None, y=None, **options):
    """One-shot helper: plotlark.plot(df, "bar", "city", "sales")."""
    return Plotter(data).plot(chart_type, x, y, **options)
