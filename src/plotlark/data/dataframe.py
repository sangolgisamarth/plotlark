import numpy as np
import pandas as pd

from ..exceptions import DataError


def _check_unique(df):
    dup = df.columns[df.columns.duplicated()].unique()
    if len(dup):
        raise DataError(f"Duplicate column name(s): {', '.join(map(str, dup))}. "
                        "Rename them first, e.g. df.columns = [...] or df.loc[:, ~df.columns.duplicated()].")
    return df


def to_frame(obj):
    """DataFrame, Series, NumPy array, dict or list of records -> DataFrame (never modifies the input)."""
    if obj is None:
        return pd.DataFrame()
    if isinstance(obj, pd.DataFrame):
        return _check_unique(obj)
    if isinstance(obj, pd.Series):
        return obj.to_frame(obj.name if obj.name is not None else "value")
    if isinstance(obj, np.ndarray):
        if obj.ndim == 1:
            return pd.DataFrame({"value": obj})
        if obj.ndim == 2:
            return pd.DataFrame(obj, columns=[f"col_{i}" for i in range(obj.shape[1])])
        raise DataError(f"Arrays with {obj.ndim} dimensions cannot be a table. "
                        "Pass 2D/3D arrays to charts such as imshow with data=array.")
    if isinstance(obj, (dict, list)):
        try:
            return _check_unique(pd.DataFrame(obj))
        except Exception as e:
            raise DataError(f"Could not build a table from the {type(obj).__name__}: {e}") from e
    raise DataError(f"Unsupported data type {type(obj).__name__}. Use a DataFrame, array, dict, "
                    "list of records, or a file path with Plotter.from_file().")
