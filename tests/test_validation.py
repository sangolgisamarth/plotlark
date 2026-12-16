import numpy as np
import pandas as pd
import pytest

from plotlark import (ColumnNotFoundError, ColumnTypeError, DataError, EmptyDataError,
                       InvalidOptionError, Plotter)


@pytest.fixture
def p(df):
    return Plotter(df, show=False)


def test_column_errors_suggest_and_list(p):
    with pytest.raises(ColumnNotFoundError, match="Did you mean 'date'") as e:
        p.plot("line", x="dat", y="a")
    assert "Available:" in str(e.value)


def test_hue_and_other_columns_are_checked(p):
    with pytest.raises(ColumnNotFoundError, match="hue"):
        p.plot("scatter", x="a", y="b", hue="nope")


def test_text_where_numbers_needed(p):
    with pytest.raises(ColumnTypeError, match="must be numeric"):
        p.plot("scatter", x="a", y="g")


def test_dates_allowed_where_documented(p):
    assert p.plot("scatter", x="date", y="a")


def test_all_missing_column(df):
    d = df.copy()
    d["a"] = np.nan
    with pytest.raises(EmptyDataError, match="only missing values"):
        Plotter(d, show=False).plot("histogram", x="a")


def test_settings_and_options_are_validated(df):
    with pytest.raises(InvalidOptionError, match="Unknown setting"):
        Plotter(df, colour="red")
    with pytest.raises(InvalidOptionError, match="Unknown theme"):
        Plotter(df, show=False).plot("scatter", x="a", y="b", theme="neon")
    with pytest.raises(InvalidOptionError, match="Invalid option"):
        Plotter(df, show=False).plot("scatter", x="a", y="b", not_a_thing=3)
    with pytest.raises(InvalidOptionError, match="Give either"):
        Plotter(df, show=False).plot("histogram", x="a", column="b")


def test_chart_specific_data_errors(p, df):
    with pytest.raises(DataError, match="regular grid"):
        p.plot("3d_wireframe", x="a", y="b", z="c")
    with pytest.raises(DataError, match="two full periods"):
        p.plot("seasonal_decomposition", x="date", y="a", period=60)
    with pytest.raises(DataError, match="infer"):
        p.plot("seasonal_decomposition", x="a", y="b")
    with pytest.raises(DataError, match="non-negative"):
        p.plot("pie", x="g", y="a")
    with pytest.raises(DataError, match="at least two numeric"):
        Plotter(df[["g", "h"]], show=False).plot("correlation")
    with pytest.raises(InvalidOptionError, match="only valid for matrix charts"):
        p.plot("scatter", x="a", y="b", data="correlation")


def test_data_argument_replaces_table(p, df):
    other = df.assign(a=df.a * 100)
    assert p.plot("histogram", x="a", data=other)


def test_legacy_size_tuple_still_means_figure_size(df):
    q = Plotter(df, size=(10, 4), show=False)
    assert q.defaults["figsize"] == (10, 4)
    ax = q.plot("scatter", x="a", y="b", size=(5, 3))
    assert tuple(ax.figure.get_size_inches()) == (5.0, 3.0)
    assert q.plot("scatter", x="a", y="b", size="c")                # size as a column
