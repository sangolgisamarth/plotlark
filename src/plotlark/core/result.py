"""Helpers for the objects charts return (Axes, Figure or a Seaborn grid)."""
from matplotlib.figure import Figure


def axes_of(obj):
    if hasattr(obj, "ax_joint"):
        return [obj.ax_joint, obj.ax_marg_x, obj.ax_marg_y]
    if hasattr(obj, "ax_heatmap"):
        return [obj.ax_heatmap]
    if hasattr(getattr(obj, "axes", None), "flat"):
        return list(obj.axes.flat)
    if isinstance(obj, Figure):
        return list(obj.axes)
    return [obj]


def figure_of(obj):
    fig = getattr(obj, "figure", None)
    if fig is None or callable(fig):
        fig = getattr(obj, "fig", None)
    return fig if fig is not None else obj


def is_grid(obj):
    return any(hasattr(obj, a) for a in ("ax_joint", "ax_heatmap")) or hasattr(
        getattr(obj, "axes", None), "flat")
