import numpy as np

from ..core.registry import add
from ..exceptions import DataError
from ._common import check_contour_options, colorbar, grid_from


def _labels(c):
    c.ax.set_xlabel(c.x)
    c.ax.set_ylabel(c.y)
    c.ax.set_zlabel(c.z)


def _scatter3d(c):
    d = c.frame("x", "y", "z", "hue")
    if c.hue is None:
        kw = {"c": d[c.z], "cmap": "viridis", **c.opts}
        sc = c.ax.scatter(d[c.x], d[c.y], d[c.z], **kw)
        if "c" in kw and not isinstance(kw["c"], str):
            colorbar(c, sc, c.z)
    else:
        for label, sub, color in c.groups(d):
            c.ax.scatter(sub[c.x], sub[c.y], sub[c.z], color=color, label=label, **c.opts)
        c.ax.legend(title=c.hue)
    _labels(c)
    return c.ax


add("3d_scatter", "three_d", "Points in 3D space", matplotlib=_scatter3d,
    args=("x", "y", "z", "hue"), required=("x", "y", "z"), numeric=("x", "y", "z"),
    projection="3d", aliases=("scatter3d",), example={"x": "a", "y": "b", "z": "c"})


def _line3d(c):
    d = c.frame("x", "y", "z")
    c.ax.plot(d[c.x], d[c.y], d[c.z], **{"color": c.main_color(), **c.opts})
    _labels(c)
    return c.ax


add("3d_line", "three_d", "A path through 3D space (points joined in data order)", matplotlib=_line3d,
    args=("x", "y", "z"), required=("x", "y", "z"), numeric=("x", "y", "z"), projection="3d",
    example={"x": "a", "y": "b", "z": "c"})


def _surface(c):
    d = c.frame("x", "y", "z")
    kw = {"cmap": "viridis", **c.opts}
    try:
        X, Y, Z = grid_from(d, c.x, c.y, c.z)
        surf = c.ax.plot_surface(X, Y, Z, **kw)
    except DataError:
        surf = c.ax.plot_trisurf(d[c.x], d[c.y], d[c.z], **kw)
    colorbar(c, surf, c.z)
    _labels(c)
    return c.ax


add("3d_surface", "three_d", "A surface z(x, y); scattered points are triangulated", matplotlib=_surface,
    args=("x", "y", "z"), required=("x", "y", "z"), numeric=("x", "y", "z"), projection="3d",
    example={"x": "gx", "y": "gy", "z": "gz"})


def _wireframe(c):
    X, Y, Z = grid_from(c.df, c.x, c.y, c.z)
    c.ax.plot_wireframe(X, Y, Z, **{"color": c.main_color(), **c.opts})
    _labels(c)
    return c.ax


add("3d_wireframe", "three_d", "Wireframe of z on a regular x/y grid", matplotlib=_wireframe,
    args=("x", "y", "z"), required=("x", "y", "z"), numeric=("x", "y", "z"), projection="3d",
    grid_input=True, example={"x": "gx", "y": "gy", "z": "gz"})


def _contour3d(c):
    check_contour_options(c)
    X, Y, Z = grid_from(c.df, c.x, c.y, c.z)
    c.ax.contour3D(X, Y, Z, **{"levels": 20, "cmap": "viridis", **c.opts})
    _labels(c)
    return c.ax


add("3d_contour", "three_d", "Contour lines of z drawn in 3D on a regular grid", matplotlib=_contour3d,
    args=("x", "y", "z"), required=("x", "y", "z"), numeric=("x", "y", "z"), projection="3d",
    grid_input=True, example={"x": "gx", "y": "gy", "z": "gz"})


def _step(values):
    u = np.unique(values)
    return float(np.min(np.diff(u))) if len(u) > 1 else 1.0


def _bar3d(c):
    d = c.frame("x", "y", "z")
    dx, dy = _step(d[c.x]) * 0.8, _step(d[c.y]) * 0.8
    z = d[c.z].to_numpy(dtype=float)
    norm = (z - z.min()) / ((z.max() - z.min()) or 1)
    import matplotlib as mpl
    colors = mpl.colormaps["viridis"](norm)
    c.ax.bar3d(d[c.x], d[c.y], np.zeros(len(d)), dx, dy, z, color=colors, **c.opts)
    _labels(c)
    return c.ax


add("3d_bar", "three_d", "Bars rising from the x/y plane to z", matplotlib=_bar3d,
    args=("x", "y", "z"), required=("x", "y", "z"), numeric=("x", "y", "z"), projection="3d",
    example={"x": "gx", "y": "gy", "z": "gz"})
