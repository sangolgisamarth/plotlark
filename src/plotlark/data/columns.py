from numbers import Integral

from ..exceptions import ColumnNotFoundError
from ..utils.helpers import did_you_mean


def labels_in(value):
    """Column labels inside an argument: a label, or a list/tuple/Index of labels."""
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)) or hasattr(value, "tolist") and not isinstance(value, str):
        return list(value)
    return [value]


def require_columns(df, value, what="column"):
    """Raise ColumnNotFoundError (with a suggestion) for any label that is not a column."""
    for c in labels_in(value):
        if c not in df.columns:
            avail = ", ".join(map(str, df.columns)) or "(no columns)"
            raise ColumnNotFoundError(f"Column '{c}' ({what}) not found.{did_you_mean(c, df.columns)} "
                                      f"Available: {avail}")
