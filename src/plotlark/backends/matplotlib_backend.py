"""p.matplotlib("hist", column="sales"): raw Matplotlib calls, columns instead of arrays.

Nothing is aggregated or restyled except by Matplotlib itself, so Matplotlib's own
documentation applies; extra keyword arguments go straight to the Matplotlib function.
"""
import numpy as np

from ..exceptions import DataError, InvalidOptionError
from ..visualization._common import grid_from
from .base import native_render


def _xy(c):
    d = c.frame("x", "y")
    return d[c.x], d[c.y]


def _need(c, *names):
    miss = [n for n in names if c.a.get(n) is None]
    if miss:
        raise InvalidOptionError(f"matplotlib '{c.spec.name}' needs: {', '.join(names)} "
                                 f"(missing: {', '.join(miss)}).")


def _simple(method, *names):
    def draw(c):
        _need(c, *names)
        d = c.frame(*names)
        getattr(c.ax, method)(*[d[c.a[n]] for n in names], **c.opts)
        return c.ax
    return draw


def _hist(c):
    col = c.a.get("column") or c.x
    if col is None:
        raise InvalidOptionError("matplotlib 'hist' needs column= (or x=).")
    c.ax.hist(c.df[col].dropna(), **c.opts)
    c.ax.set_xlabel(col)
    return c.ax


def _boxplot(c):
    col = c.a.get("column") or c.y or c.x
    if col is None:
        raise InvalidOptionError("matplotlib 'boxplot' needs column= (or y=).")
    if c.x is not None and c.y is not None:
        groups = [(str(k), g[c.y].dropna().to_numpy()) for k, g in c.df.groupby(c.x)]
        c.ax.boxplot([g for _, g in groups], **c.opts)
        c.ax.set_xticks(range(1, len(groups) + 1))
        c.ax.set_xticklabels([k for k, _ in groups])
    else:
        c.ax.boxplot(c.df[col].dropna(), **c.opts)
        c.ax.set_xticklabels([col])
    return c.ax


def _violin(c):
    col = c.a.get("column") or c.y or c.x
    if col is None:
        raise InvalidOptionError("matplotlib 'violinplot' needs column= (or y=).")
    c.ax.violinplot(c.df[col].dropna(), **c.opts)
    return c.ax


def _pie(c):
    labels, values = c.a.get("labels"), c.a.get("values")
    if labels is None:
        raise InvalidOptionError("matplotlib 'pie' needs labels= (and optionally values=).")
    if values is None:
        s = c.df[labels].value_counts()
    else:
        s = c.df.groupby(labels)[values].sum()
    c.ax.pie(s.values, labels=[str(i) for i in s.index], **c.opts)
    c.ax.set_aspect("equal")
    return c.ax


def _imshow(c):
    d = c.a.get("data")
    arr = np.asarray(d if d is not None else c.df.select_dtypes("number").to_numpy())
    c.ax.imshow(arr, **c.opts)
    return c.ax


def _stackplot(c):
    _need(c, "x", "y")
    cols = c.cols("y")
    d = c.df[c.cols("x") + cols].dropna().sort_values(c.x)
    c.ax.stackplot(d[c.x], [d[k] for k in cols], labels=cols, **c.opts)
    c.ax.legend()
    return c.ax


def _grid3(method):
    def draw(c):
        _need(c, "x", "y", "z")
        X, Y, Z = grid_from(c.df, c.x, c.y, c.a["z"])
        getattr(c.ax, method)(X, Y, Z, **c.opts)
        return c.ax
    return draw


def _xyz(method):
    def draw(c):
        _need(c, "x", "y", "z")
        d = c.frame("x", "y", "z")
        getattr(c.ax, method)(d[c.x], d[c.y], d[c.a["z"]], **c.opts)
        return c.ax
    return draw


def _quiver(c):
    _need(c, "x", "y", "u", "v")
    d = c.frame("x", "y", "u", "v")
    c.ax.quiver(d[c.x], d[c.y], d[c.u], d[c.v], **c.opts)
    return c.ax


def _tri(method):
    def draw(c):
        _need(c, "x", "y", "z")
        d = c.frame("x", "y", "z")
        getattr(c.ax, method)(d[c.x], d[c.y], d[c.a["z"]], **c.opts)
        return c.ax
    return draw


def _streamplot(c):
    _need(c, "x", "y", "u", "v")
    X, Y, U = grid_from(c.df, c.x, c.y, c.u)
    _, _, V = grid_from(c.df, c.x, c.y, c.v)
    c.ax.streamplot(X[0], Y[:, 0], U, V, **c.opts)
    return c.ax


def _eventplot(c):
    col = c.a.get("column") or c.x
    if col is None:
        raise InvalidOptionError("matplotlib 'eventplot' needs column=.")
    c.ax.eventplot(c.df[col].dropna().to_numpy(), **c.opts)
    return c.ax


def _specgram(c):
    col = c.a.get("column") or c.x
    if col is None:
        raise InvalidOptionError("matplotlib 'specgram' needs column=.")
    c.ax.specgram(c.df[col].dropna().to_numpy(dtype=float), **c.opts)
    return c.ax


def _errorbar(c):
    _need(c, "x", "y")
    d = c.frame("x", "y", "yerr")
    yerr = d[c.yerr] if isinstance(c.yerr, str) else c.yerr
    c.ax.errorbar(d[c.x], d[c.y], yerr=yerr, **c.opts)
    return c.ax


MATPLOTLIB_FUNCTIONS = {
    "plot": _simple("plot", "x", "y"), "scatter": _simple("scatter", "x", "y"),
    "bar": _simple("bar", "x", "y"), "barh": _simple("barh", "x", "y"),
    "step": _simple("step", "x", "y"), "stem": _simple("stem", "x", "y"),
    "hexbin": _simple("hexbin", "x", "y"), "hist2d": _simple("hist2d", "x", "y"),
    "fill_between": _simple("fill_between", "x", "y"),
    "hist": _hist, "boxplot": _boxplot, "violinplot": _violin, "pie": _pie, "imshow": _imshow,
    "stackplot": _stackplot, "errorbar": _errorbar, "quiver": _quiver, "streamplot": _streamplot,
    "contour": _tri("tricontour"), "contourf": _tri("tricontourf"),
    "pcolormesh": _grid3("pcolormesh"), "eventplot": _eventplot, "specgram": _specgram,
    "scatter3D": _xyz("scatter"), "plot3D": _xyz("plot"), "plot_trisurf": _xyz("plot_trisurf"),
    "plot_surface": _grid3("plot_surface"), "plot_wireframe": _grid3("plot_wireframe"),
    "contour3D": _grid3("contour3D"),
}
_THREE_D = {"scatter3D", "plot3D", "plot_trisurf", "plot_surface", "plot_wireframe", "contour3D"}


def matplotlib_native(plotter, name, args, options):
    return native_render(plotter, "matplotlib", name, MATPLOTLIB_FUNCTIONS, args, options,
                         projection="3d" if name in _THREE_D else None)
