"""Regression tests for review items S3-S6 (S1/S2 live in test_regressions.py)."""
import base64
import hashlib
import re
import warnings

import pandas as pd
import pytest

from plotlark import DataLoadError, Dashboard, InvalidValueError, OptionalDependencyError, Plotter
from plotlark.interactive._cdn import PLOTLY_CDN_SRI, PLOTLY_CDN_URL, PLOTLY_JS_VERSION, cdn_script_tag


# ---- S3: redacted reports -------------------------------------------------------------------
def test_report_redact_contains_no_values(tmp_path):
    df = pd.DataFrame({"name": ["Alice Secret", "Bob Secret"], "salary": [123456, 654321], "n": [1, None]})
    out = Plotter(df, show=False).report(tmp_path / "r.html", redact=True)
    text = open(out, encoding="utf-8").read()
    for leaked in ("Alice", "Bob", "123456", "654321", "data:image", "<img"):
        assert leaked not in text
    assert "salary" in text and "2 rows, 3 columns" in text
    assert "https://" not in text and "http://" not in text


def test_report_redact_escapes_column_names(tmp_path):
    df = pd.DataFrame({"<b>x</b>": [1, 2]})
    text = open(Plotter(df, show=False).report(tmp_path / "r.html", redact=True), encoding="utf-8").read()
    assert "<b>x</b>" not in text and "&lt;b&gt;x&lt;/b&gt;" in text


def test_report_default_is_not_redacted(tmp_path):
    df = pd.DataFrame({"name": ["Alice", "Bob"], "v": [1.5, 2.5]})
    text = open(Plotter(df, show=False).report(tmp_path / "r.html"), encoding="utf-8").read()
    assert "Alice" in text


def test_cli_redact(tmp_path):
    from plotlark.__main__ import main
    pd.DataFrame({"name": ["Alice Secret"], "v": [1]}).to_csv(tmp_path / "d.csv", index=False)
    assert main([str(tmp_path / "d.csv"), "--report", str(tmp_path / "r.html"), "--redact"]) == 0
    assert "Alice" not in (tmp_path / "r.html").read_text(encoding="utf-8")


# ---- S4: CDN is pinned and integrity-checked --------------------------------------------------
def test_cdn_tag_has_sri_and_pinned_version():
    tag = cdn_script_tag()
    assert PLOTLY_JS_VERSION in PLOTLY_CDN_URL and "latest" not in PLOTLY_CDN_URL
    assert f'integrity="{PLOTLY_CDN_SRI}"' in tag and 'crossorigin="anonymous"' in tag
    assert re.fullmatch(r"sha384-[A-Za-z0-9+/]{64}", PLOTLY_CDN_SRI)


def test_sri_hash_matches_bundled_plotly_when_versions_agree():
    offline = pytest.importorskip("plotly.offline")
    js = offline.get_plotlyjs()
    if f"plotly.js v{PLOTLY_JS_VERSION}" not in js[:200]:
        pytest.skip("installed Plotly bundles a different plotly.js version")
    digest = "sha384-" + base64.b64encode(hashlib.sha384(js.encode("utf-8")).digest()).decode()
    assert digest == PLOTLY_CDN_SRI


def test_dashboard_cdn_mode_uses_sri():
    d = Dashboard(pd.DataFrame({"a": [1, 2]})).kpi("n", "count")
    with pytest.warns(UserWarning, match="integrity-checked"):
        html = d.to_html(offline=False)
    assert f'integrity="{PLOTLY_CDN_SRI}"' in html
    assert html.count('src="https://cdn.plot.ly') == 1


def test_offline_dashboard_never_falls_back_to_network(monkeypatch):
    import builtins
    real = builtins.__import__

    def fake(name, *a, **k):
        if name.startswith("plotly"):
            raise ImportError("no plotly")
        return real(name, *a, **k)
    monkeypatch.setattr(builtins, "__import__", fake)
    d = Dashboard(pd.DataFrame({"a": [1, 2]})).kpi("n", "count")
    with pytest.raises(OptionalDependencyError):
        d.to_html()


def test_interactive_save_embeds_plotly_by_default(tmp_path):
    pytest.importorskip("plotly")
    p = Plotter(pd.DataFrame({"a": [1, 2, 3], "b": [3, 2, 1]}), show=False)
    out = tmp_path / "i.html"
    p.interactive("scatter", "a", "b", save=str(out))
    text = out.read_text(encoding="utf-8")
    assert 'src="https://cdn.plot.ly' not in text and len(text) > 1_000_000


def test_interactive_cdn_is_opt_in_with_sri(tmp_path):
    pytest.importorskip("plotly")
    p = Plotter(pd.DataFrame({"a": [1, 2, 3], "b": [3, 2, 1]}), show=False)
    out = tmp_path / "i.html"
    with pytest.warns(UserWarning, match="integrity-checked"):
        p.interactive("scatter", "a", "b", save=str(out), cdn=True)
    text = out.read_text(encoding="utf-8")
    assert f'integrity="{PLOTLY_CDN_SRI}"' in text and len(text) < 500_000


# ---- S6: file size limit ---------------------------------------------------------------------
def test_max_bytes_rejects_large_files(tmp_path):
    f = tmp_path / "big.csv"
    pd.DataFrame({"a": range(1000)}).to_csv(f, index=False)
    with pytest.raises(DataLoadError, match="above the limit"):
        Plotter.from_file(f, max_bytes=100)
    assert len(Plotter.from_file(f, max_bytes=10_000_000).df) == 1000
    assert len(Plotter.from_file(f).df) == 1000                    # no limit by default


@pytest.mark.parametrize("bad", [0, -5, "10", True])
def test_max_bytes_validated(tmp_path, bad):
    f = tmp_path / "d.csv"
    f.write_text("a\n1\n")
    with pytest.raises(InvalidValueError):
        Plotter.from_file(f, max_bytes=bad)


def test_cli_max_mb(tmp_path, capsys):
    from plotlark.__main__ import main
    f = tmp_path / "d.csv"
    pd.DataFrame({"a": range(5000)}).to_csv(f, index=False)
    assert main([str(f), "--max-mb", "0.001"]) == 2
    assert "above the limit" in capsys.readouterr().err


# ---- S5: audit tooling is configured ---------------------------------------------------------
def test_ci_runs_dependency_audit_and_dependabot_exists():
    from pathlib import Path
    root = Path(__file__).parents[1]
    assert "pip-audit" in (root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "pip" in (root / ".github" / "dependabot.yml").read_text(encoding="utf-8")
