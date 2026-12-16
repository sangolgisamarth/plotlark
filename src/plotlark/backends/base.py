"""Shared pipeline for the native-access backends: p.matplotlib(...) and p.seaborn(...)."""
import matplotlib.pyplot as plt

from ..config import ARG_NAMES, DEFAULTS
from ..core import validation as v
from ..core.engine import Ctx, close_new_figures, export_and_show, finish, run_draw
from ..core.registry import ChartSpec
from ..exceptions import InvalidOptionError, UnknownChartError
from ..themes import style_context
from ..utils.helpers import did_you_mean


def native_render(plotter, backend, name, table, args, options, grid=False, projection=None,
                  numeric=()):
    if name not in table:
        raise UnknownChartError(f"Unknown {backend} function '{name}'.{did_you_mean(name, table)} "
                                f"Available: {', '.join(table)}")
    options = dict(options)
    st = {k: options.pop(k, plotter.defaults.get(k, d)) for k, d in DEFAULTS.items()}
    ax_given = options.pop("ax", None)
    a = {k: args.get(k) for k in ARG_NAMES}
    df = plotter.df
    named = [k for k in a if k != "data" and a[k] is not None]
    v.check_columns(df, a, named)
    if named and len(df):
        v.check_numeric(df, a, f"{backend}.{name}", [k for k in numeric if k in named], ("x",))
    spec = ChartSpec(name=name, family="native", summary="", backends=(backend,), args=tuple(ARG_NAMES))
    spec.projection = projection
    with close_new_figures(), style_context(st):
        ax = fig = None
        if ax_given is not None:
            ax, fig = ax_given, ax_given.figure
        elif not grid:
            fig = plt.figure(figsize=st["figsize"], dpi=st["dpi"])
            ax = fig.add_subplot(projection=projection) if projection else fig.add_subplot()
        ctx = Ctx(plotter, spec, df, a, {}, options, st, backend, ax, fig)
        obj = run_draw(spec, backend, table[name], ctx)
        finish(obj, spec, st)
    plotter.last = obj
    if ax_given is None:
        export_and_show(obj, st)
    return obj
