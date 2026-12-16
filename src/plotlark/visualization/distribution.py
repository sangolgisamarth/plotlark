import numpy as np
import seaborn as sns

from ..core.registry import add
from ._common import colorbar, label_axes, legend


# ---- histogram ------------------------------------------------------------------------
def _hist_sns(c):
    return c.sns_call(sns.histplot, ("x", "y", "hue"))


def _hist_mpl(c):
    c.unsupported("y")
    d = c.frame("x", "hue")
    groups = c.groups(d)
    kw = {"bins": "auto", **c.opts}
    if len(groups) > 1:
        kw.setdefault("alpha", 0.6)
    for label, sub, color in groups:
        c.ax.hist(sub[c.x], color=color, label=label, edgecolor="white", **kw)
    label_axes(c, c.x, "Count")
    legend(c, c.hue)
    return c.ax


add("histogram", "distribution", "Frequency distribution", seaborn=_hist_sns, matplotlib=_hist_mpl,
    args=("x", "y", "hue"), required_any=("x", "y"), numeric=("x", "y"),
    arg_map={"column": "x"}, aliases=("hist",), facet=("displot", "hist"),
    example={"x": "a", "hue": "g"})


# ---- kde ------------------------------------------------------------------------------
add("kde", "distribution", "Smoothed distribution",
    seaborn=lambda c: c.sns_call(sns.kdeplot, ("x", "y", "hue")),
    args=("x", "y", "hue"), required_any=("x", "y"), numeric=("x", "y"),
    arg_map={"column": "x"}, facet=("displot", "kde"), example={"x": "a", "hue": "g"})


# ---- ecdf -----------------------------------------------------------------------------
def _ecdf_mpl(c):
    d = c.frame("x", "hue")
    for label, sub, color in c.groups(d):
        v = np.sort(sub[c.x].to_numpy())
        c.ax.step(v, np.arange(1, len(v) + 1) / len(v), where="post", color=color, label=label, **c.opts)
    label_axes(c, c.x, "Proportion")
    legend(c, c.hue)
    return c.ax


add("ecdf", "distribution", "Cumulative distribution",
    seaborn=lambda c: c.sns_call(sns.ecdfplot, ("x", "y", "hue")), matplotlib=_ecdf_mpl,
    args=("x", "y", "hue"), required_any=("x", "y"), numeric=("x", "y"),
    arg_map={"column": "x"}, facet=("displot", "ecdf"), example={"x": "a", "hue": "g"})


# ---- rug ------------------------------------------------------------------------------
add("rug", "distribution", "Individual observation positions",
    seaborn=lambda c: c.sns_call(sns.rugplot, ("x", "y", "hue")),
    args=("x", "y", "hue"), required_any=("x", "y"), numeric=("x", "y"),
    arg_map={"column": "x"}, example={"x": "a"})


# ---- box / violin / boxen -------------------------------------------------------------
def _by_category(c):
    """[(label, values)] for numeric column grouped by x (or one group)."""
    d = c.frame("x", "y")
    if c.x is not None and c.y is not None:
        return [(str(k), g[c.y].to_numpy()) for k, g in d.groupby(c.x, sort=True)]
    col = c.y or c.x
    return [(col, d[col].to_numpy())]


def _style_boxes(c, parts):
    colors = c.colors(len(parts["boxes"]))
    for patch, col in zip(parts["boxes"], colors):
        patch.set_facecolor(col)
        patch.set_alpha(0.8)


def _ticks(c, labels):
    c.ax.set_xticks(range(1, len(labels) + 1))
    c.ax.set_xticklabels(labels)


def _box_mpl(c):
    c.unsupported("hue")
    groups = _by_category(c)
    parts = c.ax.boxplot([v for _, v in groups], patch_artist=True, **c.opts)
    _style_boxes(c, parts)
    _ticks(c, [k for k, _ in groups])
    label_axes(c, c.x, c.y)
    return c.ax


def _violin_mpl(c):
    c.unsupported("hue")
    groups = _by_category(c)
    parts = c.ax.violinplot([v for _, v in groups], showmedians=True, **c.opts)
    for body, col in zip(parts["bodies"], c.colors(len(groups))):
        body.set_facecolor(col)
        body.set_alpha(0.75)
    _ticks(c, [k for k, _ in groups])
    label_axes(c, c.x, c.y)
    return c.ax


for _name, _sf, _mf, _kind in (("box", sns.boxplot, _box_mpl, "box"),
                               ("violin", sns.violinplot, _violin_mpl, "violin"),
                               ("boxen", sns.boxenplot, None, "boxen")):
    add(_name, "distribution", {"box": "Quartiles and outliers", "violin": "Distribution shape",
                                "boxen": "Distribution across many quantiles"}[_name],
        seaborn=(lambda f: (lambda c: c.sns_call(f, ("x", "y", "hue"))))(_sf), matplotlib=_mf,
        args=("x", "y", "hue"), required_any=("x", "y"), numeric=("y",),
        arg_map={"column": "y"}, facet=("catplot", _kind), example={"x": "g", "y": "a"})


# ---- 2D histogram / 2D KDE ------------------------------------------------------------
def _hist2d_sns(c):
    return c.sns_call(sns.histplot, ("x", "y"), defaults={"cbar": True})


def _hist2d_mpl(c):
    d = c.frame("x", "y")
    kw = {"bins": 30, "cmap": "viridis", **c.opts}
    h = c.ax.hist2d(d[c.x], d[c.y], **kw)
    colorbar(c, h[3], "count")
    label_axes(c, c.x, c.y)
    return c.ax


add("hist2d", "distribution", "Joint frequency distribution of two variables",
    seaborn=_hist2d_sns, matplotlib=_hist2d_mpl, args=("x", "y"), required=("x", "y"),
    numeric=("x", "y"), example={"x": "a", "y": "b"})


def _kde2d(c):
    d = {"fill": True}
    if c.a.get("hue") is None:
        d["cmap"] = "viridis"
    return c.sns_call(sns.kdeplot, ("x", "y", "hue"), defaults=d)


add("kde2d", "distribution", "Two-variable density", seaborn=_kde2d,
    args=("x", "y", "hue"), required=("x", "y"), numeric=("x", "y"),
    example={"x": "a", "y": "b"})
