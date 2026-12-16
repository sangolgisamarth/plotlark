"""Runs the spec's ten checks (section 15) against every chart in the registry."""
import socket

import matplotlib
import numpy as np
import pytest

from plotlark import (BackendError, ColumnNotFoundError, ColumnTypeError, EmptyDataError,
                       InvalidOptionError, OverwriteError, Plotter, REGISTRY, UnknownChartError)
from plotlark.core.registry import STATUSES, catalog, markdown_catalog, resolve
from plotlark.core.result import axes_of, figure_of

NAMES = sorted(REGISTRY)
COLUMN_ARGS = ("x", "y", "z", "hue", "size", "style", "u", "v", "yerr", "values", "labels", "column", "columns")


def p_for(df, **kw):
    return Plotter(df, show=False, **kw)


def test_every_chart_has_status_and_example():
    for s in REGISTRY.values():
        assert s.status in STATUSES and s.summary and s.backends and s.example is not None
    assert len(catalog()) == len(REGISTRY)
    assert catalog(status="planned").empty                    # nothing advertised without code


@pytest.mark.parametrize("name", NAMES)
def test_1_valid_input_and_7_returns_figure_axes(df, name):
    obj = p_for(df).plot(name, **REGISTRY[name].example)
    assert obj is not None
    assert isinstance(figure_of(obj), matplotlib.figure.Figure)
    assert axes_of(obj)


@pytest.mark.parametrize("name", NAMES)
def test_2_missing_column(df, name):
    ex = REGISTRY[name].example
    for k, val in ex.items():
        if k in COLUMN_ARGS and (isinstance(val, str) or isinstance(val, list)):
            bad = {**ex, k: "nope" if isinstance(val, str) else ["nope"]}
            with pytest.raises(ColumnNotFoundError):
                p_for(df).plot(name, **bad)
            return
    pytest.skip("chart takes no column arguments")


@pytest.mark.parametrize("name", NAMES)
def test_3_wrong_column_type(df, name):
    s = REGISTRY[name]
    for k in s.numeric:
        key = "x" if (k == "x" and "column" in s.arg_map and "x" not in s.example) else k
        if key in s.example and (isinstance(s.example[key], (str, list))):
            bad = {**s.example, key: "g" if isinstance(s.example[key], str) else ["g"]}
            with pytest.raises(ColumnTypeError):
                p_for(df).plot(name, **bad)
            return
    pytest.skip("no numeric column arguments")


@pytest.mark.parametrize("name", NAMES)
def test_4_empty_dataset(df, name):
    s = REGISTRY[name]
    if not s.needs_data or isinstance(s.example.get("data"), np.ndarray):
        pytest.skip("chart does not read the table")
    with pytest.raises(EmptyDataError):
        p_for(df.iloc[0:0]).plot(name, **s.example)


@pytest.mark.parametrize("name", NAMES)
def test_5_missing_values(df, name):
    s = REGISTRY[name]
    if s.grid_input or not s.needs_data:
        pytest.skip("needs a complete grid or no table")
    d = df.copy()
    for k, val in s.example.items():
        if k in COLUMN_ARGS:
            for col in (val if isinstance(val, list) else [val]):
                if isinstance(col, str) and col in d.columns:
                    d.loc[d.index[[3, 11, 19, 27]], col] = np.nan
    assert p_for(d).plot(name, **s.example) is not None


@pytest.mark.parametrize("name", NAMES)
def test_6_backend_compatibility(df, name):
    s = REGISTRY[name]
    for b in ("matplotlib", "seaborn"):
        if b in s.backends:
            assert p_for(df).plot(name, backend=b, **s.example) is not None
        else:
            with pytest.raises(BackendError):
                p_for(df).plot(name, backend=b, **s.example)


@pytest.mark.parametrize("name", NAMES)
def test_8_export(df, name, tmp_path):
    out = tmp_path / f"{name}.png"
    p_for(df).plot(name, save=out, **REGISTRY[name].example)
    assert out.exists() and out.stat().st_size > 500
    with pytest.raises(OverwriteError):
        p_for(df).plot(name, save=out, **REGISTRY[name].example)
    p_for(df).plot(name, save=out, overwrite=True, **REGISTRY[name].example)


@pytest.mark.parametrize("name", NAMES)
def test_9_invalid_option(df, name):
    with pytest.raises(InvalidOptionError):
        p_for(df).plot(name, bogus_option_xyz=1, **REGISTRY[name].example)


def test_10_headless_and_default_show_does_not_block(df):
    assert matplotlib.get_backend().lower() == "agg"
    Plotter(df).plot("scatter", x="a", y="b")            # show=True by default, still returns


def test_works_without_network(df, monkeypatch):
    def blocked(*a, **k):
        raise RuntimeError("network access attempted")
    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket, "getaddrinfo", blocked)
    p = p_for(df)
    for name in NAMES:
        p.plot(name, **REGISTRY[name].example)


def test_unknown_chart_and_aliases(df):
    with pytest.raises(UnknownChartError, match="Did you mean 'scatter'"):
        p_for(df).plot("scater", x="a", y="b")
    assert resolve("hist").name == "histogram" and resolve("RESID").name == "residual"
    assert resolve("catplot").name == "cat"


def test_unsupported_arguments_are_errors_not_ignored(df):
    with pytest.raises(InvalidOptionError, match="does not use 'z'"):
        p_for(df).plot("scatter", x="a", y="b", z="c")
    with pytest.raises(InvalidOptionError, match="needs"):
        p_for(df).plot("scatter", x="a")
    with pytest.raises(InvalidOptionError, match="not supported by the matplotlib backend"):
        p_for(df).plot("scatter", x="a", y="b", style="g", backend="matplotlib")
    with pytest.raises(InvalidOptionError, match="Unknown backend"):
        p_for(df).plot("scatter", x="a", y="b", backend="plotly")


def test_catalog_markdown_lists_every_chart():
    md = markdown_catalog()
    assert all(f"`{n}`" in md for n in NAMES)
