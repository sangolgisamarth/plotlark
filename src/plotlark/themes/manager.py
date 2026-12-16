import matplotlib as mpl
import seaborn as sns

from ..exceptions import InvalidOptionError
from ..utils.helpers import Stack, did_you_mean
from .palettes import resolve_palette

_MIDNIGHT = {
    "axes.facecolor": "#1e1e2e", "figure.facecolor": "#181825", "text.color": "#cdd6f4",
    "axes.labelcolor": "#cdd6f4", "xtick.color": "#cdd6f4", "ytick.color": "#cdd6f4",
    "grid.color": "#45475a", "axes.edgecolor": "#45475a", "savefig.facecolor": "#181825"}

THEMES = {  # name -> (seaborn style or None for Matplotlib defaults, rc overrides)
    "default": (None, {}),
    "whitegrid": ("whitegrid", {}), "darkgrid": ("darkgrid", {}),
    "white": ("white", {}), "dark": ("dark", {}), "ticks": ("ticks", {}),
    "minimal": ("white", {"axes.spines.top": False, "axes.spines.right": False}),
    "midnight": ("darkgrid", _MIDNIGHT),
}


def available_themes():
    return list(THEMES)


def style_context(st):
    """Context manager applying theme, context, fonts, backgrounds and palette."""
    theme = st["theme"]
    if theme not in THEMES:
        raise InvalidOptionError(f"Unknown theme '{theme}'.{did_you_mean(theme, THEMES)} "
                                 f"Themes: {', '.join(THEMES)}")
    style, rc = THEMES[theme]
    rc = dict(rc)
    if st.get("font_family"):
        rc["font.family"] = st["font_family"]
    if st.get("figure_background"):
        rc["figure.facecolor"] = rc["savefig.facecolor"] = st["figure_background"]
    if st.get("axes_background"):
        rc["axes.facecolor"] = st["axes_background"]
    managers = []
    if style is None:
        managers.append(mpl.rc_context({**mpl.rcParamsDefault, **rc}))
    else:
        managers.append(sns.axes_style(style, rc=rc))
    managers.append(sns.plotting_context(st["context"], font_scale=st["font_scale"]))
    managers.append(sns.color_palette(resolve_palette(st["palette"])))
    return Stack(*managers)
