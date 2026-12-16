import numpy as np
import pandas as pd
import seaborn as sns

from ..core.registry import add
from ..exceptions import DataError
from ._common import label_axes, legend


# ---- pie / donut ----------------------------------------------------------------------
def _pie_data(c):
    d = c.frame("x", "y")
    if c.y is None:
        s = d[c.x].value_counts()
    else:
        s = d.groupby(c.x)[c.y].sum()
    if (s < 0).any():
        raise DataError("Pie and donut charts need non-negative values.")
    if s.sum() == 0:
        raise DataError("All values are zero, so there is nothing to show as slices.")
    return s


def _pie(c, hole=None):
    s = _pie_data(c)
    kw = {"autopct": "%1.1f%%", "startangle": 90, "colors": c.colors(len(s)), **c.opts}
    kw.setdefault("wedgeprops", {"edgecolor": "white", **({"width": hole} if hole else {})})
    c.ax.pie(s.values, labels=[str(i) for i in s.index], **kw)
    c.ax.set_aspect("equal")
    c.ax.grid(False)
    return c.ax


add("pie", "composition", "Share of each category in a whole", matplotlib=_pie,
    args=("x", "y"), required=("x",), numeric=("y",),
    arg_map={"labels": "x", "values": "y", "column": "x"}, example={"x": "g", "y": "c"})
add("donut", "composition", "Pie chart with a hole", matplotlib=lambda c: _pie(c, c.p["hole"]),
    args=("x", "y"), required=("x",), numeric=("y",), params={"hole": 0.4},
    arg_map={"labels": "x", "values": "y", "column": "x"}, example={"x": "g", "y": "c"})


# ---- stacked / grouped bars -------------------------------------------------------------
def _stacked(c):
    d = c.frame("x", "y", "hue")
    wide = d.pivot_table(index=c.x, columns=c.hue, values=c.y, aggfunc="sum").fillna(0)
    wide.plot(kind="bar", stacked=True, ax=c.ax, rot=0, color=c.colors(wide.shape[1]), **c.opts)
    label_axes(c, c.x, c.y)
    return c.ax


add("stacked_bar", "composition", "Parts of a total stacked within each category", matplotlib=_stacked,
    args=("x", "y", "hue"), required=("x", "y", "hue"), numeric=("y",), aliases=("stacked",),
    example={"x": "g", "y": "c", "hue": "h"})


def _grouped_sns(c):
    return c.sns_call(sns.barplot, ("x", "y", "hue"), defaults={"estimator": c.p["estimator"]})


def _grouped_mpl(c):
    d = c.frame("x", "y", "hue")
    wide = d.pivot_table(index=c.x, columns=c.hue, values=c.y, aggfunc=c.p["estimator"])
    wide.plot(kind="bar", ax=c.ax, rot=0, color=c.colors(wide.shape[1]), **c.opts)
    label_axes(c, c.x, c.y)
    return c.ax


add("grouped_bar", "composition", "Side-by-side bars for each group within a category",
    seaborn=_grouped_sns, matplotlib=_grouped_mpl, args=("x", "y", "hue"),
    required=("x", "y", "hue"), numeric=("y",), params={"estimator": "mean"},
    example={"x": "g", "y": "c", "hue": "h"})


# ---- area / stackplot -----------------------------------------------------------------------
def _area(c):
    d = c.frame("x", "y", "hue").sort_values(c.x)
    if c.hue is None:
        color = c.main_color()
        c.ax.fill_between(d[c.x], d[c.y], alpha=c.opts.pop("alpha", 0.35), color=color)
        c.ax.plot(d[c.x], d[c.y], color=color, **c.opts)
    else:
        wide = d.pivot_table(index=c.x, columns=c.hue, values=c.y, aggfunc="sum").fillna(0)
        c.ax.stackplot(wide.index, wide.T.values, labels=[str(k) for k in wide.columns],
                       colors=c.colors(wide.shape[1]), alpha=c.opts.pop("alpha", 0.8), **c.opts)
        c.ax.legend()
    label_axes(c, c.x, c.y)
    return c.ax


add("area", "composition", "Filled trend, stacked by group when hue is given", matplotlib=_area,
    args=("x", "y", "hue"), required=("x", "y"), numeric=("y",), datetime_ok=("x",),
    example={"x": "date", "y": "c"})


def _stackplot(c):
    cols = c.cols("y")
    d = c.df[c.cols("x") + cols].dropna().sort_values(c.x)
    c.ax.stackplot(d[c.x], [d[k] for k in cols], labels=cols, colors=c.colors(len(cols)), **c.opts)
    c.ax.legend()
    label_axes(c, c.x)
    return c.ax


add("stackplot", "composition", "Several columns stacked over x", matplotlib=_stackplot,
    args=("x", "y"), required=("x", "y"), numeric=("y",), datetime_ok=("x",),
    example={"x": "date", "y": ["a", "c"]})
