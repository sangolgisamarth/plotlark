"""Dashboards, data model, time-period analysis and pivot tables."""
import copy
import difflib
import json
import re
import warnings

import numpy as np
import pandas as pd
import seaborn as sns
from pandas.api.types import is_bool_dtype, is_datetime64_any_dtype as is_dt
from pandas.api.types import is_numeric_dtype as is_num

from ..exceptions import (ColumnNotFoundError, DataError, InvalidOptionError, InvalidValueError,
                          OptionalDependencyError)
from ..themes import THEMES
from ._bi_template import APP, CSS, HTML

AGGS = ("sum", "mean", "count", "distinct", "min", "max", "median")
FORMATS = ("auto", "int", "dec1", "dec2", "pct", "compact", "inr")
_VISUALS = ("bar", "line", "area", "pie", "donut", "treemap", "scatter", "hist",
            "box", "heatmap")
_DARK = ("dark", "midnight", "darkgrid")
from ._cdn import cdn_script_tag


def _resolve_theme(theme):
    """'dark', 'light' or 'auto'. Accepts Plotlark theme names; anything else is rejected."""
    if theme in _DARK:
        return "dark"
    if theme in ("light", "auto") or theme in THEMES:
        return theme if theme == "auto" else "light"
    raise InvalidValueError(f"Unknown dashboard theme {theme!r}. Use 'light', 'dark', 'auto' or a "
                            f"Plotlark theme name ({', '.join(THEMES)}).")


def _kind(s):
    if is_dt(s):
        return "date"
    if is_num(s) and not is_bool_dtype(s):
        return "num"
    return "cat"


class Dashboard:
    """Interactive, self-contained HTML dashboard (slicers, KPIs, cross-filtering, drill-down).

        d = Dashboard(df, title="Sales")
        d.kpi("Revenue", "sum", "sales", prefix="$", target=1e6)
        d.slicer("city"); d.slicer("date")
        d.chart("bar", x="city", y="sales", color="channel")
        d.save("dash.html")
    """

    def __init__(self, df, title="Dashboard", theme="light", palette="deep",
                 locale="en-US", max_rows=100_000, height=320):
        self.df = df
        self.title = title
        self.theme = _resolve_theme(theme)
        self.palette = palette
        self.locale = locale
        self.height = height
        self.max_rows = max_rows
        self._kpis, self._slicers, self._visuals = [], [], []

    # ---- building blocks -------------------------------------------------------------
    def kpi(self, label, agg="sum", col=None, ratio=None, fmt="auto", prefix="",
            suffix="", target=None, good="high", spark=True):
        """A number card. ratio=("profit", "sales") gives sum(profit)/sum(sales)."""
        if ratio:
            for c in ratio:
                self._col(c)
            spec = {"ratio": [[agg, ratio[0]], [agg, ratio[1]]]}
        else:
            if agg not in AGGS:
                raise InvalidValueError(f"Unknown aggregation '{agg}'. Choose from: {', '.join(AGGS)}")
            if agg != "count":
                self._col(col, numeric=agg not in ("distinct", "min", "max", "count"))
            spec = {"agg": agg, "col": col}
        self._check_fmt(fmt)
        self._kpis.append({"label": label, **spec, "fmt": fmt, "prefix": prefix,
                           "suffix": suffix, "target": target, "good": good, "spark": spark})
        return self

    def slicer(self, col, label=None):
        """A filter control: checkbox list (categories), min/max (numbers) or date range."""
        self._col(col)
        self._slicers.append({"col": col, "label": label or str(col)})
        return self

    def chart(self, kind, x=None, y=None, agg="sum", color=None, title=None, span=6,
              top=None, sort="value", stack=False, horizontal=False, grain=None,
              value=None, bins=20, size=None, path=None, height=None, ylabel=None):
        """Add a visual. x may be a list for drill-down: x=["region", "city"]."""
        if kind not in _VISUALS:
            raise InvalidValueError(f"Unknown visual '{kind}'. Choose from: {', '.join(_VISUALS)}")
        if agg not in AGGS:
            raise InvalidValueError(f"Unknown aggregation '{agg}'. Choose from: {', '.join(AGGS)}")
        for c in (x if isinstance(x, list) else [x]):
            if c is not None:
                self._col(str(c).split("@")[0])
        for c in (y, color, size, value):
            if c is not None:
                self._col(c)
        for c in (path or []):
            self._col(c.split("@")[0])
        if kind in ("bar", "line", "area", "pie", "donut") and x is None:
            raise InvalidValueError(f"'{kind}' needs x (the category or date column).")
        if kind in ("bar", "line", "area", "pie", "donut", "treemap") and agg != "count":
            if y is None:
                raise InvalidValueError(f"'{kind}' needs y (the column to add up) or agg='count'.")
        if kind == "heatmap" and not (x and y and (value or agg == "count")):
            raise InvalidValueError("'heatmap' needs x, y and value (or agg='count').")
        if kind == "treemap" and not path:
            raise InvalidValueError("'treemap' needs path=['region', 'city'].")
        if kind == "scatter" and not (x and y):
            raise InvalidValueError("'scatter' needs numeric x and y.")
        self._visuals.append({
            "type": kind, "x": x, "y": y, "agg": agg, "color": color,
            "title": title or self._auto_title(kind, x, y, agg), "span": span, "top": top,
            "sort": sort, "stack": stack, "horizontal": horizontal, "grain": grain,
            "value": value, "bins": bins, "size": size, "path": path,
            "height": height or self.height, "ylabel": ylabel})
        return self

    def table(self, rows, values, title=None, top=50, span=12):
        """Matrix/table with data bars. values={"sales": "sum", "profit": "sum"}."""
        rows = [rows] if isinstance(rows, str) else list(rows)
        for r in rows:
            self._col(r.split("@")[0])
        vals = []
        for col, agg in values.items():
            agg, fmt = (agg if isinstance(agg, tuple) else (agg, "auto"))
            if agg not in AGGS:
                raise InvalidValueError(f"Unknown aggregation '{agg}'. Choose from: {', '.join(AGGS)}")
            if agg != "count":
                self._col(col)
            vals.append({"col": col, "agg": agg, "fmt": fmt, "label": f"{agg} {col}"})
        self._visuals.append({"type": "table", "rows": rows, "values": vals,
                              "title": title or "Details", "span": span, "top": top})
        return self

    # ---- output ---------------------------------------------------------------------------
    def to_html(self, offline=True, plotly_js=None):
        spec = self._spec()
        if plotly_js is None:
            plotly_js = self._plotly_script(offline)
        parts = {"TITLE": _esc(self.title), "THEME": self.theme, "CSS": CSS, "APP": APP,
                 "SPEC": json.dumps(spec, ensure_ascii=False, allow_nan=False,
                                    default=_plain).replace("</", "<\\/"),
                 "PLOTLY": plotly_js}
        html = re.sub(r"__(TITLE|THEME|CSS|SPEC|APP|PLOTLY)__", lambda m: parts[m.group(1)], HTML)
        return html

    def save(self, path="dashboard.html", offline=True):
        """offline=True embeds Plotly (~4.5 MB, works without internet); False uses a CDN."""
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.to_html(offline=offline))
        return path

    @classmethod
    def auto(cls, df, title="Auto dashboard", **options):
        """A sensible dashboard built from the column types."""
        d = cls(df, title=title, **options)
        num = [c for c in df.columns if _kind(df[c]) == "num"
               and not (df[c].nunique() == len(df) and len(df) > 20)]
        dates = [c for c in df.columns if _kind(df[c]) == "date"]
        cats = [c for c in df.columns if _kind(df[c]) == "cat" and 2 <= df[c].nunique() <= 30]
        mean_words = ("rate", "pct", "percent", "ratio", "price", "score", "age", "avg", "temp")
        d.kpi("Rows", "count", spark=bool(dates))
        for c in num[:3]:
            d.kpi(c, "mean" if any(w in str(c).lower() for w in mean_words) else "sum", c)
        for c in dates[:1] + cats[:3]:
            d.slicer(c)
        if dates and num:
            span = (df[dates[0]].max() - df[dates[0]].min()).days if df[dates[0]].notna().any() else 0
            d.chart("line", x=dates[0], y=num[0], agg="sum", grain="month" if span > 60 else "day",
                    span=8, title=f"{num[0]} over time")
        if cats and num:
            d.chart("bar", x=cats[0], y=num[0], top=10, span=4 if dates else 6)
        if len(cats) > 1:
            d.chart("donut", x=cats[1], agg="count", span=4, title=f"Rows by {cats[1]}")
        if len(num) > 1:
            d.chart("scatter", x=num[0], y=num[1], color=cats[0] if cats else None, span=4)
        if num:
            d.chart("hist", x=num[0], span=4)
        if len(cats) > 1 and num:
            d.chart("heatmap", x=cats[0], y=cats[1], value=num[0], agg="sum", span=4)
        if cats and num:
            d.table(cats[0], {c: "sum" for c in num[:3]}, title=f"Summary by {cats[0]}")
        return d

    # ---- internals --------------------------------------------------------------------------
    def _col(self, name, numeric=False):
        if name is None:
            raise InvalidValueError("A column is required here.")
        if name not in self.df.columns:
            close = difflib.get_close_matches(str(name), [str(c) for c in self.df.columns], n=1)
            hint = f" Did you mean '{close[0]}'?" if close else ""
            raise ColumnNotFoundError(f"Column '{name}' not found.{hint} "
                             f"Available: {', '.join(map(str, self.df.columns))}")
        if numeric and _kind(self.df[name]) != "num":
            raise DataError(f"Column '{name}' is not numeric, so it cannot be summed or averaged. "
                             "Use agg='count' or 'distinct' instead.")
        return name

    @staticmethod
    def _check_fmt(fmt):
        if fmt not in FORMATS:
            raise InvalidValueError(f"Unknown format '{fmt}'. Choose from: {', '.join(FORMATS)}")

    @staticmethod
    def _auto_title(kind, x, y, agg):
        x = "/".join(x) if isinstance(x, list) else x
        return f"{agg} of {y} by {x}" if y and x else (f"{y} vs {x}" if kind == "scatter"
                                                        else f"{x}")

    def _used_columns(self):
        used = []

        def add(c):
            if c is not None:
                c = str(c).split("@")[0]
                if c not in used:
                    used.append(c)
        for k in self._kpis:
            add(k.get("col"))
            for r in k.get("ratio", []):
                add(r[1])
        for s in self._slicers:
            add(s["col"])
        for v in self._visuals:
            for key in ("y", "color", "size", "value"):
                add(v.get(key))
            for c in (v["x"] if isinstance(v.get("x"), list) else [v.get("x")]):
                add(c)
            for c in v.get("path") or []:
                add(c)
            for c in v.get("rows") or []:
                add(c)
            for x in v.get("values") or []:
                add(x["col"] if x["agg"] != "count" else None)
        return used

    def _spec(self):
        if not (self._kpis or self._slicers or self._visuals):
            raise InvalidValueError("Empty dashboard. Add kpi(), slicer() or chart() first.")
        df = self.df
        sampled = None
        if len(df) > self.max_rows:
            sampled = {"used": int(self.max_rows), "total": int(len(df))}
            warnings.warn(f"{len(df):,} rows is large for a single HTML file; using a "
                          f"{self.max_rows:,}-row sample. Raise max_rows to keep more.")
            df = df.sample(self.max_rows, random_state=0).sort_index()
        epoch = pd.Timestamp("1970-01-01")
        cols = {}
        for c in self._used_columns():
            s, kind = df[c], _kind(df[c])
            if kind == "date":
                ms = (s.dt.tz_localize(None) - epoch) / pd.Timedelta(milliseconds=1)
                vals = [None if pd.isna(v) else float(v) for v in ms]
            elif kind == "num":
                vals = [None if (pd.isna(v) or not np.isfinite(v)) else
                        (int(v) if float(v).is_integer() and abs(v) < 1e15 else float(v))
                        for v in s.astype(float)]
            else:
                vals = [None if pd.isna(v) else str(v) for v in s]
            cols[str(c)] = {"type": kind, "values": vals}
        date_col = next((c for c, v in cols.items() if v["type"] == "date"), None)
        visuals = copy.deepcopy(self._visuals)
        for i, v in enumerate(visuals):
            v["id"] = f"v{i}"
            if v.get("grain") and v["type"] in ("bar", "line", "area", "pie", "donut", "box") \
                    and isinstance(v["x"], str) and cols.get(v["x"], {}).get("type") == "date":
                v["x"] = f"{v['x']}@{v['grain']}"
            v["span"] = max(1, min(12, v["span"]))
        return {"title": self.title, "n": len(df), "columns": cols, "kpis": self._kpis,
                "slicers": self._slicers, "visuals": visuals, "dateCol": date_col,
                "palette": sns.color_palette(self.palette, 10).as_hex(), "locale": self.locale,
                "height": self.height, "sampled": sampled}

    @staticmethod
    def _plotly_script(offline):
        if offline:
            try:
                from plotly.offline import get_plotlyjs
            except ImportError:
                raise OptionalDependencyError(
                    "An offline dashboard needs Plotly: pip install plotlark[interactive]. "
                    "Or pass offline=False to load a pinned, integrity-checked copy from the "
                    "internet instead.") from None
            return get_plotlyjs().replace("</script", "<\\/script")
        warnings.warn("offline=False: this dashboard loads Plotly from cdn.plot.ly (pinned version, "
                      "integrity-checked), so opening it needs an internet connection.", stacklevel=3)
        return "</script>" + cdn_script_tag() + "<script>"


def _plain(o):
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError(f"Cannot serialise {type(o).__name__}")


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---- time intelligence -------------------------------------------------------------------
_LAG = {"D": 365, "W": 52, "M": 12, "Q": 4, "Y": 1}


def time_table(df, date, value, freq="M", agg="sum"):
    """Period value with previous period, % change, year-over-year, YTD and rolling average."""
    for c in (date, value):
        if c not in df.columns:
            raise ColumnNotFoundError(f"Column '{c}' not found. Available: {', '.join(map(str, df.columns))}")
    if freq not in _LAG:
        raise InvalidValueError(f"freq must be one of {', '.join(_LAG)}")
    if not is_dt(df[date]):
        raise InvalidValueError(f"'{date}' is not a datetime column. Use pd.to_datetime first.")
    d = df[[date, value]].dropna()
    per = d[date].dt.to_period(freq)
    s = d.groupby(per)[value].agg(agg)
    s = s.reindex(pd.period_range(s.index.min(), s.index.max(), freq=freq))
    if agg in ("sum", "count"):
        s = s.fillna(0)
    out = pd.DataFrame({"period": s.index.start_time, value: s.values})
    out["previous"] = out[value].shift(1)
    out["change_pct"] = (out[value] / out["previous"] - 1) * 100
    out["yoy_pct"] = (out[value] / out[value].shift(_LAG[freq]) - 1) * 100
    out["ytd"] = out.groupby(out["period"].dt.year)[value].cumsum()
    out["rolling_3"] = out[value].rolling(3, min_periods=1).mean()
    return out.replace([np.inf, -np.inf], np.nan)


# ---- matrix / pivot ------------------------------------------------------------------------
def pivot(df, rows, cols=None, values=None, agg="sum", totals=True, heat=False):
    """Pivot table with totals. heat=True returns a colour-scaled Styler."""
    m = pd.pivot_table(df, index=rows, columns=cols, values=values, aggfunc=agg,
                       margins=totals, margins_name="Total", fill_value=0 if agg == "sum" else np.nan)
    if heat:
        try:
            import jinja2  # noqa: F401  (pandas Styler dependency)
        except ImportError as e:
            raise ImportError("pivot(heat=True) needs jinja2: pip install 'plotlark[style]'") from e
        body = m.iloc[:-1, :-1] if totals and cols else m
        return m.style.background_gradient(cmap="Blues", subset=body.columns if not cols
                                           else pd.IndexSlice[body.index, body.columns]
                                           ).format("{:,.1f}")
    return m


# ---- data model ------------------------------------------------------------------------------
class Model:
    """Tables, relationships and measures (a small star-schema model).

        m = Model().add("sales", sales).add("customers", cust)
        m.relate("sales.customer_id", "customers.id")
        flat = m.flatten("sales")                     # sales joined with customer columns
        m.measure("Margin %", lambda d: d.profit.sum() / d.sales.sum())
        m.eval("Margin %", flat, by="segment")
    """

    def __init__(self):
        self.tables, self.relations, self.measures = {}, [], {}

    def add(self, name, df):
        self.tables[name] = df
        return self

    def relate(self, many, one):
        """many='sales.customer_id', one='customers.id' (the 'one' side must be unique)."""
        (t1, c1), (t2, c2) = (s.split(".", 1) for s in (many, one))
        for t, c in ((t1, c1), (t2, c2)):
            if t not in self.tables:
                raise InvalidValueError(f"Unknown table '{t}'. Tables: {', '.join(self.tables)}")
            if c not in self.tables[t].columns:
                raise InvalidValueError(f"Column '{c}' not in table '{t}'.")
        if self.tables[t2][c2].duplicated().any():
            raise InvalidValueError(f"'{t2}.{c2}' has duplicate values, so it cannot be the 'one' side "
                             "of a relationship (joining would duplicate rows).")
        self.relations.append((t1, c1, t2, c2))
        return self

    def check(self):
        """Relationship health: rows in the 'many' table with no match on the 'one' side."""
        out = []
        for t1, c1, t2, c2 in self.relations:
            miss = ~self.tables[t1][c1].isin(self.tables[t2][c2]) & self.tables[t1][c1].notna()
            out.append(f"{t1}.{c1} -> {t2}.{c2}: "
                       + (f"{int(miss.sum())} unmatched row(s)" if miss.any() else "ok"))
        return out

    def flatten(self, fact):
        """Join every related table onto the fact table (follows chains of relationships)."""
        if fact not in self.tables:
            raise InvalidValueError(f"Unknown table '{fact}'. Tables: {', '.join(self.tables)}")
        out, done, todo = self.tables[fact].copy(), {fact}, [fact]
        names = {fact: {c: c for c in out.columns}}
        while todo:
            cur = todo.pop(0)
            for t1, c1, t2, c2 in self.relations:
                if t1 == cur and t2 not in done:
                    dim = self.tables[t2].copy()
                    key = names[cur][c1]
                    keep = {c: (c if c not in out.columns else f"{t2}_{c}")
                            for c in dim.columns if c != c2}
                    dim = dim.rename(columns={**keep, c2: "__key__"})
                    out = out.merge(dim, how="left", left_on=key, right_on="__key__",
                                    validate="m:1").drop(columns="__key__")
                    names[t2] = {**keep, c2: key}
                    done.add(t2)
                    todo.append(t2)
        return out

    def measure(self, name, func):
        """Register a reusable calculation: func(dataframe) -> number."""
        self.measures[name] = func
        return self

    def eval(self, name, df, by=None):
        """Evaluate a measure on a DataFrame, optionally per group."""
        if name not in self.measures:
            close = difflib.get_close_matches(name, list(self.measures), n=1)
            hint = f" Did you mean '{close[0]}'?" if close else ""
            raise InvalidValueError(f"Unknown measure '{name}'.{hint}")
        f = self.measures[name]
        if by is None:
            return f(df)
        return pd.Series({k: f(g) for k, g in df.groupby(by)}, name=name)
