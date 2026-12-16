"""Default settings. Every key can be set once on Plotter(...) and overridden per chart."""

DEFAULTS = dict(
    theme="whitegrid", context="notebook", font_scale=1.0, font_family=None,
    palette="deep", color=None, grid=True, figsize=(8, 5), dpi=100,
    title=None, xlabel=None, ylabel=None, legend=True, legend_loc=None,
    rotate_x=None, xlim=None, ylim=None, logx=False, logy=False,
    bar_labels=False, despine=False, figure_background=None, axes_background=None,
    save=None, overwrite=False, show=True, backend="auto",
)

# Names that are data arguments, not styling settings.
ARG_NAMES = ("x", "y", "z", "data", "column", "hue", "size", "style", "labels",
             "values", "columns", "u", "v", "yerr")

BACKENDS = ("auto", "matplotlib", "seaborn")
