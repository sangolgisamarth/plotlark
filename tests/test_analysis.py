"""Numerical checks: results are verified against independent calculations."""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from plotlark import DataError, InvalidOptionError, Plotter
from plotlark.visualization.time_series import decompose


def test_decomposition_recovers_planted_components():
    n, period = 120, 12
    t = np.arange(n)
    seasonal = np.tile(np.sin(2 * np.pi * np.arange(period) / period) * 5, n // period)
    y = 0.5 * t + seasonal + np.random.default_rng(0).normal(0, 0.2, n)
    trend, seas, resid = decompose(y, period)
    ok = ~np.isnan(trend)
    assert np.allclose(trend[ok], 0.5 * t[ok], atol=0.5)
    assert np.allclose(seas[:period], seasonal[:period], atol=0.5)
    assert np.nanstd(resid) < 0.5
    ym = np.exp(0.01 * t) * (1 + 0.2 * np.sin(2 * np.pi * t / period)) * 10
    assert decompose(ym, period, "multiplicative")[1].min() > 0.5
    with pytest.raises(DataError, match="positive"):
        decompose(y - 100, period, "multiplicative")


def test_forecast_extends_a_known_line(tmp_path):
    d = pd.DataFrame({"t": pd.date_range("2026-01-01", periods=30), "v": 2.0 * np.arange(30) + 5})
    p = Plotter(d, show=False)
    ax = p.plot("forecast", x="t", y="v", periods=5)
    xs, ys = ax.lines[1].get_data()
    assert np.allclose(ys, 2.0 * np.arange(30, 35) + 5)
    assert p.charts().set_index("chart").loc["forecast", "status"] == "experimental"


def test_rolling_window_values():
    d = pd.DataFrame({"t": range(10), "v": np.arange(10.0)})
    ax = Plotter(d, show=False).plot("rolling", x="t", y="v", window=3)
    _, rolled = ax.lines[1].get_data()
    assert np.allclose(rolled, pd.Series(np.arange(10.0)).rolling(3, min_periods=1).mean())
    with pytest.raises(InvalidOptionError):
        Plotter(d, show=False).plot("rolling", x="t", y="v", window=0)


def test_regression_summary_matches_scipy(df):
    from scipy import stats
    r = Plotter(df).regression_summary("a", "b")
    ref = stats.linregress(df.a, df.b)
    assert r["slope"] == pytest.approx(ref.slope) and r["r_squared"] == pytest.approx(ref.rvalue ** 2)
    assert r["p_value"] == pytest.approx(ref.pvalue) and "assumptions" in r and "method" in r


def test_correlation_method_and_values(df):
    p = Plotter(df)
    m = p.correlation(columns=["a", "b", "c"])
    assert m.loc["a", "b"] == pytest.approx(np.corrcoef(df.a, df.b)[0, 1])
    assert p.correlation("spearman").shape[0] >= 3
    with pytest.raises(InvalidOptionError, match="method must be"):
        p.correlation("magic")
    assert Plotter(df, show=False).correlation(plot=True) is not None


def test_compare_uses_sensible_test(df):
    p = Plotter(df, show=False)
    p.compare("g", "a")
    assert p.stats["test"] in {"ANOVA", "Kruskal-Wallis"} and 0 <= p.stats["p"] <= 1
    p.compare("h", "a")
    assert p.stats["test"] in {"Welch t-test", "Mann-Whitney U"} and "effect_size" in p.stats


def test_outliers_and_trend_and_insights(df):
    d = df.copy()
    d.loc[5, "a"] = 50
    p = Plotter(d, show=False)
    ax, bad = p.outliers("a")
    assert 5 in bad.index
    p.trend("date", "c", window=5, forecast=3)
    assert "slope_per_unit" in p.stats and p.stats["method"]
    assert any("outlier" in t for t in p.insights())


RECOMMEND = [  # section 10 of the spec
    (dict(x="date", y="a"), "line"), (dict(x="a", y="b"), "scatter"), (dict(x="a"), "histogram"),
    (dict(x="g", y="a"), "box|bar"), (dict(columns=["a", "b", "c"]), "correlation"), (dict(x="g"), "count"),
]


@pytest.mark.parametrize("kw,chart", RECOMMEND)
def test_recommendation_rules(df, kw, chart):
    p = Plotter(df, show=False)
    assert p.recommend(**kw)[0] in chart.split("|")
    assert p.auto_plot(**kw) is not None and any(c in p.explanation for c in chart.split("|"))


def test_recommendation_without_arguments_and_errors(df):
    p = Plotter(df, show=False)
    assert p.recommend()[0] == "line"
    assert p.recommend(columns=["a", "b"])[0] == "scatter"
    with pytest.raises(InvalidOptionError, match="Did you mean"):
        p.recommend(x="dat", y="a")


def test_ask_is_a_keyword_matcher(df):
    p = Plotter(df.assign(sales=df.c * 100, city=df.g), show=False)
    p.ask("average sales by city")
    assert "[bar]" in p.explanation
    assert "not AI" in Plotter.ask.__doc__


def test_dashboard_and_overview_panels(df, tmp_path):
    p = Plotter(df, show=False)
    fig = p.dashboard([("bar", "g", "a"), ("auto", "a", "b"), ("heatmap",)], title="T", save=tmp_path / "d.png")
    assert (tmp_path / "d.png").exists() and len(fig.axes) >= 4
    assert p.overview() is not None


def test_docs_catalog_is_current():
    from plotlark.core.registry import markdown_catalog
    path = Path(__file__).parents[1] / "docs" / "chart-catalog.md"
    assert path.read_text(encoding="utf-8").strip() == markdown_catalog().strip(), \
        "regenerate with: plotlark --catalog-md > docs/chart-catalog.md"


SRC = Path(__file__).parents[1] / "src" / "plotlark"


def test_no_network_or_unsafe_code_in_core_package():
    banned = re.compile(r"\b(eval|exec|compile|__import__|pickle|subprocess|os\.system|requests|urllib|"
                        r"http\.client|socket|ftplib|smtplib|telemetry)\b")
    for f in SRC.rglob("*.py"):
        if "interactive" in f.parts:
            continue                      # optional add-on: only the opt-in CDN string below
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            code = line.split("#")[0]
            if banned.search(code) and not line.strip().startswith(('"', "'", "r'", 'r"')):
                pytest.fail(f"{f.name}:{i}: {line.strip()}")


def test_optional_cdn_is_opt_in_only():
    text = (SRC / "interactive" / "_cdn.py").read_text(encoding="utf-8")
    assert text.count("cdn.plot.ly") >= 1
    import warnings
    from plotlark import Dashboard
    d = Dashboard(pd.DataFrame({"a": [1, 2]})).kpi("n", "count")
    with pytest.warns(UserWarning, match="needs an internet connection"):
        d.to_html(offline=False)


@pytest.mark.parametrize("script", sorted((Path(__file__).parents[1] / "examples").glob("[a-z]*.py")))
def test_example_scripts_run(script, tmp_path):
    import os
    import subprocess
    import sys
    env = {**os.environ, "MPLBACKEND": "Agg", "PYTHONPATH": str(script.parent)}
    r = subprocess.run([sys.executable, str(script)], cwd=tmp_path, env=env, capture_output=True,
                       text=True, encoding="utf-8", timeout=180)
    assert r.returncode == 0, r.stderr[-1500:]
    assert list(tmp_path.glob("*.png"))
