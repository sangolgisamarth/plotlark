import pandas as pd

from ..core.validation import check_columns, check_numeric
from ..exports.image import save_figure


def outliers(p, col, by=None, **options):
    """Box plot with IQR outliers highlighted. Returns (axes, outlier rows)."""
    a = {"x": by, "y": col}
    check_columns(p.df, a, ["x", "y"])
    check_numeric(p.df, a, "outliers", ["y"])
    save = options.pop("save", p.defaults["save"])
    overwrite = options.pop("overwrite", p.defaults["overwrite"])
    ax = p.plot("box", by, col, save=None, show=False, **options)
    rows = []
    groups = [(None, p.df)] if by is None else list(p.df.groupby(by))
    labels = [t.get_text() for t in ax.get_xticklabels()]
    for key, g in groups:
        s = g[col].dropna()
        if s.empty:
            continue
        q1, q3 = s.quantile([0.25, 0.75])
        iqr = q3 - q1
        bad = g[(g[col] < q1 - 1.5 * iqr) | (g[col] > q3 + 1.5 * iqr)]
        rows.append(bad)
        pos = 0 if by is None else (labels.index(str(key)) if str(key) in labels else 0)
        if len(bad):
            ax.scatter([pos] * len(bad), bad[col], color="red", zorder=5, s=40)
    found = pd.concat(rows) if rows else p.df.iloc[0:0]
    ax.set_title(options.get("title") or f"{col}: {len(found)} outlier(s) highlighted (IQR rule)")
    if save:
        save_figure(ax.figure, save, dpi=p.defaults["dpi"], overwrite=overwrite)
    p.last = ax
    return ax, found
