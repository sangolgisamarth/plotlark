import numpy as np
import seaborn as sns

from ..core.registry import add
from ._common import label_axes, legend, scale_sizes, colorbar


# ---- scatter --------------------------------------------------------------------------
def _scatter_sns(c):
    return c.sns_call(sns.scatterplot, ("x", "y", "hue", "size", "style"))


def _scatter_mpl(c):
    c.unsupported("style")
    d = c.frame("x", "y", "hue", "size")
    size = c.a.get("size")
    for label, sub, color in c.groups(d):
        kw = dict(c.opts)
        if size is not None and "s" not in kw:
            kw["s"] = scale_sizes(sub[size], 20, 200)
        c.ax.scatter(sub[c.x], sub[c.y], color=color, label=label, **kw)
    label_axes(c, c.x, c.y)
    legend(c, c.hue)
    return c.ax


add("scatter", "relational", "Relationship between two variables",
    seaborn=_scatter_sns, matplotlib=_scatter_mpl,
    args=("x", "y", "hue", "size", "style"), required=("x", "y"),
    numeric=("x", "y"), datetime_ok=("x",), facet=("relplot", "scatter"),
    example={"x": "a", "y": "b", "hue": "g"})


# ---- line -----------------------------------------------------------------------------
def _line_sns(c):
    return c.sns_call(sns.lineplot, ("x", "y", "hue", "size", "style"))


def _line_mpl(c):
    c.unsupported("style", "size")
    d = c.frame("x", "y", "hue").sort_values(c.x)
    for label, sub, color in c.groups(d):
        c.ax.plot(sub[c.x], sub[c.y], color=color, label=label, **c.opts)
    label_axes(c, c.x, c.y)
    legend(c, c.hue)
    return c.ax


add("line", "relational", "Trends and continuous values", seaborn=_line_sns, matplotlib=_line_mpl,
    args=("x", "y", "hue", "size", "style"), required=("x", "y"), numeric=("y",),
    datetime_ok=("x",), facet=("relplot", "line"), example={"x": "a", "y": "b"})


# ---- bubble ---------------------------------------------------------------------------
def _bubble_sns(c):
    return c.sns_call(sns.scatterplot, ("x", "y", "hue", "size"),
                      defaults={"sizes": (40, 800), "alpha": 0.6})


def _bubble_mpl(c):
    d = c.frame("x", "y", "hue", "size")
    for label, sub, color in c.groups(d):
        kw = {"alpha": 0.6, **c.opts}
        c.ax.scatter(sub[c.x], sub[c.y], s=scale_sizes(sub[c.size], 40, 800), color=color,
                     label=label, edgecolor="white", **kw)
    label_axes(c, c.x, c.y)
    legend(c, c.hue)
    return c.ax


add("bubble", "relational", "Two variables plus a third shown as marker size",
    seaborn=_bubble_sns, matplotlib=_bubble_mpl,
    args=("x", "y", "size", "hue"), required=("x", "y", "size"), numeric=("x", "y", "size"),
    example={"x": "a", "y": "b", "size": "c"})


# ---- hexbin ---------------------------------------------------------------------------
def _hexbin(c):
    d = c.frame("x", "y")
    kw = {"gridsize": 25, "cmap": "viridis", "mincnt": 1, **c.opts}
    hb = c.ax.hexbin(d[c.x], d[c.y], **kw)
    colorbar(c, hb, "count")
    label_axes(c, c.x, c.y)
    return c.ax


add("hexbin", "relational", "Dense two-dimensional observations in hexagonal bins",
    matplotlib=_hexbin, args=("x", "y"), required=("x", "y"), numeric=("x", "y"),
    example={"x": "a", "y": "b"})


# ---- regression -----------------------------------------------------------------------
def _reg_sns(c):
    return c.sns_call(sns.regplot, ("x", "y"))


def _reg_mpl(c):
    d = c.frame("x", "y")
    order = c.p["order"]
    color = c.main_color()
    c.ax.scatter(d[c.x], d[c.y], color=color, alpha=0.7, **c.opts)
    xs = np.linspace(d[c.x].min(), d[c.x].max(), 200)
    coef = np.polyfit(d[c.x], d[c.y], order)
    c.ax.plot(xs, np.polyval(coef, xs), color="crimson", lw=2, label=f"order-{order} fit")
    label_axes(c, c.x, c.y)
    legend(c)
    return c.ax


add("regression", "relational", "Relationship with a fitted regression line",
    seaborn=_reg_sns, matplotlib=_reg_mpl, args=("x", "y"), required=("x", "y"),
    numeric=("x", "y"), params={"order": 1}, aliases=("reg",), facet=("lmplot", None),
    example={"x": "a", "y": "b"})
