import pandas as pd
import seaborn as sns

from ..core.registry import add
from ._common import label_axes, legend
from ._figure_level import figure_level


# ---- bar ------------------------------------------------------------------------------
def _bar_sns(c):
    return c.sns_call(sns.barplot, ("x", "y", "hue"), defaults={"estimator": c.p["estimator"]})


def _grouped(c):
    d = c.frame("x", "y", "hue")
    if c.hue is None:
        return d.groupby(c.x, sort=True)[c.y].agg(c.p["estimator"]).to_frame(c.y)
    return d.pivot_table(index=c.x, columns=c.hue, values=c.y, aggfunc=c.p["estimator"])


def _bar_mpl(c):
    wide = _grouped(c)
    colors = c.colors(wide.shape[1]) if c.hue is not None else [c.main_color()]
    wide.plot(kind="bar", ax=c.ax, color=colors, rot=0, legend=c.hue is not None, **c.opts)
    label_axes(c, c.x, c.y)
    return c.ax


add("bar", "categorical", "Average (or other summary) of a value for each category",
    seaborn=_bar_sns, matplotlib=_bar_mpl, args=("x", "y", "hue"), required=("x",),
    numeric=("y",), params={"estimator": "mean"}, facet=("catplot", "bar"),
    example={"x": "g", "y": "a", "hue": "h"})


# ---- count ----------------------------------------------------------------------------
def _count_sns(c):
    return c.sns_call(sns.countplot, ("x", "y", "hue"))


def _count_mpl(c):
    c.unsupported("y")
    d = c.frame("x", "hue")
    if c.hue is None:
        d[c.x].value_counts().sort_index().plot(kind="bar", ax=c.ax, color=c.main_color(), rot=0, **c.opts)
    else:
        pd.crosstab(d[c.x], d[c.hue]).plot(kind="bar", ax=c.ax, color=c.colors(d[c.hue].nunique()),
                                           rot=0, **c.opts)
    label_axes(c, c.x, "Count")
    return c.ax


add("count", "categorical", "Number of rows in each category", seaborn=_count_sns,
    matplotlib=_count_mpl, args=("x", "y", "hue"), required_any=("x", "y"),
    arg_map={"column": "x"}, facet=("catplot", "count"), example={"x": "g", "hue": "h"})


# ---- strip / swarm / point ------------------------------------------------------------
for _name, _f, _what in (("strip", sns.stripplot, "Every observation, jittered, per category"),
                         ("swarm", sns.swarmplot, "Every observation, non-overlapping, per category"),
                         ("point", sns.pointplot, "Mean with confidence interval per category")):
    add(_name, "categorical", _what,
        seaborn=(lambda f: (lambda c: c.sns_call(f, ("x", "y", "hue"))))(_f),
        args=("x", "y", "hue"), required_any=("x", "y"), numeric=("y",),
        facet=("catplot", _name), example={"x": "g", "y": "a"})


# ---- cat (catplot) ----------------------------------------------------------------------
add("cat", "categorical", "Any categorical chart on a Seaborn grid (kind=, col=, row=)",
    seaborn=lambda c: figure_level(c, sns.catplot), args=("x", "y", "hue"),
    required_any=("x", "y"), numeric=("y",), figure_level=True,
    example={"x": "g", "y": "a", "kind": "violin"}, aliases=("catplot",))
