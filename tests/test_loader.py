import json

import numpy as np
import pandas as pd
import pytest

from plotlark import DataLoadError, OptionalDependencyError, Plotter
from plotlark.data import clean_missing, remove_duplicates, to_frame


def test_csv_tsv_json_and_missing_file(tmp_path):
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    df.to_csv(tmp_path / "d.csv", index=False)
    df.to_csv(tmp_path / "d.tsv", index=False, sep="\t")
    df.to_json(tmp_path / "d.json")
    for name in ("d.csv", "d.tsv", "d.json"):
        assert len(Plotter.from_file(tmp_path / name).df) == 3
    with pytest.raises(DataLoadError, match="not found"):
        Plotter.from_file(tmp_path / "nope.csv")
    (tmp_path / "x.docx").write_text("hi")
    with pytest.raises(DataLoadError, match="Unsupported file type"):
        Plotter.from_file(tmp_path / "x.docx")
    (tmp_path / "empty.csv").write_text("")
    with pytest.raises(DataLoadError):
        Plotter.from_file(tmp_path / "empty.csv")


def test_excel_roundtrip_or_clear_error(tmp_path):
    df = pd.DataFrame({"a": [1, 2], "b": [3.5, 4.5]})
    try:
        import openpyxl  # noqa: F401
    except ImportError:
        (tmp_path / "e.xlsx").write_bytes(b"x")
        with pytest.raises(OptionalDependencyError):
            Plotter.from_file(tmp_path / "e.xlsx")
        return
    df.to_excel(tmp_path / "e.xlsx", index=False)
    assert Plotter.from_file(tmp_path / "e.xlsx").df.equals(df)


def test_malformed_file_is_a_clean_error(tmp_path):
    (tmp_path / "bad.json").write_text("{not json")
    with pytest.raises(DataLoadError):
        Plotter.from_file(tmp_path / "bad.json")


def test_input_types():
    assert to_frame(np.zeros((3, 2))).shape == (3, 2)
    assert to_frame({"a": [1, 2]}).shape == (2, 1)
    assert to_frame(pd.Series([1, 2], name="s")).columns.tolist() == ["s"]
    assert Plotter(np.arange(6).reshape(3, 2)).df.shape == (3, 2)
    with pytest.raises(Exception, match="Unsupported data type"):
        to_frame(42)


def test_cleaning_never_changes_the_original():
    df = pd.DataFrame({"a": [1.0, np.nan, 3.0, 3.0], "b": ["x", None, "y", "y"]})
    before = df.copy()
    p = Plotter(df)
    assert p.clean_missing("median").df["a"].tolist() == [1.0, 3.0, 3.0, 3.0]
    assert p.clean_missing("drop").df.shape[0] == 3
    assert p.clean_missing("mode").df["b"].tolist() == ["x", "y", "y", "y"]
    assert p.remove_duplicates().df.shape[0] == 3
    assert df.equals(before) and p.df.equals(before)               # original untouched
    q = p.clean_missing("zero", inplace=True)
    assert q is p and p.df["a"].isna().sum() == 0                   # only when asked
    with pytest.raises(Exception, match="Unknown strategy"):
        clean_missing(df, "magic")


def test_profile_missing_duplicates_describe():
    df = pd.DataFrame({"a": [1.0, np.nan, 3.0, 3.0], "b": ["x", "y", "y", "y"]})
    p = Plotter(df)
    prof = p.profile()
    assert prof.loc["a", "missing"] == 1 and prof.loc["b", "unique"] == 2
    assert p.missing_values().loc["a", "percent"] == 25.0
    assert len(p.duplicates()) == 2
    assert "unique" in p.describe().index
