"""Regression tests for bugs found in the 0.6.0 review (B1-B3, B6-B10, S1-S2).

Each test failed before the fix. Keep them: they pin the behaviour.
"""
import json
import os
import shutil
import subprocess

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from plotlark import (ColumnNotFoundError, DataError, Dashboard, ExportError, Model, Plotter,
                       PlotlarkError)
from plotlark.__main__ import main

HERE = os.path.dirname(__file__)


def P(d, **kw):
    return Plotter(d, show=False, **kw)


# ---- B1: sampling must be visible, not silent ----------------------------------------------
def test_b1_dashboard_discloses_sampling(recwarn):
    d = Dashboard(pd.DataFrame({"s": np.ones(500)}), max_rows=100).kpi("S", "sum", "s")
    spec = d._spec()
    assert spec["sampled"] == {"used": 100, "total": 500}
    html = d.to_html(plotly_js="")
    assert "sample" in html.lower() and "500" in html


def test_b1_no_sampling_flag_when_complete():
    spec = Dashboard(pd.DataFrame({"s": [1, 2, 3]})).kpi("S", "sum", "s")._spec()
    assert spec["sampled"] is None


# ---- B2: integer column labels are validated ------------------------------------------------
def test_b2_missing_integer_column_raises():
    p = P(pd.DataFrame(np.random.rand(10, 2)))
    with pytest.raises(ColumnNotFoundError):
        p.plot("scatter", x=0, y=9)


def test_b2_valid_integer_columns_still_work():
    p = P(pd.DataFrame(np.random.rand(10, 2)))
    assert p.plot("scatter", x=0, y=1) is not None
    assert p.plot("histogram", column=0) is not None


def test_b2_numeric_yerr_literal_still_allowed():
    d = pd.DataFrame({"a": [1.0, 2, 3], "b": [2.0, 3, 4]})
    assert P(d).plot("errorbar", x="a", y="b", yerr=0.5) is not None


# ---- B3 / S1 / S2: dashboard JavaScript and HTML -------------------------------------------
needs_jsdom = pytest.mark.skipif(
    not shutil.which("node") or subprocess.run(["node", "-e", "require('jsdom')"], cwd=HERE + "/..",
                                               capture_output=True).returncode != 0,
    reason="node + jsdom not installed")

PROBE = r"""
const {JSDOM}=require('jsdom');
(async()=>{
 const dom=await JSDOM.fromFile(process.argv[2],{runScripts:'dangerously',pretendToBeVisual:true});
 await new Promise(r=>setTimeout(r,300));
 const w=dom.window,Q=w.__qp,out={};
 out.started=!!Q;
 w.document.querySelectorAll('.slicer input[type=checkbox]').forEach(cb=>{if(cb.value==='(blank)'){cb.checked=true;
   cb.parentElement.parentElement.dispatchEvent(new w.Event('change',{bubbles:true}));}});
 out.blankRows=Q.rows().length;
 out.csv=[Q.csvCell('=HYPERLINK("x")'),Q.csvCell('+1'),Q.csvCell('@a'),Q.csvCell('-1'),Q.csvCell('ok'),Q.csvCell(5)];
 out.imgs=w.document.querySelectorAll('.kpi img').length;
 console.log(JSON.stringify(out));
})();
"""

MOCK = ("window.Plotly={react:function(d){},};")


@needs_jsdom
def test_b3_s1_s2_js_behaviour(tmp_path):
    df = pd.DataFrame({"city": ["a", None, "b", None, "a"], "v": [1, 2, 3, 4, 5]})
    d = Dashboard(df).kpi("V", "sum", "v", prefix="<img src=x onerror=alert(1)>").slicer("city")
    html = tmp_path / "d.html"
    html.write_text(d.to_html(plotly_js=MOCK), encoding="utf-8")
    probe = tmp_path / "probe.js"
    probe.write_text(PROBE, encoding="utf-8")
    env = {**os.environ, "NODE_PATH": os.path.abspath(os.path.join(HERE, "..", "node_modules"))}
    res = subprocess.run(["node", str(probe), str(html)], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
    out = json.loads(res.stdout.strip().splitlines()[-1])
    assert out["started"]
    assert out["blankRows"] == 2                                   # B3
    assert out["csv"][:4] == ["\"'=HYPERLINK(\"\"x\"\")\"", "'+1", "'@a", "'-1"]   # S1
    assert out["csv"][4:] == ["ok", "5"]
    assert out["imgs"] == 0                                        # S2 (prefix escaped)


def test_s2_theme_is_validated():
    for bad in ('x" onload="alert(1)', "<script>"):
        with pytest.raises(PlotlarkError):
            Dashboard(pd.DataFrame({"a": [1]}), theme=bad)
    for ok in ("light", "dark", "auto", "midnight", "darkgrid", "whitegrid"):
        Dashboard(pd.DataFrame({"a": [1]}), theme=ok)


# ---- B6: figures are closed when a call fails ------------------------------------------------
def test_b6_failed_calls_do_not_leak_figures():
    plt.close("all")
    p = P(pd.DataFrame({"a": [1.0, 2, 3], "b": [1.0, 2, 3]}))
    for _ in range(3):
        with pytest.raises(PlotlarkError):
            p.plot("scatter", x="a", y="b", not_an_option=1)
        with pytest.raises(PlotlarkError):
            p.matplotlib("scatter", x="a", y="zz")
    assert plt.get_fignums() == []


# ---- B7 / B8 / B10: every public error derives from PlotlarkError ---------------------------
D = pd.DataFrame({"city": list("abc") * 10, "sales": np.arange(30.), "g": [1, 2] * 15,
                  "d": pd.date_range("2025-01-01", periods=30)})
CASES = {
    "regression missing col": lambda: P(D).regression_summary("zz", "sales"),
    "regression text col": lambda: P(D).regression_summary("city", "sales"),
    "correlation bad col": lambda: P(D).correlation(columns=["zz"]),
    "clean bad col": lambda: P(D).clean_missing("mean", columns=["zz"]),
    "duplicates bad subset": lambda: P(D).duplicates(subset=["zz"]),
    "remove_duplicates bad subset": lambda: P(D).remove_duplicates(subset=["zz"]),
    "ask no match": lambda: P(D).ask("qwerty"),
    "ask only date (B8)": lambda: P(D).ask("show d"),
    "dup column names (B10)": lambda: P(pd.DataFrame([[1, 2]], columns=["a", "a"])),
    "dashboard bad agg": lambda: Dashboard(D).kpi("x", "nope", "sales"),
    "dashboard bad chart": lambda: Dashboard(D).chart("nope", x="city"),
    "dashboard bad column": lambda: Dashboard(D).slicer("zz"),
    "dashboard empty": lambda: Dashboard(D).to_html(plotly_js=""),
    "time_table not date": lambda: P(D).time_table("city", "sales"),
    "time_table bad freq": lambda: P(D).time_table("d", "sales", freq="X"),
    "model unknown table": lambda: Model().flatten("nope"),
}


@pytest.mark.parametrize("name", CASES)
def test_b7_errors_are_plotlark_errors(name):
    with pytest.raises(PlotlarkError):
        CASES[name]()


def test_b7_old_exception_types_still_catchable():
    with pytest.raises(ValueError):                    # backwards compatible
        Dashboard(D).kpi("x", "nope", "sales")
    with pytest.raises(ValueError):
        P(D).ask("qwerty")


def test_b7_cli_returns_2_not_traceback(tmp_path, capsys):
    f = tmp_path / "e.csv"
    f.write_text("a,b\n1,2\n")
    assert main([str(f), "--ask", "qwerty"]) == 2
    assert "error:" in capsys.readouterr().err


def test_b15_profile_of_empty_plotter_is_empty_frame():
    assert Plotter().profile().empty


# ---- B9: report ----------------------------------------------------------------------------
def test_b9_report_with_text_only_data(tmp_path):
    p = P(pd.DataFrame({"n": [f"x{i}" for i in range(30)]}))
    out = p.report(str(tmp_path / "r.html"))
    assert "Key findings" in open(out, encoding="utf-8").read()


def test_b9_report_missing_folder_is_export_error(tmp_path):
    with pytest.raises(ExportError):
        P(D).report(str(tmp_path / "nope" / "r.html"))


def test_overview_without_plottable_columns_is_clear_error():
    with pytest.raises(DataError):
        P(pd.DataFrame({"n": [f"x{i}" for i in range(30)]})).overview()
