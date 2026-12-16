import numpy as np
import pandas as pd
import pytest
from plotlark import Plotter, plot, KINDS

rng = np.random.default_rng(0)
df = pd.DataFrame({
    "a": rng.normal(size=60), "b": rng.normal(size=60), "c": rng.uniform(size=60),
    "g": rng.choice(["x", "y", "z"], 60), "h": rng.choice(["m", "n"], 60),
    "date": pd.date_range("2026-01-01", periods=60),
})
p = Plotter(df, palette="Set2", show=False)


@pytest.mark.parametrize("kind", ["bar", "box", "boxen", "violin", "strip", "swarm", "point"])
def test_categorical(kind):
    assert getattr(p, kind)("g", "a", hue="h", grid=False)


@pytest.mark.parametrize("kind", ["scatter", "line", "step", "reg", "resid"])
def test_relational(kind):
    assert getattr(p, kind)("a", "b", title="t", xlabel="X", ylabel="Y")


@pytest.mark.parametrize("kind", ["hist", "kde", "ecdf", "rug"])
def test_distribution(kind):
    assert getattr(p, kind)("a", color="red")


def test_count_pie_donut_area_stacked_heatmap():
    assert p.count("g", hue="h", labels=True)
    assert p.pie("g") and p.donut("g") and p.pie("g", "c")
    assert p.area("date", "a") and p.area("date", "c", hue="h")
    assert p.stacked("g", "c", hue="h")
    assert p.heatmap() and p.heatmap("g", "h", values="a")


def test_figure_level_and_routing():
    assert p.relplot("a", "b", hue="g", col="h")
    assert p.displot("a", col="g")
    assert p.catplot("g", "a", kind="violin")
    assert p.lmplot("a", "b", col="h")
    assert p.jointplot("a", "b", kind="hex")
    assert p.pairplot(hue="g")
    assert p.clustermap()
    assert p.scatter("a", "b", col="g")          # axes kind routed to a grid
    assert p.box("g", "a", row="h")


def test_auto_dashboard_overview(tmp_path):
    for x, y in [("a", None), ("g", None), ("a", "b"), ("g", "a"), ("date", "a"), ("g", "h")]:
        assert p.auto(x, y)
    fig = p.dashboard([("bar", "g", "a"), ("auto", "a", "b"), ("heatmap",)],
                      save=tmp_path / "d.png", title="T")
    assert fig and (tmp_path / "d.png").exists()
    assert p.overview()


def test_options_and_helpers(tmp_path):
    ax = p.bar("g", "a", theme="midnight", context="talk", logy=False, rotate_x=30,
               legend=False, despine=True, ylim=(-5, 5), save=tmp_path / "s.png")
    assert (tmp_path / "s.png").exists() and ax
    assert plot(df, "hist", "a")
    assert p.use(df.head(30)).hist("a")


def test_errors():
    with pytest.raises(ValueError, match="Did you mean 'a'"):
        p.bar("g", "aa")
    with pytest.raises(ValueError, match="Unknown chart"):
        p.plot("nope", "a")
    with pytest.raises(TypeError):
        Plotter(df, colour="red")
    with pytest.raises(AttributeError):
        p.barplot


def test_all_kinds_listed():
    assert {"bar", "relplot", "pie"} <= set(KINDS) and "dashboard" not in KINDS


# ---- advanced features -------------------------------------------------------
df2 = pd.DataFrame({
    "sales": rng.gamma(4, 30, 120), "visits": rng.poisson(50, 120),
    "city": rng.choice(["Pune", "Mumbai", "Delhi"], 120),
    "channel": rng.choice(["web", "store"], 120),
    "date": pd.date_range("2026-01-01", periods=120),
})
df2["profit"] = df2.sales * 0.3 + rng.normal(0, 5, 120)
df2.loc[3, "sales"] = 900          # planted outlier
df2["growth"] = np.arange(120) * 2.0 + rng.normal(0, 8, 120)
q = Plotter(df2)


def test_insights_find_planted_facts():
    text = " ".join(q.insights())
    assert "outlier" in text and "'sales' and 'profit'" in text and "trends upward" in text


@pytest.mark.parametrize("question,kind", [
    ("average sales by city", "bar"),
    ("total profit by channel", "bar"),
    ("top 2 cities by total sales", "bar"),
    ("sales vs profit", "reg"),
    ("sales over time", "line"),
    ("distribution of sales", "hist"),
    ("share of city", "pie"),
    ("how many by channel", "count"),
    ("compare sales across city", "compare"),
    ("show correlation heatmap", "heatmap"),
])
def test_ask(question, kind):
    assert q.ask(question)
    assert q.explanation.endswith(f"[{kind}]") or kind == "count"


def test_ask_typo_columns_and_errors():
    assert q.ask("average sale by citi")
    with pytest.raises(ValueError, match="Could not match"):
        q.ask("what is the meaning of life")


def test_compare_stats():
    q.compare("city", "sales")
    assert {"test", "p", "significant"} <= set(q.stats)
    two = Plotter(df2[df2.channel.isin(["web", "store"])])
    two.compare("channel", "profit")
    assert two.stats["groups"] == 2 and "effect_size" in two.stats
    with pytest.raises(ValueError):
        Plotter(df2.assign(one="a")).compare("one", "sales")


def test_trend_and_outliers(tmp_path):
    assert q.trend("date", "growth", forecast=10, window=7, save=tmp_path / "t.png")
    assert q.stats["slope_per_unit"] > 1.5 and (tmp_path / "t.png").exists()
    ax, bad = q.outliers("sales")
    assert 3 in bad.index
    ax, bad = q.outliers("sales", by="city")
    assert len(bad) >= 1


def test_interactive(tmp_path):
    pytest.importorskip("plotly")
    for kind, args in [("scatter", ("sales", "profit")), ("line", ("date", "sales")),
                       ("bar", ("city", "sales")), ("hist", ("sales",)),
                       ("box", ("city", "sales")), ("pie", ("city",)),
                       ("donut", ("city",)), ("heatmap", ())]:
        assert q.interactive(kind, *args)
    f = q.interactive("scatter", "sales", "profit", hue="city", col="channel",
                      theme="midnight", save=tmp_path / "i.html")
    assert (tmp_path / "i.html").exists() and f
    with pytest.raises((ValueError, TypeError)):          # InvalidOptionError
        q.interactive("pairplot")


def test_report_and_cli(tmp_path):
    out = q.report(tmp_path / "r.html", title="Demo")
    text = open(out, encoding="utf-8").read()
    assert "Key findings" in text and "data:image/png;base64" in text
    from plotlark.__main__ import main
    df2.to_csv(tmp_path / "d.csv", index=False)
    assert main([str(tmp_path / "d.csv"), "--insights", "--ask", "average sales by city",
                 "--save", str(tmp_path / "a.png"), "--report", str(tmp_path / "c.html")]) == 0
    assert (tmp_path / "a.png").exists() and (tmp_path / "c.html").exists()
    assert Plotter.from_file(tmp_path / "d.csv").hist("sales")
