import numpy as np

from ..core.registry import add
from ..exceptions import DataError
from ._common import check_contour_options, colorbar, grid_from, label_axes, legend


def _errorbar(c):
    d = c.frame("x", "y", "yerr").sort_values(c.x)
    yerr = d[c.yerr] if isinstance(c.yerr, str) else c.yerr
    kw = {"fmt": "o-", "capsize": 3, "color": c.main_color(), **c.opts}
    c.ax.errorbar(d[c.x], d[c.y], yerr=yerr, **kw)
    label_axes(c, c.x, c.y)
    return c.ax


add("errorbar", "scientific", "Values with error bars", matplotlib=_errorbar,
    args=("x", "y", "yerr"), required=("x", "y"), numeric=("x", "y", "yerr"),
    example={"x": "a", "y": "b", "yerr": "c"})


def _stem(c):
    d = c.frame("x", "y").sort_values(c.x)
    c.ax.stem(d[c.x], d[c.y], **c.opts)
    label_axes(c, c.x, c.y)
    return c.ax


add("stem", "scientific", "Discrete values drawn as stems", matplotlib=_stem, args=("x", "y"),
    required=("x", "y"), numeric=("x", "y"), example={"x": "a", "y": "b"})


def _quiver(c):
    d = c.frame("x", "y", "u", "v")
    c.ax.quiver(d[c.x], d[c.y], d[c.u], d[c.v], **{"color": c.main_color(), **c.opts})
    label_axes(c, c.x, c.y)
    return c.ax


add("quiver", "scientific", "Arrows showing direction and size at each point", matplotlib=_quiver,
    args=("x", "y", "u", "v"), required=("x", "y", "u", "v"), numeric=("x", "y", "u", "v"),
    example={"x": "gx", "y": "gy", "u": "gu", "v": "gv"})


def _vector_field(c):
    d = c.frame("x", "y", "u", "v")
    mag = np.hypot(d[c.u], d[c.v])
    safe = mag.replace(0, 1)
    q = c.ax.quiver(d[c.x], d[c.y], d[c.u] / safe, d[c.v] / safe, mag,
                    **{"cmap": "viridis", "pivot": "mid", **c.opts})
    colorbar(c, q, "magnitude")
    label_axes(c, c.x, c.y)
    return c.ax


add("vector_field", "scientific", "Unit arrows coloured by vector magnitude", matplotlib=_vector_field,
    args=("x", "y", "u", "v"), required=("x", "y", "u", "v"), numeric=("x", "y", "u", "v"),
    example={"x": "gx", "y": "gy", "u": "gu", "v": "gv"})


def _streamplot(c):
    X, Y, U = grid_from(c.df, c.x, c.y, c.u)
    _, _, V = grid_from(c.df, c.x, c.y, c.v)
    kw = {"color": np.hypot(U, V), "cmap": "viridis", **c.opts}
    sp = c.ax.streamplot(X[0], Y[:, 0], U, V, **kw)
    colorbar(c, sp.lines, "magnitude")
    label_axes(c, c.x, c.y)
    return c.ax


add("streamplot", "scientific", "Streamlines of a vector field on a regular grid", matplotlib=_streamplot,
    args=("x", "y", "u", "v"), required=("x", "y", "u", "v"), numeric=("x", "y", "u", "v"),
    grid_input=True, example={"x": "gx", "y": "gy", "u": "gu", "v": "gv"})


def _contour(filled):
    def draw(c):
        d = c.frame("x", "y", "z")
        if len(d) < 3:
            raise DataError("A contour plot needs at least 3 points.")
        check_contour_options(c)
        fn = c.ax.tricontourf if filled else c.ax.tricontour
        cs = fn(d[c.x], d[c.y], d[c.z], **{"cmap": "viridis", **c.opts})
        colorbar(c, cs, c.z)
        label_axes(c, c.x, c.y)
        return c.ax
    return draw


for _n, _f, _s in (("contour", False, "Contour lines of z over x and y"),
                   ("contourf", True, "Filled contours of z over x and y")):
    add(_n, "scientific", _s, matplotlib=_contour(_f), args=("x", "y", "z"),
        required=("x", "y", "z"), numeric=("x", "y", "z"), example={"x": "gx", "y": "gy", "z": "gz"},
        note="uses triangulation, so scattered points work as well as grids")


def _eventplot(c):
    d = c.frame("x", "hue")
    groups = c.groups(d)
    c.ax.eventplot([sub[c.x].to_numpy() for _, sub, _ in groups], colors=[col for _, _, col in groups],
                   lineoffsets=range(len(groups)), **c.opts)
    if c.hue is not None:
        c.ax.set_yticks(range(len(groups)))
        c.ax.set_yticklabels([g[0] for g in groups])
    else:
        c.ax.set_yticks([])
    label_axes(c, c.x)
    return c.ax


add("eventplot", "scientific", "Tick marks at event times (one row per group)", matplotlib=_eventplot,
    args=("x", "hue"), required=("x",), numeric=("x",), arg_map={"column": "x"},
    example={"x": "a", "hue": "g"})


def _spectrogram(c):
    s = c.frame("x")[c.x].to_numpy(dtype=float)
    if len(s) < 32:
        raise DataError("A spectrogram needs at least 32 samples.")
    nfft = min(256, max(16, len(s) // 4))
    kw = {"NFFT": nfft, "noverlap": nfft // 2, "cmap": "viridis", **c.opts}
    _, _, _, im = c.ax.specgram(s, Fs=c.p["fs"], **kw)
    colorbar(c, im, "intensity (dB)")
    c.ax.set_xlabel("time")
    c.ax.set_ylabel("frequency")
    c.ax.grid(False)
    return c.ax


add("spectrogram", "scientific", "Frequency content of a signal over time", matplotlib=_spectrogram,
    args=("x",), required=("x",), numeric=("x",), arg_map={"column": "x"}, params={"fs": 1.0},
    example={"x": "a"})
