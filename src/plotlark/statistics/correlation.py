import pandas as pd

from ..data.columns import require_columns
from ..exceptions import DataError, InvalidOptionError

METHODS = ("pearson", "spearman", "kendall")


def correlation(df, method="pearson", columns=None):
    """Correlation matrix of numeric columns. Correlation does not show cause."""
    if method not in METHODS:
        raise InvalidOptionError(f"method must be one of: {', '.join(METHODS)}")
    require_columns(df, columns, "columns")
    d = df[list(columns)] if columns is not None else df
    num = d.select_dtypes("number")
    if num.shape[1] < 2:
        raise DataError("Correlation needs at least two numeric columns.")
    return num.corr(method=method)
