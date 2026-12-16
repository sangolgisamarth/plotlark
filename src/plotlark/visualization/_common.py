import numpy as np
import pandas as pd

from ..exceptions import DataError


def sorted_by(d, col):
    return d.sort_values(col)


def label_axes(ctx, x=None, y=None):
    if ctx.ax is None:
        return
    if x is not None and isinstance(x, str):
        ctx.ax.set_xlabel(x)
    if y is not None and isinstance(y, str):
        ctx.ax.set_ylabel(y)


def legend(ctx, title=None):
    handles, labels = ctx.ax.get_legend_handles_labels()
    if labels:
        ctx.ax.legend(title=title)


def scale_sizes(s, lo=30, hi=600):
    s = np.asarray(s, dtype=float)
    span = np.nanmax(s) - np.nanmin(s)
    return np.full_like(s, (lo + hi) / 4) if span == 0 else lo + (hi - lo) * (s - np.nanmin(s)) / span


def grid_from(df, x, y, z, agg="mean"):
    """Pivot x/y/z columns into 2D arrays. Raises if some x/y combinations are missing."""
    wide = df.pivot_table(index=y, columns=x, values=z, aggfunc=agg)
    if wide.isna().any().any():
        raise DataError(f"Columns '{x}', '{y}', '{z}' do not form a complete regular grid "
                        "(every x/y combination needs a value). Use a gridded dataset.")
    X, Y = np.meshgrid(wide.columns.to_numpy(), wide.index.to_numpy())
    return X, Y, wide.to_numpy()


def colorbar(ctx, mappable, label=None):
    cb = ctx.fig.colorbar(mappable, ax=ctx.ax)
    if label:
        cb.set_label(label)
    return cb


# Keyword arguments accepted by matplotlib's contour/contourf family. Older matplotlib (<3.10)
# silently ignores unknown keywords here, so options are validated explicitly to behave the
# same on every supported matplotlib version.
CONTOUR_OPTIONS = frozenset({
    "levels", "colors", "cmap", "norm", "vmin", "vmax", "alpha", "linewidths", "linestyles",
    "negative_linestyles", "antialiased", "extend", "extent", "origin", "locator", "hatches",
    "corner_mask", "algorithm", "transform", "nchunk", "data", "zorder", "label", "clip_path",
    "clip_on", "rasterized", "visible", "snap", "mask", "zdir", "offset",
})


def check_contour_options(c, extra=()):
    from ..exceptions import InvalidOptionError
    allowed = CONTOUR_OPTIONS | set(extra)
    bad = sorted(k for k in c.opts if k not in allowed)
    if bad:
        raise InvalidOptionError(
            f"Invalid option(s) for chart '{c.spec.name}': {', '.join(bad)}. "
            f"Supported: {', '.join(sorted(allowed))}")
