import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from ..core.registry import add
from ..exceptions import DataError, InvalidOptionError
from ._common import label_axes, legend


def _step_sns(c):
    return c.sns_call(sns.lineplot, ("x", "y", "hue"), defaults={"drawstyle": "steps-post"})


def _step_mpl(c):
    d = c.frame("x", "y", "hue").sort_values(c.x)
    for label, sub, color in c.groups(d):
        c.ax.step(sub[c.x], sub[c.y], where="post", color=color, label=label, **c.opts)
    label_axes(c, c.x, c.y)
    legend(c, c.hue)
    return c.ax


add("step", "time_series", "Values that hold until the next change", seaborn=_step_sns,
    matplotlib=_step_mpl, args=("x", "y", "hue"), required=("x", "y"), numeric=("y",),
    datetime_ok=("x",), example={"x": "date", "y": "a"})


def _to_numeric_x(s):
    if pd.api.types.is_datetime64_any_dtype(s):
        return ((s - s.min()).dt.total_seconds() / 86400).to_numpy()
    return s.to_numpy(dtype=float)


def _rolling(c):
    w = c.p["window"]
    if not isinstance(w, int) or w < 1:
        raise InvalidOptionError("window must be a positive whole number.")
    d = c.frame("x", "y").sort_values(c.x)
    color = c.main_color()
    c.ax.plot(d[c.x], d[c.y], color=color, alpha=0.35, label=c.y, **c.opts)
    c.ax.plot(d[c.x], d[c.y].rolling(w, min_periods=1, center=c.p["center"]).mean(),
              color=color, lw=2.5, label=f"{w}-point rolling mean")
    label_axes(c, c.x, c.y)
    c.ax.legend()
    return c.ax


add("rolling", "time_series", "Raw values with a rolling average", matplotlib=_rolling,
    args=("x", "y"), required=("x", "y"), numeric=("y",), datetime_ok=("x",),
    params={"window": 7, "center": False}, example={"x": "date", "y": "a", "window": 5})


# ---- seasonal decomposition (classical, no extra packages) --------------------------------
def decompose(y, period, model="additive"):
    n = len(y)
    if period < 2 or n < 2 * period:
        raise DataError(f"Seasonal decomposition needs at least two full periods: "
                        f"{2 * period} points for period={period}, but there are {n}.")
    if model not in ("additive", "multiplicative"):
        raise InvalidOptionError("model must be 'additive' or 'multiplicative'.")
    if model == "multiplicative" and (y <= 0).any():
        raise DataError("A multiplicative model needs all values to be positive.")
    k = np.ones(period) / period if period % 2 else np.r_[0.5, np.ones(period - 1), 0.5] / period
    core = np.convolve(y, k, mode="valid")
    pad = (len(k) - 1) // 2
    trend = np.full(n, np.nan)
    trend[pad:pad + len(core)] = core
    detr = y - trend if model == "additive" else y / trend
    means = np.array([np.nanmean(detr[i::period]) for i in range(period)])
    means = means - means.mean() if model == "additive" else means / means.mean()
    seasonal = np.tile(means, n // period + 1)[:n]
    resid = y - trend - seasonal if model == "additive" else y / (trend * seasonal)
    return trend, seasonal, resid


def _infer_period(x):
    if pd.api.types.is_datetime64_any_dtype(x) and len(x) > 2:
        step = x.sort_values().diff().median()
        days = step / pd.Timedelta(days=1)
        for lo, hi, p in ((0.9, 1.1, 7), (6, 8, 52), (27, 32, 12), (88, 93, 4)):
            if lo <= days <= hi:
                return p
    raise DataError("Could not infer the seasonal period. Pass period=<number of points per cycle>.")


def _seasonal(c):
    d = c.frame("x", "y").sort_values(c.x)
    period = c.p["period"] or _infer_period(d[c.x])
    y = d[c.y].to_numpy(dtype=float)
    trend, seasonal, resid = decompose(y, int(period), c.p["model"])
    w, h = c.st["figsize"]
    fig, axes = plt.subplots(4, 1, sharex=True, figsize=(w, h * 1.7), dpi=c.st["dpi"])
    color = c.main_color()
    for ax, (name, vals) in zip(axes, (("Observed", y), ("Trend", trend), ("Seasonal", seasonal),
                                       ("Residual", resid))):
        ax.plot(d[c.x].to_numpy(), vals, color=color, **c.opts)
        ax.set_ylabel(name)
    axes[-1].set_xlabel(c.x)
    fig.tight_layout()
    return fig


add("seasonal_decomposition", "time_series", "Split a series into trend, seasonal and residual parts",
    matplotlib=_seasonal, args=("x", "y"), required=("x", "y"), numeric=("y",), datetime_ok=("x",),
    params={"period": None, "model": "additive"}, own_figure=True,
    example={"x": "date", "y": "a", "period": 7},
    note="classical decomposition implemented with NumPy; period must be at most half the points")


def _forecast(c):
    d = c.frame("x", "y").sort_values(c.x)
    n_ahead = c.p["periods"]
    if not isinstance(n_ahead, int) or n_ahead < 1:
        raise InvalidOptionError("periods must be a positive whole number.")
    xn = _to_numeric_x(d[c.x])
    coef = np.polyfit(xn, d[c.y].to_numpy(float), c.p["degree"])
    fit = np.polyval(coef, xn)
    sigma = float(np.std(d[c.y].to_numpy(float) - fit, ddof=1)) if len(d) > 2 else 0.0
    step = float(np.median(np.diff(xn))) or 1.0
    fx = xn.max() + step * np.arange(1, n_ahead + 1)
    fy = np.polyval(coef, fx)
    if pd.api.types.is_datetime64_any_dtype(d[c.x]):
        fxs = d[c.x].max() + pd.to_timedelta(fx - xn.max(), unit="D")
    else:
        fxs = fx
    color = c.main_color()
    c.ax.plot(d[c.x], d[c.y], color=color, label=c.y, **c.opts)
    c.ax.plot(fxs, fy, "--", color="crimson", label=f"trend forecast (+{n_ahead})")
    c.ax.fill_between(fxs, fy - 1.96 * sigma, fy + 1.96 * sigma, color="crimson", alpha=0.15,
                      label="approx. 95% band")
    label_axes(c, c.x, c.y)
    c.ax.legend()
    return c.ax


add("forecast", "time_series", "Extend a trend line into the future (simple polynomial trend)",
    matplotlib=_forecast, args=("x", "y"), required=("x", "y"), numeric=("y",), datetime_ok=("x",),
    params={"periods": 10, "degree": 1}, status="experimental",
    example={"x": "date", "y": "a", "periods": 5},
    note="a trend extrapolation, not a statistical forecasting model; the band assumes steady spread")
