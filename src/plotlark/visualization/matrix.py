import numpy as np
import pandas as pd
import seaborn as sns

from ..core.registry import add
from ..data.columns import require_columns
from ..exceptions import DataError, EmptyDataError
from ._common import colorbar, grid_from
from ._figure_level import figure_level


def matrix_of(c):
    """The matrix a matrix chart draws: given data, a pivot (x,y,values) or the correlation matrix."""
    d = c.a.get("data")
    if d is not None and not isinstance(d, str):
        m = pd.DataFrame(d)
        if m.empty:
            raise EmptyDataError("The matrix given in data= is empty.")
        return m
    if c.x is not None and c.y is not None and c.a.get("values") is not None:
        return c.df.pivot_table(index=c.y, columns=c.x, values=c.a["values"], aggfunc=c.p.get("agg", "mean"))
    if c.x is not None or c.y is not None:
        raise DataError("A pivot heatmap needs x, y and values together.")
    return correlation_matrix(c)


def correlation_matrix(c):
    d = c.df
    if len(d) == 0:
        raise EmptyDataError("The dataset has no rows.")
    cols = c.a.get("columns")
    if cols is not None:
        require_columns(d, cols, "columns")
        d = d[list(cols)]
    num = d.select_dtypes("number")
    if num.shape[1] < 2:
        raise DataError("A correlation matrix needs at least two numeric columns.")
    return num.corr(method=c.p.get("method", "pearson"))


def _heat_sns(c):
    m = matrix_of(c)
    kw = {"annot": m.size <= 400, "cmap": "vlag" if (m.shape[0] == m.shape[1] and m.min().min() >= -1
                                                  and m.max().max() <= 1) else "viridis", **c.opts}
    if kw["cmap"] == "vlag" and "vmin" not in kw:
        kw.update(vmin=-1, vmax=1)
    if kw["annot"] and "fmt" not in kw:
        kw["fmt"] = ".2f" if kw["cmap"] == "vlag" else ".3g"
    sns.heatmap(m, ax=c.ax, **kw)
    c.ax.grid(False)
    return c.ax


def _heat_mpl(c):
    m = matrix_of(c)
    kw = {"cmap": "viridis", **c.opts}
    im = c.ax.imshow(m.to_numpy(dtype=float), aspect="auto", **kw)
    c.ax.set_xticks(range(m.shape[1]))
    c.ax.set_xticklabels([str(i) for i in m.columns], rotation=45, ha="right")
    c.ax.set_yticks(range(m.shape[0]))
    c.ax.set_yticklabels([str(i) for i in m.index])
    colorbar(c, im)
    c.ax.grid(False)
    return c.ax


add("heatmap", "matrix", "Colour-coded table: correlation (default) or a pivot of x, y and values",
    seaborn=_heat_sns, matplotlib=_heat_mpl, args=("x", "y", "values", "columns", "data"),
    params={"method": "pearson", "agg": "mean"}, matrix_data=True,
    example={"data": "correlation"}, note="data='correlation' or a matrix; or give x, y and values")


def _matrix(c):
    m = matrix_of(c)
    im = c.ax.matshow(m.to_numpy(dtype=float), cmap=c.opts.pop("cmap", "viridis"), **c.opts)
    c.ax.set_xticks(range(m.shape[1]))
    c.ax.set_xticklabels([str(i) for i in m.columns], rotation=45, ha="left")
    c.ax.set_yticks(range(m.shape[0]))
    c.ax.set_yticklabels([str(i) for i in m.index])
    colorbar(c, im)
    c.ax.grid(False)
    return c.ax


add("matrix", "matrix", "Plain matrix display (matshow) of correlation or your own matrix",
    matplotlib=_matrix, args=("columns", "data"), params={"method": "pearson"},
    matrix_data=True, example={"data": "correlation"})


def _imshow(c):
    d = c.a.get("data")
    if d is None and c.a.get("x") is not None:
        first = c.df[c.x].iloc[0]
        d = np.asarray(first)
    if d is None:
        raise DataError("imshow needs data=<2D or 3D array> (or a column whose cells are arrays).")
    arr = np.asarray(d.to_numpy() if hasattr(d, "to_numpy") else d)
    if arr.ndim not in (2, 3):
        raise DataError(f"imshow needs a 2D (grayscale) or 3D (colour) array, got {arr.ndim}D.")
    if arr.size == 0:
        raise EmptyDataError("The image array is empty.")
    im = c.ax.imshow(arr, **c.opts)
    if arr.ndim == 2:
        colorbar(c, im)
    c.ax.grid(False)
    return c.ax


add("imshow", "matrix", "Display an image or a 2D array", matplotlib=_imshow,
    args=("x", "data"), arg_map={"column": "x"}, matrix_data=True, needs_data=False,
    example={"data": np.arange(48.0).reshape(6, 8)})


def _pcolormesh(c):
    X, Y, Z = grid_from(c.df, c.x, c.y, c.a["z"])
    mesh = c.ax.pcolormesh(X, Y, Z, shading="auto", **{"cmap": "viridis", **c.opts})
    colorbar(c, mesh, c.a["z"])
    c.ax.set_xlabel(c.x)
    c.ax.set_ylabel(c.y)
    c.ax.grid(False)
    return c.ax


add("pcolormesh", "matrix", "Colour-filled grid cells from x, y, z on a regular grid",
    matplotlib=_pcolormesh, args=("x", "y", "z"), required=("x", "y", "z"),
    numeric=("x", "y", "z"), grid_input=True, example={"x": "gx", "y": "gy", "z": "gz"})


def _clustermap(c):
    m = matrix_of(c)
    kw = {"cmap": "vlag", "figsize": c.st["figsize"], **c.opts}
    if m.min().min() >= -1 and m.max().max() <= 1:
        kw.setdefault("vmin", -1)
        kw.setdefault("vmax", 1)
    return sns.clustermap(m, **kw)


add("clustermap", "matrix", "Heatmap with rows and columns clustered by similarity",
    seaborn=_clustermap, args=("columns", "data"), params={"method": "pearson"},
    matrix_data=True, figure_level=True, example={"data": "correlation"})
