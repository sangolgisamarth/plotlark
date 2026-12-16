"""Multi-panel figures and deterministic chart recommendations."""
import matplotlib.pyplot as plt

from ..core.engine import close_new_figures, export_and_show
from ..data.types import kind_of
from ..exceptions import DataError, InvalidOptionError
from ..themes import style_context
from ..utils.helpers import did_you_mean

# Deterministic rules (documented in docs/quickstart.md). They suggest; the user decides.
RULES = (
    ("date + numeric", "line"), ("two numeric", "scatter"), ("one numeric", "histogram"),
    ("category + numeric", "box (many rows per category) or bar"),
    ("several numeric", "correlation heatmap"), ("category only", "count"),
)


def recommend(df, x=None, y=None, columns=None):
    """Return (chart, arguments, reason) from column types. No model, no network."""
    if columns is not None:
        df = df[list(columns)]
    if x is not None and x not in df.columns:
        raise InvalidOptionError(f"Column '{x}' not found.{did_you_mean(x, df.columns)}")
    if y is not None and y not in df.columns:
        raise InvalidOptionError(f"Column '{y}' not found.{did_you_mean(y, df.columns)}")
    if x is None and y is None:
        kinds = {c: kind_of(df[c]) for c in df.columns}
        dates = [c for c, k in kinds.items() if k == "date"]
        nums = [c for c, k in kinds.items() if k == "num"]
        cats = [c for c, k in kinds.items() if k == "cat"]
        if dates and nums:
            return "line", {"x": dates[0], "y": nums[0]}, "date and numeric column -> trend"
        if len(nums) > 2:
            return "correlation", {}, "several numeric columns -> correlation heatmap"
        if len(nums) == 2:
            return "scatter", {"x": nums[0], "y": nums[1]}, "two numeric columns -> relationship"
        if len(nums) == 1:
            return "histogram", {"x": nums[0]}, "one numeric column -> distribution"
        if cats:
            return "count", {"x": cats[0]}, "categories only -> counts"
        raise InvalidOptionError("No plottable columns found.")
    if y is None:
        k = kind_of(df[x])
        return (("histogram", {"x": x}, "one numeric column -> distribution") if k == "num"
                else ("count", {"x": x}, "categories only -> counts"))
    kx, ky = kind_of(df[x]), kind_of(df[y])
    if kx == "date" and ky == "num":
        return "line", {"x": x, "y": y}, "date and numeric column -> trend"
    if kx == "num" and ky == "num":
        return "scatter", {"x": x, "y": y}, "two numeric columns -> relationship"
    if ky == "num":
        many = len(df) / max(df[x].nunique(), 1) >= 20
        return ("box" if many else "bar"), {"x": x, "y": y}, "category and numeric column"
    if kx == "num":
        return "box", {"x": y, "y": x}, "numeric column split by category"
    return "count", {"x": x, "hue": y}, "two categorical columns -> counts"


def dashboard(plotter, specs, cols=2, **options):
    """Several charts in one Matplotlib figure.

    specs: [("bar", "city", "sales"), ("hist", "profit", {"color": "red"}), ("heatmap",)]
    """
    st = {k: options.pop(k, plotter.defaults[k]) for k in plotter.defaults}
    if options:
        raise InvalidOptionError(f"Unknown option(s) for dashboard/overview: {', '.join(sorted(options))}. "
                                 f"Valid settings: {', '.join(plotter.defaults)}")
    rows = -(-len(specs) // cols)
    w, h = st["figsize"]
    panel = {k: st[k] for k in ("theme", "context", "font_scale", "palette", "font_family")}
    with close_new_figures(), style_context(st):
        fig, axes = plt.subplots(rows, cols, figsize=(w * cols * 0.7, h * rows * 0.7),
                                 dpi=st["dpi"], squeeze=False)
        flat = list(axes.flat)
        for ax, spec in zip(flat, specs):
            kind, *rest = spec
            opts = rest.pop() if rest and isinstance(rest[-1], dict) else {}
            x = rest[0] if len(rest) > 0 else None
            y = rest[1] if len(rest) > 1 else None
            if kind == "auto":
                kind, kw, _ = recommend(plotter.df, x, y)
                x, y = kw.get("x"), kw.get("y")
                opts = {**{k: v for k, v in kw.items() if k not in ("x", "y")}, **opts}
            plotter.plot(kind, x, y, ax=ax, **{**panel, **opts})
        for ax in flat[len(specs):]:
            ax.axis("off")
        if st["title"]:
            fig.suptitle(st["title"], fontsize=16)
        fig.tight_layout()
    export_and_show(fig, st)
    plotter.last = fig
    return fig


def overview(plotter, max_numeric=6, **options):
    """Instant EDA: distributions, category counts and correlation."""
    df = plotter.df
    num = [c for c in df.columns if kind_of(df[c]) == "num"][:max_numeric]
    cat = [c for c in df.columns if kind_of(df[c]) == "cat" and df[c].nunique() <= 20][:2]
    specs = [("histogram", c, {"kde": True}) for c in num] + [("count", c) for c in cat]
    if len(num) > 1:
        specs.append(("heatmap",))
    if not specs:
        raise DataError("Nothing to summarise: the data has no numeric columns and no text column with "
                        "20 or fewer distinct values.")
    options.setdefault("title", "Data overview")
    return dashboard(plotter, specs, **options)
