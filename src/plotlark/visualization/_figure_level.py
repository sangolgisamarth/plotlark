"""Seaborn figure-level charts (grids) and facet routing for axes-level charts."""
import seaborn as sns


def figure_level(ctx, func, arg_names=("x", "y", "hue"), defaults=None, fixed=None, aspect=True):
    w, h = ctx.st["figsize"]
    d = {"height": h * 0.8}
    if aspect:
        d["aspect"] = w / h
    d.update(defaults or {})
    return ctx.sns_call(func, arg_names, defaults=d, fixed=fixed, axes_level=False)


def facet_draw(ctx):
    func_name, kind = ctx.spec.facet
    func = getattr(sns, func_name)
    defaults = {}
    if "estimator" in ctx.p and ctx.spec.name in ("bar",):
        defaults["estimator"] = ctx.p["estimator"]
    fixed = {"kind": kind} if kind else None
    return figure_level(ctx, func, tuple(a for a in ctx.spec.args if a in ("x", "y", "hue", "size", "style")),
                        defaults=defaults, fixed=fixed)
