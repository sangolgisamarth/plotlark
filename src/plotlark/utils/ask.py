import difflib
import re

from ..exceptions import ColumnNotFoundError, DataError

from pandas.api.types import is_datetime64_any_dtype as is_dt
from pandas.api.types import is_numeric_dtype as is_num

_AGG = [("mean", r"\b(average|avg|mean)\b"), ("sum", r"\b(total|sum)\b"),
        ("median", r"\bmedian\b"), ("max", r"\b(max|maximum|highest|largest)\b"),
        ("min", r"\b(min|minimum|lowest|smallest)\b"),
        ("count", r"\b(count|number of|how many)\b")]


def _find_columns(df, q):
    hits = []
    for c in df.columns:
        name = str(c).lower().replace("_", " ")
        forms = [re.escape(name) + r"(s|es)?"]
        if name.endswith("y"):
            forms.append(re.escape(name[:-1]) + "ies")
        m = re.search(r"\b(" + "|".join(forms) + r")\b", q)
        if m:
            hits.append((m.start(), c))
    if not hits:  # tolerate typos
        names = {str(c).lower().replace("_", " "): c for c in df.columns}
        for m in re.finditer(r"[a-z_]{3,}", q):
            close = difflib.get_close_matches(m.group(), names, n=1, cutoff=0.8)
            if close:
                hits.append((m.start(), names[close[0]]))
    seen, cols = set(), []
    for _, c in sorted(hits, key=lambda t: t[0]):
        if c not in seen:
            seen.add(c)
            cols.append(c)
    return cols


def ask(p, question, **options):
    df, q = p.df, question.lower()
    cols = _find_columns(df, q)
    if not cols and not re.search(r"heatmap|correlation|overview", q):
        raise ColumnNotFoundError("Could not match any column in your question. "
                         f"Available columns: {', '.join(map(str, df.columns))}")
    dts = [c for c in cols if is_dt(df[c])]
    nums = [c for c in cols if is_num(df[c]) and not is_dt(df[c])]
    cats = [c for c in cols if c not in nums and c not in dts]
    agg = next((a for a, pat in _AGG if re.search(pat, q)), "mean")
    top = re.search(r"top (\d+)", q)
    options.setdefault("title", question.strip().rstrip("?").capitalize())

    def done(kind, ax, why):
        p.explanation = f"{why} [{kind}]"
        return ax

    if re.search(r"heatmap|correlation matrix", q) or (
            "correlation" in q and not cols):
        return done("heatmap", p.heatmap(**options), "Correlation matrix of numeric columns")
    if re.search(r"\b(pie|share|proportion|percentage)\b", q) and cats:
        return done("pie", p.pie(cats[0], nums[0] if nums else None, **options),
                    f"Share of {cats[0]}")
    if len(nums) >= 2 and (re.search(r"relationship|correlat|versus|\bvs\b|against", q)
                           or not cats):
        return done("reg", p.reg(nums[0], nums[1], **options),
                    f"Relationship of {nums[1]} with {nums[0]}, with a fitted line")
    if (dts or re.search(r"over time|trend", q)) and nums:
        x = dts[0] if dts else cols[0]
        hue = {"hue": cats[0]} if cats else {}
        return done("line", p.line(x, nums[0], estimator=agg, errorbar=None, **hue, **options),
                    f"{agg} of {nums[0]} over {x}")
    if re.search(r"distribution|spread|histogram|how is", q) and (nums or cats):
        if nums:
            hue = {"hue": cats[0]} if cats else {}
            return done("hist", p.hist(nums[0], kde=True, **hue, **options),
                        f"Distribution of {nums[0]}")
        return done("count", p.count(cats[0], **options), f"Counts of {cats[0]}")
    if cats and nums:
        if "compare" in q or "differ" in q or "significan" in q:
            return done("compare", p.compare(cats[0], nums[0], **options),
                        f"{nums[0]} compared across {cats[0]} with a statistical test")
        extra = {}
        if len(cats) > 1:
            extra["hue"] = cats[1]
        if top:
            g = df.groupby(cats[0])[nums[0]].agg(agg).sort_values(ascending=False)
            extra["order"] = list(g.head(int(top.group(1))).index)
        return done("bar", p.bar(cats[0], nums[0], estimator=agg, errorbar=None,
                                 **extra, **options),
                    f"{agg} of {nums[0]} for each {cats[0]}")
    if cats:
        extra = {"hue": cats[1]} if len(cats) > 1 else {}
        return done("count", p.count(cats[0], **extra, **options), f"Counts of {cats[0]}")
    if not nums:
        raise DataError("Could not build a chart: your question matched only "
                        f"{', '.join(map(str, cols))}, which is not a numeric column. "
                        "Name a numeric column as well, e.g. 'average sales over date'.")
    return done("hist", p.hist(nums[0], kde=True, **options), f"Distribution of {nums[0]}")
