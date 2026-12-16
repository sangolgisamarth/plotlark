import numpy as np
import seaborn as sns

from ..core.registry import add
from ..exceptions import DataError
from ._common import label_axes, legend
from ._figure_level import figure_level
from .matrix import _heat_mpl, _heat_sns


# ---- residual -------------------------------------------------------------------------
def _resid_sns(c):
    return c.sns_call(sns.residplot, ("x", "y"), style=False,
                      defaults={"color": c.main_color()})


def _resid_mpl(c):
    d = c.frame("x", "y")
    coef = np.polyfit(d[c.x], d[c.y], 1)
    res = d[c.y] - np.polyval(coef, d[c.x])
    c.ax.scatter(d[c.x], res, color=c.main_color(), alpha=0.7, **c.opts)
    c.ax.axhline(0, color="grey", ls="--")
    label_axes(c, c.x, "Residual")
    return c.ax


add("residual", "statistical", "Residuals of a linear fit (should look random)",
    seaborn=_resid_sns, matplotlib=_resid_mpl, args=("x", "y"), required=("x", "y"),
    numeric=("x", "y"), aliases=("resid",), example={"x": "a", "y": "b"})


# ---- correlation ---------------------------------------------------------------------------
add("correlation", "statistical", "Correlation matrix of numeric columns (not proof of cause)",
    seaborn=_heat_sns, matplotlib=_heat_mpl, args=("columns", "data"),
    params={"method": "pearson"}, matrix_data=True, example={})


# ---- pairplot / jointplot / lmplot ---------------------------------------------------------
def _pairplot(c):
    cols = c.a.get("columns")
    defaults = {"height": c.st["figsize"][1] / 2}
    if cols is not None:
        defaults["vars"] = list(cols)
    return c.sns_call(sns.pairplot, ("hue",), defaults=defaults, axes_level=False)


add("pairplot", "statistical", "Every numeric pair as scatter plots with distributions on the diagonal",
    seaborn=_pairplot, args=("hue", "columns"), figure_level=True, example={"columns": ["a", "b", "c"]})


def _jointplot(c):
    return c.sns_call(sns.jointplot, ("x", "y", "hue"), axes_level=False,
                      defaults={"height": max(c.st["figsize"]) * 0.9, "kind": c.p["kind"]})


add("jointplot", "statistical", "Two variables with their individual distributions",
    seaborn=_jointplot, args=("x", "y", "hue"), required=("x", "y"), numeric=("x", "y"),
    params={"kind": "scatter"}, figure_level=True, example={"x": "a", "y": "b"})

add("lmplot", "statistical", "Linear model plot, optionally split into panels",
    seaborn=lambda c: figure_level(c, sns.lmplot), args=("x", "y", "hue"),
    required=("x", "y"), numeric=("x", "y"), figure_level=True, example={"x": "a", "y": "b", "col": "h"})


# ---- relplot / displot (figure-level) ------------------------------------------------------
add("relplot", "statistical", "Scatter or line plot on a grid of panels (col=, row=)",
    seaborn=lambda c: figure_level(c, sns.relplot, ("x", "y", "hue", "size", "style")),
    args=("x", "y", "hue", "size", "style"), required=("x", "y"), numeric=("y",), datetime_ok=("x",),
    figure_level=True, example={"x": "a", "y": "b", "hue": "g", "col": "h"})

add("displot", "statistical", "Histogram, KDE or ECDF on a grid of panels (col=, row=)",
    seaborn=lambda c: figure_level(c, sns.displot), args=("x", "y", "hue"),
    required_any=("x", "y"), numeric=("x", "y"), arg_map={"column": "x"}, figure_level=True,
    example={"x": "a", "col": "g"})


# ---- distribution comparison ---------------------------------------------------------------
def _distribution(c):
    kind = c.p["kind"]
    func = {"kde": sns.kdeplot, "hist": sns.histplot, "ecdf": sns.ecdfplot}.get(kind)
    if func is None:
        raise DataError(f"kind must be 'kde', 'hist' or 'ecdf', not '{kind}'.")
    cols = c.a.get("columns")
    extra = {"fill": True, "common_norm": False} if kind == "kde" else (
        {"stat": "density", "common_norm": False, "element": "step"} if kind == "hist" else {})
    if cols is not None:
        kw = {**extra, **c.opts, "ax": c.ax, "palette": c.colors(len(cols))}
        return func(data=c.df[list(cols)], **kw)
    return c.sns_call(func, ("x", "hue"), defaults=extra)


add("distribution", "statistical", "Compare distributions of several columns, or of one column by group",
    seaborn=_distribution, args=("x", "hue", "columns"), required_any=("x", "columns"),
    numeric=("x", "columns"), arg_map={"column": "x"}, params={"kind": "kde"},
    example={"columns": ["a", "b"]})
