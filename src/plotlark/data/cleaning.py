import pandas as pd

from ..exceptions import InvalidOptionError
from ..utils.helpers import did_you_mean
from .columns import require_columns
from .types import kind_of

STRATEGIES = ("drop", "mean", "median", "mode", "ffill", "bfill", "zero")


def clean_missing(df, strategy="drop", columns=None):
    """Return a NEW DataFrame with missing values handled. The input is never modified."""
    if strategy not in STRATEGIES:
        raise InvalidOptionError(f"Unknown strategy '{strategy}'.{did_you_mean(strategy, STRATEGIES)} "
                                 f"Choose from: {', '.join(STRATEGIES)}")
    require_columns(df, columns)
    out = df.copy()
    cols = list(columns) if columns is not None else list(out.columns)
    if strategy == "drop":
        return out.dropna(subset=cols)
    for c in cols:
        if not out[c].isna().any():
            continue
        numeric = kind_of(out[c]) == "num"
        if strategy in ("mean", "median", "zero") and not numeric:
            continue
        if strategy == "mean":
            out[c] = out[c].fillna(out[c].mean())
        elif strategy == "median":
            out[c] = out[c].fillna(out[c].median())
        elif strategy == "zero":
            out[c] = out[c].fillna(0)
        elif strategy == "mode":
            m = out[c].mode()
            if len(m):
                out[c] = out[c].fillna(m.iloc[0])
        elif strategy == "ffill":
            out[c] = out[c].ffill()
        elif strategy == "bfill":
            out[c] = out[c].bfill()
    return out


def remove_duplicates(df, subset=None, keep="first"):
    """Return a NEW DataFrame without duplicate rows."""
    require_columns(df, subset, "subset")
    return df.drop_duplicates(subset=subset, keep=keep).reset_index(drop=True)
