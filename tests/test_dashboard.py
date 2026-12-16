import json
import os
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest

from plotlark import Dashboard, Model, Plotter, pivot, time_table

MOCK = ("window.Plotly={react:function(div,data,layout){div.__data=data;div.__layout=layout;"
        "div.on=function(n,f){this.__h=this.__h||{};this.__h[n]=f;};"
        "div.removeAllListeners=function(){this.__h={};};}};")


def make_df():
    r = np.random.default_rng(3)
    n = 240
    df = pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=n, freq="2D"),
        "city": r.choice(["Pune", "Mumbai", "Delhi"], n),
        "channel": r.choice(["web", "store"], n),
        "sales": r.gamma(4, 50, n).round(2),
    })
    df["profit"] = (df.sales * 0.2 + r.normal(0, 3, n)).round(2)
    df["region"] = np.where(df.city == "Delhi", "North", "West")
    return df


def build(df):
    d = Dashboard(df, title="T & Co <test>")
    d.kpi("Revenue", "sum", "sales", fmt="int", prefix="$", target=df.sales.sum() * 1.1)
    d.kpi("Margin", ratio=("profit", "sales"), fmt="pct")
    d.kpi("Orders", "count")
    d.slicer("city").slicer("date").slicer("sales")
    d.chart("bar", x="city", y="sales", color=None)
    d.chart("line", x="date", y="sales", grain="month")
    d.chart("donut", x="city", agg="count")
    d.chart("scatter", x="sales", y="profit", color="city")
    d.chart("hist", x="sales")
    d.chart("heatmap", x="city", y="channel", value="sales")
    d.chart("treemap", path=["region", "city"], y="sales")
    d.chart("box", x="city", y="sales")
    d.table("city", {"sales": "sum", "profit": "sum"})
    d.chart("bar", x=["region", "city"], y="sales", title="drill")
    return d


def test_node_dashboard_logic(tmp_path):
    if not shutil.which("node"):
        pytest.skip("node not installed")
    probe = subprocess.run(["node", "-e", "require('jsdom')"], capture_output=True)
    if probe.returncode:
        pytest.skip("jsdom not installed (npm i jsdom)")
    df = make_df()
    html = tmp_path / "d.html"
    html.write_text(build(df).to_html(plotly_js=MOCK), encoding="utf-8")
    per_city = df.groupby("city").sales.sum().sort_values(ascending=False)
    month = df.groupby(df.date.dt.to_period("M")).sales.sum()
    lo, hi = "2025-03-01", "2025-05-31"
    sel = df[(df.date >= lo) & (df.date <= pd.Timestamp(hi) + pd.Timedelta(days=1) - pd.Timedelta(ms := 1, "ms"))]
    thr = float(df.sales.quantile(0.5))
    e = {"n": len(df), "sales_sum": df.sales.sum(), "margin": df.profit.sum() / df.sales.sum(),
         "bar_cats": list(per_city.index), "bar_vals": list(per_city.values),
         "months": [str(m) for m in month.index], "month_vals": list(month.values),
         "pune_n": int((df.city == "Pune").sum()), "pune_sales": df[df.city == "Pune"].sales.sum(),
         "d_lo": lo, "d_hi": hi, "date_n": len(sel), "s_lo": thr, "num_n": int((df.sales >= thr).sum()),
         "delhi_n": int((df.city == "Delhi").sum()), "delhi_sales": df[df.city == "Delhi"].sales.sum(),
         "regions": list(df.groupby("region").sales.sum().sort_values(ascending=False).index)}
    (tmp_path / "e.json").write_text(json.dumps(e))
    here = os.path.dirname(__file__)
    res = subprocess.run(["node", os.path.join(here, "js_smoke.js"), str(html), str(tmp_path / "e.json")],
                         capture_output=True, text=True, encoding="utf-8")
    assert res.returncode == 0 and "JS OK" in res.stdout, res.stdout + res.stderr


def test_dashboard_html_and_validation(tmp_path):
    df = make_df()
    d = build(df)
    out = d.save(tmp_path / "x.html")
    text = open(out, encoding="utf-8").read()
    assert "T &amp; Co &lt;test&gt;" in text and 'id="spec"' in text and len(text) > 1_000_000
    assert d.to_html(plotly_js=MOCK) == d.to_html(plotly_js=MOCK)   # repeatable
    with pytest.raises(ValueError, match="Did you mean 'sales'"):
        Dashboard(df).slicer("salse")
    with pytest.raises(ValueError, match="not numeric"):
        Dashboard(df).kpi("x", "sum", "city")
    with pytest.raises(ValueError, match="Unknown aggregation"):
        Dashboard(df).kpi("x", "total", "sales")
    with pytest.raises(ValueError, match="Unknown visual"):
        Dashboard(df).chart("sankey", x="city")
    with pytest.raises(ValueError, match="needs y"):
        Dashboard(df).chart("bar", x="city")
    with pytest.raises(ValueError, match="Empty"):
        Dashboard(df).to_html()
    with pytest.warns(UserWarning, match="sample"):
        Dashboard(df, max_rows=50).kpi("n", "count").to_html(plotly_js="")


def test_auto_dashboard_and_plotter(tmp_path):
    df = make_df()
    p = Plotter(df, theme="midnight")
    d = p.bi(tmp_path / "a.html", title="Auto")
    assert d.theme == "dark" and (tmp_path / "a.html").exists()
    spec = json.loads(d.to_html(plotly_js="").split('type="application/json">')[1].split("</script>")[0])
    kinds = {v["type"] for v in spec["visuals"]}
    assert {"line", "bar", "donut", "scatter", "hist", "heatmap", "table"} <= kinds
    assert spec["dateCol"] == "date" and len(spec["kpis"]) >= 3


def test_time_table_values():
    df = make_df()
    t = time_table(df, "date", "sales", "M")
    m = df.groupby(df.date.dt.to_period("M")).sales.sum()
    assert np.allclose(t.sales.values, m.values)
    assert np.isclose(t.change_pct.iloc[1], (m.iloc[1] / m.iloc[0] - 1) * 100)
    assert np.isclose(t.yoy_pct.iloc[12], (m.iloc[12] / m.iloc[0] - 1) * 100)
    assert np.isclose(t.ytd.iloc[2], m.iloc[:3].sum())
    assert np.isclose(t.rolling_3.iloc[5], m.iloc[3:6].mean())
    assert len(time_table(df, "date", "sales", "Q")) >= 2
    with pytest.raises(ValueError, match="datetime"):
        time_table(df.assign(date=df.date.astype(str)), "date", "sales")


def test_pivot():
    df = make_df()
    m = pivot(df, "city", "channel", "sales")
    assert np.isclose(m.loc["Total", "Total"], df.sales.sum())
    assert np.isclose(m.loc["Pune", "web"], df[(df.city == "Pune") & (df.channel == "web")].sales.sum())
    assert Plotter(df).pivot("city", values="sales", heat=True) is not None


def test_model_relationships_and_measures():
    sales = pd.DataFrame({"id": range(6), "cust": [1, 1, 2, 3, 3, 9], "amount": [10, 20, 30, 40, 50, 60]})
    cust = pd.DataFrame({"id": [1, 2, 3], "name": ["A", "B", "C"], "segment": ["x", "y", "x"]})
    m = Model().add("sales", sales).add("cust", cust).relate("sales.cust", "cust.id")
    flat = m.flatten("sales")
    assert len(flat) == 6 and "segment" in flat and flat.loc[5, "segment"] != flat.loc[5, "segment"]
    assert "id" in flat and "cust_id" not in flat
    assert "1 unmatched" in m.check()[0]
    m.measure("Avg", lambda d: d.amount.mean())
    assert m.eval("Avg", flat) == 35
    by = m.eval("Avg", flat, by="segment")
    assert by["x"] == 30 and by["y"] == 30
    with pytest.raises(ValueError, match="duplicate"):
        Model().add("a", sales).add("b", sales).relate("a.cust", "b.cust")
    with pytest.raises(ValueError, match="Did you mean 'Avg'"):
        m.eval("Avgg", flat)
    with pytest.raises(ValueError, match="Unknown table"):
        m.relate("nope.x", "cust.id")
    geo = pd.DataFrame({"segment": ["x", "y"], "region": ["N", "S"]})
    m2 = Model().add("sales", sales).add("cust", cust).add("geo", geo)
    m2.relate("sales.cust", "cust.id").relate("cust.segment", "geo.segment")
    assert set(m2.flatten("sales").region.dropna()) == {"N", "S"}


def test_user_data_cannot_break_template():
    df = pd.DataFrame({"t": ["__APP__", "</script><b>", "__PLOTLY__"] * 4, "v": range(12)})
    d = Dashboard(df, title="__SPEC__").kpi("n", "count").chart("bar", x="t", y="v")
    html = d.to_html(plotly_js="/*P*/")
    assert html.count("__APP__") == 4 and "</script><b>" not in html and "/*P*/" in html
