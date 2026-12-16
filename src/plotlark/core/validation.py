import numbers

import pandas as pd

from ..data.types import kind_of
from ..exceptions import ColumnNotFoundError, ColumnTypeError, EmptyDataError
from ..utils.helpers import did_you_mean


def as_list(value):
    if value is None:
        return []
    return list(value) if isinstance(value, (list, tuple)) else [value]


def column_names(value, df):
    """Column names inside an argument (strings that are not literal values)."""
    # Integer labels count as columns only when the table has integer labels (frames built from
    # arrays or header-less files); otherwise an int is a literal value such as yerr=1.
    int_labels = any(isinstance(c, numbers.Integral) and not isinstance(c, bool) for c in df.columns)
    return [v for v in as_list(value)
            if isinstance(v, str) or (int_labels and isinstance(v, numbers.Integral)
                                      and not isinstance(v, bool))]


def check_columns(df, args, names):
    for arg in names:
        for col in column_names(args.get(arg), df):
            if col not in df.columns:
                avail = ", ".join(map(str, df.columns)) or "(no columns)"
                raise ColumnNotFoundError(
                    f"Column '{col}' (given as {arg}) not found.{did_you_mean(col, df.columns)} "
                    f"Available: {avail}")


def check_numeric(df, args, chart, numeric, datetime_ok=()):
    for arg in numeric:
        for col in column_names(args.get(arg), df):
            k = kind_of(df[col])
            if k == "num" or (k == "date" and arg in datetime_ok) or k == "bool":
                continue
            raise ColumnTypeError(
                f"Column '{col}' (given as {arg}) must be numeric for chart '{chart}', "
                f"but it holds {df[col].dtype} values.")


def check_not_empty(df, args, chart, names):
    if len(df) == 0:
        raise EmptyDataError(f"The dataset has no rows, so chart '{chart}' cannot be drawn.")
    for arg in names:
        for col in column_names(args.get(arg), df):
            if col in df.columns and df[col].isna().all():
                raise EmptyDataError(f"Column '{col}' (given as {arg}) has only missing values.")
