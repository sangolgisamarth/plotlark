"""p.seaborn("histplot", x="sales"): call Seaborn functions by their own names.

Axes-level functions return a Matplotlib Axes. Figure-level functions (relplot, displot,
catplot, lmplot, jointplot, pairplot, clustermap) return Seaborn grid objects.
"""
import seaborn as sns

from ..core.validation import column_names  # noqa: F401
from ..exceptions import DataError, InvalidOptionError
from ..visualization.matrix import matrix_of
from .base import native_render

_AXES_LEVEL = ("scatterplot", "lineplot", "histplot", "kdeplot", "ecdfplot", "rugplot",
               "boxplot", "violinplot", "boxenplot", "stripplot", "swarmplot", "barplot",
               "countplot", "pointplot", "regplot", "residplot")
_FIGURE_LEVEL = ("relplot", "displot", "catplot", "lmplot", "jointplot", "pairplot")
_HUE_FUNCS = set(_AXES_LEVEL) | set(_FIGURE_LEVEL)


def _generic(name):
    func = getattr(sns, name)
    figure = name in _FIGURE_LEVEL

    def draw(c):
        kw = {"data": c.df}
        for n in ("x", "y", "hue", "size", "style"):
            if c.a.get(n) is not None:
                kw[n] = c.a[n]
        if c.a.get("column") is not None:
            if c.x is not None:
                raise InvalidOptionError("Give either column= or x=, not both.")
            kw["x"] = c.a["column"]
        if c.a.get("columns") is not None and name == "pairplot":
            kw["vars"] = list(c.a["columns"])
        if name in ("regplot", "residplot", "scatterplot", "lineplot", "histplot", "kdeplot",
                    "ecdfplot", "rugplot") or not figure:
            pass
        kw.update(c.opts)
        if not figure:
            kw["ax"] = c.ax
        else:
            w, h = c.st["figsize"]
            if name in ("relplot", "displot", "catplot", "lmplot"):
                kw.setdefault("height", h * 0.8)
                kw.setdefault("aspect", w / h)
            elif name in ("jointplot", "pairplot"):
                kw.setdefault("height", h * 0.9 if name == "jointplot" else h / 2)
        return func(**kw)
    return draw


def _matrix_func(name):
    func = getattr(sns, name)

    def draw(c):
        m = matrix_of(c)
        kw = dict(c.opts)
        if name == "clustermap":
            kw.setdefault("figsize", c.st["figsize"])
            return func(m, **kw)
        return func(m, ax=c.ax, **kw)
    return draw


SEABORN_FUNCTIONS = {n: _generic(n) for n in _AXES_LEVEL + _FIGURE_LEVEL}
SEABORN_FUNCTIONS["heatmap"] = _matrix_func("heatmap")
SEABORN_FUNCTIONS["clustermap"] = _matrix_func("clustermap")
_NUMERIC = {"y": ("y",)}


def seaborn_native(plotter, name, args, options):
    grid = name in _FIGURE_LEVEL or name == "clustermap"
    data = args.get("data")
    if name in ("heatmap", "clustermap"):
        args = {**args, "data": data if data is not None else "correlation"}
    elif data is not None:
        raise InvalidOptionError(f"seaborn '{name}' does not take data=. "
                                 "Only heatmap and clustermap accept data='correlation' or a matrix.")
    return native_render(plotter, "seaborn", name, SEABORN_FUNCTIONS, args, options, grid=grid)
