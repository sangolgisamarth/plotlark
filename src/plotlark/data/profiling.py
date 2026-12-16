import numpy as np
import pandas as pd
from pandas.api.types import is_datetime64_any_dtype as _is_dt

from .columns import require_columns
from .types import kind_of


def profile(df):
    """One row per column: type, missing, unique values and basic statistics."""
    if len(df.columns) == 0:
        return pd.DataFrame(columns=["dtype", "kind", "missing", "missing_pct", "unique"])
    rows = []
    for c in df.columns:
        s = df[c]
        k = kind_of(s)
        r = {"column": c, "dtype": str(s.dtype), "kind": k, "missing": int(s.isna().sum()),
             "missing_pct": round(float(s.isna().mean() * 100), 2) if len(s) else 0.0,
             "unique": int(s.nunique())}
        if k in ("num", "date"):
            r.update(min=s.min(), max=s.max())
        if k == "num":
            r.update(mean=s.mean(), std=s.std())
        rows.append(r)
    return pd.DataFrame(rows).set_index("column")


def missing_values(df):
    """Missing count and percent per column, most missing first."""
    n = df.isna().sum()
    out = pd.DataFrame({"missing": n, "percent": (n / max(len(df), 1) * 100).round(2)})
    return out.sort_values("missing", ascending=False)


def duplicates(df, subset=None):
    """All rows that have a duplicate (including the first occurrence)."""
    require_columns(df, subset, "subset")
    return df[df.duplicated(subset=subset, keep=False)]


def describe(df):
    return df.describe(include="all")


def insights(df, max_items=15):
    """Plain-English findings about a DataFrame (offline rules, no model)."""
    out = [f"{len(df):,} rows x {df.shape[1]} columns."]
    miss = (df.isna().mean() * 100).sort_values(ascending=False)
    for c in miss[miss > 0].head(3).index:
        out.append(f"'{c}' has {miss[c]:.1f}% missing values.")
    dup = int(df.duplicated().sum())
    if dup:
        out.append(f"{dup} duplicate row(s) found.")
    num = df.select_dtypes("number")
    for c in num:
        s = num[c].dropna()
        if s.nunique() <= 1:
            out.append(f"'{c}' is constant and carries no information.")
            continue
        if len(s) < 8:
            continue
        q1, q3 = s.quantile([0.25, 0.75])
        iqr = q3 - q1
        if iqr > 0:
            k = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
            if k:
                out.append(f"'{c}' has {k} outlier(s) ({k / len(s):.1%}) by the IQR rule.")
        sk = s.skew()
        if abs(sk) > 1:
            side = "right" if sk > 0 else "left"
            out.append(f"'{c}' is strongly {side}-skewed (skew {sk:.1f}); "
                       "the median or a log scale may describe it better.")
    if num.shape[1] > 1:
        pm, sm = num.corr(), num.corr(method="spearman")
        pairs = []
        for i, a in enumerate(pm.columns):
            for b in pm.columns[i + 1:]:
                rp, rs = pm.loc[a, b], sm.loc[a, b]
                use, name = (rp, "r") if abs(rp) >= abs(rs) else (rs, "Spearman rho")
                if abs(use) >= 0.6:
                    pairs.append((a, b, use, name))
        for a, b, r, name in sorted(pairs, key=lambda t: -abs(t[2]))[:4]:
            kind = "positively" if r > 0 else "negatively"
            out.append(f"'{a}' and '{b}' are strongly {kind} correlated ({name} = {r:.2f}). "
                       "Correlation alone does not show cause.")
    for c in df.select_dtypes(exclude=["number", "datetime"]).columns:
        vc = df[c].value_counts(normalize=True)
        if len(vc) > 1 and vc.iloc[0] > 0.5:
            out.append(f"'{c}': '{vc.index[0]}' makes up {vc.iloc[0]:.0%} of rows.")
        if len(df) > 20 and df[c].nunique() == len(df):
            out.append(f"'{c}' is unique per row, so it is probably an ID.")
    dts = [c for c in df.columns if _is_dt(df[c])]
    if dts and num.shape[1]:
        t = df[dts[0]]
        days = (t - t.min()).dt.total_seconds() / 86400
        found = []
        for c in num:
            d = pd.concat([days, num[c]], axis=1).dropna()
            if len(d) > 8 and d.iloc[:, 1].std() > 0 and d.iloc[:, 0].std() > 0:
                r = np.corrcoef(d.iloc[:, 0], d.iloc[:, 1])[0, 1]
                slope = np.polyfit(d.iloc[:, 0], d.iloc[:, 1], 1)[0]
                mean = abs(d.iloc[:, 1].mean()) or 1
                change = slope * d.iloc[:, 0].max() / mean * 100
                if abs(r) >= 0.3:
                    found.append((abs(r), c, r, change))
        for _, c, r, change in sorted(found, reverse=True)[:2]:
            way = "upward" if r > 0 else "downward"
            out.append(f"'{c}' trends {way} over '{dts[0]}' "
                       f"(about {change:+.0f}% across the period, r = {r:.2f}).")
    return out[:max_items]
