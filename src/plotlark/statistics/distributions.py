import numpy as np
import pandas as pd
import seaborn as sns

from ..core.validation import check_columns, check_numeric
from ..exceptions import DataError, OptionalDependencyError
from ..exports.image import save_figure
from ..utils.formatting import fmt_p


def _scipy():
    try:
        from scipy import stats
        return stats
    except ImportError as e:
        raise OptionalDependencyError("Statistical tests need SciPy: pip install plotlark[scientific]") from e


def run_test(groups):
    """Choose and run a sensible test. Returns a dict that names the method."""
    stats = _scipy()
    k = len(groups)
    normal = all(len(g) >= 8 and (len(g) > 5000 or stats.shapiro(g)[1] > 0.05) for g in groups)
    if k == 2:
        a, b = groups
        if normal:
            res, name = stats.ttest_ind(a, b, equal_var=False), "Welch t-test"
        else:
            res, name = stats.mannwhitneyu(a, b), "Mann-Whitney U"
        pooled = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
        effect = (a.mean() - b.mean()) / pooled if pooled else float("nan")
        return {"test": name, "statistic": float(res.statistic), "p": float(res.pvalue),
                "effect_size": float(effect), "effect_name": "Cohen's d", "groups": k}
    if normal:
        res, name = stats.f_oneway(*groups), "ANOVA"
    else:
        res, name = stats.kruskal(*groups), "Kruskal-Wallis"
    return {"test": name, "statistic": float(res.statistic), "p": float(res.pvalue), "groups": k}


def compare(p, cat, num, **options):
    """Box plot plus an automatically chosen significance test (result in p.stats)."""
    a = {"x": cat, "y": num}
    check_columns(p.df, a, ["x", "y"])
    check_numeric(p.df, a, "compare", ["y"])
    save = options.pop("save", p.defaults["save"])
    show = options.pop("show", p.defaults["show"])
    overwrite = options.pop("overwrite", p.defaults["overwrite"])
    d = p.df[[cat, num]].dropna()
    groups = [pd.Series(g[num].to_numpy(float)) for _, g in d.groupby(cat) if len(g) > 1]
    if len(groups) < 2:
        raise DataError(f"Need at least 2 groups with 2+ values in '{cat}'.")
    res = run_test(groups)
    res["significant"] = res["p"] < 0.05
    ax = p.plot("box", cat, num, save=None, show=False, **options)
    dots = "white" if p.defaults["theme"] in ("midnight", "dark") else "black"
    sns.stripplot(data=d, x=cat, y=num, ax=ax, color=dots, alpha=0.35, size=3,
                  order=[t.get_text() for t in ax.get_xticklabels()] or None)
    verdict = "significant difference" if res["significant"] else "no significant difference"
    ax.set_title(f"{options.get('title') or num + ' by ' + cat}\n"
                 f"{res['test']}: {fmt_p(res['p'])} ({verdict} at 0.05)")
    p.stats = res
    if save:
        save_figure(ax.figure, save, dpi=p.defaults["dpi"], overwrite=overwrite)
    if show:
        from ..core.engine import export_and_show
        export_and_show(ax.figure, {"save": None, "show": True})
    p.last = ax
    return ax
