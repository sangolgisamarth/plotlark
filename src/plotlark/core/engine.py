"""The drawing pipeline shared by every chart: validate, style, draw, finish, export."""
import matplotlib as mpl
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import seaborn as sns

from ..config import ARG_NAMES, BACKENDS, DEFAULTS
from ..data.dataframe import to_frame
from ..exceptions import (BackendError, InvalidOptionError, OptionalDependencyError,
                          UnknownChartError)
from ..exports.image import save_figure
from ..themes import resolve_palette, style_context
from ..utils.helpers import did_you_mean
from . import validation as v
from .registry import resolve
from .result import axes_of, figure_of

_NON_INTERACTIVE = {"agg", "pdf", "svg", "ps", "cairo", "template", "pgf"}
_OPTION_HINTS = ("unexpected keyword", "unknown property", "has no property",
                 "got an unexpected", "multiple values for", "unrecognized", "unknown keyword")


class Ctx:
    """Everything a chart's draw function needs."""

    def __init__(self, plotter, spec, df, a, p, opts, st, backend, ax, fig):
        self.plotter, self.spec, self.df, self.a, self.p = plotter, spec, df, a, p
        self.opts, self.st, self.backend, self.ax, self.fig = opts, st, backend, ax, fig

    def __getattr__(self, name):
        if name.startswith("_") or name not in ARG_NAMES:
            raise AttributeError(name)
        return self.a.get(name)

    # -- data helpers ---------------------------------------------------------------
    def cols(self, *names):
        out = []
        for n in names:
            for c in v.column_names(self.a.get(n), self.df):
                if c not in out:
                    out.append(c)
        return out

    def frame(self, *names):
        cols = self.cols(*names)
        return self.df[cols].dropna() if cols else self.df

    def colors(self, n):
        return sns.color_palette(resolve_palette(self.st["palette"]), max(n, 1))

    def main_color(self):
        return self.st["color"] or self.colors(1)[0]

    def unsupported(self, *names):
        for n in names:
            if self.a.get(n) is not None:
                raise InvalidOptionError(
                    f"'{n}' is not supported by the {self.backend} backend for chart "
                    f"'{self.spec.name}'. Use backend='seaborn' if the chart offers it.")

    # -- seaborn call ---------------------------------------------------------------
    def style_kw(self, has_hue):
        if has_hue:
            return {"palette": resolve_palette(self.st["palette"])}
        return {"color": self.st["color"]} if self.st["color"] is not None else {}

    def sns_call(self, func, arg_names=("x", "y", "hue"), defaults=None, fixed=None,
                 style=True, axes_level=True, data=True):
        kw = {"data": self.df} if data else {}
        for n in arg_names:
            val = self.a.get(n)
            if val is not None:
                kw[n] = val
        if style:
            kw.update(self.style_kw(self.a.get("hue") is not None))
        kw.update(defaults or {})
        kw.update(self.opts)
        kw.update(fixed or {})
        if axes_level and self.ax is not None:
            kw["ax"] = self.ax
        return func(**kw)

    def groups(self, d):
        """[(label, subframe, colour)] split by hue (one group when there is no hue)."""
        hue = self.a.get("hue")
        if hue is None:
            return [(None, d, self.main_color())]
        parts = list(d.groupby(hue, sort=True))
        cols = self.colors(len(parts))
        return [(str(k), sub, cols[i]) for i, (k, sub) in enumerate(parts)]


def choose_backend(spec, requested):
    if requested not in BACKENDS:
        raise InvalidOptionError(f"Unknown backend '{requested}'. Choose from: {', '.join(BACKENDS)}")
    if requested == "auto":
        for b in ("seaborn", "matplotlib"):
            if b in spec.draw:
                return b
    if requested not in spec.draw:
        raise BackendError(f"Chart '{spec.name}' is not available on the '{requested}' backend. "
                           f"Available: {', '.join(spec.backends)}. "
                           "Plotlark never substitutes a different backend silently.")
    return requested


def _translate(spec, backend, exc):
    msg = str(exc)
    if isinstance(exc, (TypeError, AttributeError)) and any(h in msg for h in _OPTION_HINTS):
        return InvalidOptionError(f"Invalid option for chart '{spec.name}' ({backend} backend): {msg}")
    if isinstance(exc, ModuleNotFoundError):
        pkg = exc.name or "an optional package"
        return OptionalDependencyError(
            f"Chart '{spec.name}' needs '{pkg}'. Install it with: pip install plotlark[scientific]")
    return None


class close_new_figures:
    """Close any pyplot figure created inside the block if it raises (no leaks on errors)."""

    def __enter__(self):
        self.before = set(plt.get_fignums())
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            for n in set(plt.get_fignums()) - self.before:
                plt.close(n)
        return False


def run_draw(spec, backend, fn, ctx):
    try:
        return fn(ctx)
    except (TypeError, AttributeError, ModuleNotFoundError) as e:
        new = _translate(spec, backend, e)
        if new is not None:
            raise new from e
        raise


def prepare_args(spec, args, options, st):
    a = {k: args.get(k) for k in ARG_NAMES}
    if isinstance(a.get("labels"), bool):                      # legacy: labels=True -> bar values
        st["bar_labels"] = a["labels"]
        a["labels"] = None
    for src, dst in spec.arg_map.items():
        if a.get(src) is not None:
            if a.get(dst) is not None:
                raise InvalidOptionError(f"Give either '{src}' or '{dst}' for chart '{spec.name}', not both.")
            a[dst], a[src] = a[src], None
    allowed = set(spec.args) | {"data"}
    for k, val in a.items():
        if val is not None and k not in allowed:
            raise InvalidOptionError(
                f"Chart '{spec.name}' does not use '{k}'. It accepts: {', '.join(spec.args) or 'no data arguments'}.")
    missing = [r for r in spec.required if a.get(r) is None]
    if missing:
        raise InvalidOptionError(f"Chart '{spec.name}' needs: {', '.join(spec.required)} "
                                 f"(missing: {', '.join(missing)}).")
    if spec.required_any and all(a.get(r) is None for r in spec.required_any):
        raise InvalidOptionError(f"Chart '{spec.name}' needs at least one of: {', '.join(spec.required_any)}.")
    p = {k: options.pop(k, d) for k, d in spec.params.items()}
    return a, p


def render(plotter, chart, args, options):
    spec = resolve(chart)
    options = dict(options)
    st = {k: options.pop(k, plotter.defaults.get(k, d)) for k, d in DEFAULTS.items()}
    ax_given = options.pop("ax", None)
    a, p = prepare_args(spec, args, options, st)
    backend = choose_backend(spec, st["backend"])

    df, data = plotter.df, a.get("data")
    if data is not None and not spec.matrix_data:
        if isinstance(data, str):
            raise InvalidOptionError(f"data='{data}' is only valid for matrix charts "
                                     "(heatmap, matrix, correlation, imshow, clustermap). "
                                     "For other charts pass a DataFrame.")
        df, a["data"] = to_frame(data), None
    elif isinstance(data, str) and data != "correlation":
        raise InvalidOptionError("data must be 'correlation', a DataFrame or an array.")
    matrix_given = spec.matrix_data and a.get("data") is not None and not isinstance(a["data"], str)
    if not matrix_given:
        colargs = [k for k in spec.args if k != "data"]
        if spec.needs_data:
            v.check_columns(df, a, colargs)
            if (a.get("x") is not None or a.get("y") is not None or a.get("z") is not None
                    or not spec.matrix_data):
                v.check_not_empty(df, a, spec.name, colargs)
        v.check_numeric(df, a, spec.name, spec.numeric, spec.datetime_ok)

    facet_mode = bool(spec.facet and backend == "seaborn" and ("col" in options or "row" in options))
    use_grid = spec.figure_level or facet_mode
    fn = spec.draw[backend]
    if facet_mode:
        from ..visualization._figure_level import facet_draw as fn  # noqa: F811

    with close_new_figures(), style_context(st):
        ax = fig = None
        if ax_given is not None:
            ax, fig = ax_given, ax_given.figure
        elif not use_grid and not spec.own_figure:
            fig = plt.figure(figsize=st["figsize"], dpi=st["dpi"])
            ax = fig.add_subplot(projection=spec.projection) if spec.projection else fig.add_subplot()
        ctx = Ctx(plotter, spec, df, a, p, options, st, backend, ax, fig)
        obj = run_draw(spec, backend, fn, ctx)
        finish(obj, spec, st)
    plotter.last = obj
    if ax_given is None:
        export_and_show(obj, st)
    return obj


def _tidy_dates(ax):
    """Readable date ticks (no overlapping labels) when the x axis holds dates."""
    conv = getattr(ax.xaxis, "converter", None) or getattr(ax.xaxis, "get_converter", lambda: None)()
    if conv is not None and "Date" in type(conv).__name__:
        loc = mdates.AutoDateLocator()
        ax.xaxis.set_major_locator(loc)
        ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))


def finish(obj, spec, st):
    axes = axes_of(obj)
    for ax in axes:
        if ax.name not in ("rectilinear", "3d"):
            continue
        if ax.name == "rectilinear":
            try:
                _tidy_dates(ax)
            except Exception:
                pass
        if st["grid"] is not None and spec.family != "matrix" and spec.name not in ("pie", "donut"):
            ax.grid(bool(st["grid"]))
        if st["rotate_x"]:
            try:
                ax.tick_params(axis="x", rotation=st["rotate_x"])
            except Exception:
                pass
        if st["xlim"]:
            ax.set_xlim(st["xlim"])
        if st["ylim"]:
            ax.set_ylim(st["ylim"])
        if st["logx"]:
            ax.set_xscale("log")
        if st["logy"]:
            ax.set_yscale("log")
        if st["bar_labels"]:
            for c in ax.containers:
                try:
                    ax.bar_label(c, fmt="%g")
                except Exception:
                    pass
        if not st["legend"] and ax.get_legend():
            ax.get_legend().remove()
        elif st["legend_loc"] and ax.get_legend():
            try:
                sns.move_legend(ax, st["legend_loc"])
            except Exception:
                pass
    if not st["legend"] and getattr(obj, "_legend", None):
        obj._legend.remove()
    if st["despine"]:
        try:
            sns.despine(fig=figure_of(obj) if len(axes) > 1 else None,
                        ax=axes[0] if len(axes) == 1 else None)
        except Exception:
            pass
    fig = figure_of(obj)
    if len(axes) == 1:
        main = axes[0]
        if st["title"]:
            main.set_title(st["title"])
        if st["xlabel"]:
            main.set_xlabel(st["xlabel"])
        if st["ylabel"]:
            main.set_ylabel(st["ylabel"])
    else:
        if st["title"]:
            fig.suptitle(st["title"], y=1.02)
        if hasattr(obj, "set_axis_labels") and (st["xlabel"] or st["ylabel"]):
            obj.set_axis_labels(st["xlabel"], st["ylabel"])


def export_and_show(obj, st):
    fig = figure_of(obj)
    if st["save"]:
        save_figure(fig, st["save"], dpi=st["dpi"], overwrite=st["overwrite"])
    if st["show"] and mpl.get_backend().lower() not in _NON_INTERACTIVE:
        plt.show()
