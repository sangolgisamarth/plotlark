import numpy as np
import pandas as pd
from pandas.api.types import is_datetime64_any_dtype as is_dt

from ..core.validation import check_columns, check_numeric
from ..exceptions import DataError
from ..exports.image import save_figure


def regression_summary(df, x, y):
    """Straight-line fit summary. States its assumptions; it does not prove cause."""
    a = {"x": x, "y": y}
    check_columns(df, a, ["x", "y"])
    check_numeric(df, a, "regression_summary", ["x", "y"])
    d = df[[x, y]].dropna()
    if len(d) < 3:
        raise DataError("A regression summary needs at least 3 complete rows.")
    xs, ys = d[x].to_numpy(float), d[y].to_numpy(float)
    slope, icpt = np.polyfit(xs, ys, 1)
    pred = slope * xs + icpt
    ss_res, ss_tot = float(((ys - pred) ** 2).sum()), float(((ys - ys.mean()) ** 2).sum())
    out = {"slope": float(slope), "intercept": float(icpt), "r_squared": 1 - ss_res / ss_tot if ss_tot else float("nan"),
           "n": int(len(d)), "method": "ordinary least squares, straight line",
           "assumptions": "linear relationship, roughly constant spread of residuals, independent rows"}
    try:
        from scipy import stats
        r = stats.linregress(xs, ys)
        out.update(p_value=float(r.pvalue), slope_stderr=float(r.stderr))
    except ImportError:
        pass
    return out


def trend(p, x, y, forecast=0, window=None, **options):
    """Line with fitted trend, optional rolling average and linear extension."""
    a = {"x": x, "y": y}
    check_columns(p.df, a, ["x", "y"])
    check_numeric(p.df, a, "trend", ["y"], ("x",))
    save = options.pop("save", p.defaults["save"])
    overwrite = options.pop("overwrite", p.defaults["overwrite"])
    d = p.df[[x, y]].dropna().sort_values(x)
    ax = p.plot("line", x, y, save=None, show=False, **options)
    xs = d[x]
    xn = ((xs - xs.min()).dt.total_seconds() / 86400) if is_dt(xs) else xs.astype(float)
    slope, icpt = np.polyfit(xn, d[y], 1)
    ax.plot(xs, slope * xn + icpt, "--", color="crimson", label="trend")
    if window:
        ax.plot(xs, d[y].rolling(window, min_periods=1).mean(), color="black", alpha=0.7,
                label=f"{window}-point average")
    if forecast:
        step = float(np.median(np.diff(xn))) or 1.0
        fn = xn.max() + step * np.arange(1, forecast + 1)
        fx = (xs.max() + pd.to_timedelta(fn - xn.max(), unit="D")) if is_dt(xs) else fn
        ax.plot(fx, slope * fn + icpt, ":", color="crimson", lw=2.5, label="linear extension")
    ax.legend()
    r = float(np.corrcoef(xn, d[y])[0, 1]) if d[y].std() else 0.0
    p.stats = {"slope_per_unit": float(slope), "r": r, "forecast_points": forecast,
               "method": "least-squares straight line"}
    if save:
        save_figure(ax.figure, save, dpi=p.defaults["dpi"], overwrite=overwrite)
    p.last = ax
    return ax
