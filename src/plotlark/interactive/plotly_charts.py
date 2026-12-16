import seaborn as sns

from ..exceptions import InvalidOptionError, OptionalDependencyError

_DARK = ("midnight", "dark", "darkgrid")


def interactive(p, kind, x=None, y=None, **options):
    """Same one-line style, but returns an interactive Plotly figure."""
    try:
        import plotly.express as px
    except ImportError:
        raise OptionalDependencyError(
            "Interactive charts need Plotly: pip install plotlark[interactive]") from None
    from ..core.validation import check_columns
    from ..core.registry import resolve
    kind = {"histogram": "hist"}.get(kind, kind)
    use_cdn = bool(options.pop("cdn", False))        # opt-in: pinned, integrity-checked CDN copy
    o = {k: options.pop(k, v) for k, v in p.defaults.items()}
    check_columns(p.df, {"x": x, "y": y, **{k: options.get(k) for k in ("hue", "col", "row", "size")}},
                  ["x", "y", "hue", "col", "row", "size"])
    df = p.df
    kw = {}
    for src, dst in (("hue", "color"), ("col", "facet_col"), ("row", "facet_row"),
                     ("size", "size")):
        if src in options:
            kw[dst] = options.pop(src)
    if o["color"]:
        kw["color_discrete_sequence"] = [o["color"]]
    else:
        n = df[kw["color"]].nunique() if "color" in kw else 8
        kw["color_discrete_sequence"] = sns.color_palette(o["palette"], max(n, 2)).as_hex()
    kw.update(options)
    kw["title"] = o["title"]
    base = {"scatter": px.scatter, "line": px.line, "box": px.box, "violin": px.violin,
            "strip": px.strip, "ecdf": px.ecdf, "area": px.area}
    if kind in base:
        fig = base[kind](df.sort_values(x) if kind in ("line", "area") else df, x=x, y=y, **kw)
    elif kind in ("hist", "kde", "count"):
        fig = px.histogram(df, x=x, y=y, **kw,
                           **({"marginal": "rug"} if kind == "kde" else {}))
    elif kind == "bar":
        by = [x] + ([kw["color"]] if "color" in kw else [])
        fig = px.bar(df.groupby(by, as_index=False)[y].mean(), x=x, y=y, barmode="group", **kw)
    elif kind in ("pie", "donut"):
        kw.pop("color", None)
        data = df[x].value_counts().reset_index() if y is None else df.groupby(x, as_index=False)[y].sum()
        fig = px.pie(data, names=x, values=data.columns[1],
                     hole=0.4 if kind == "donut" else 0, **kw)
    elif kind == "heatmap":
        fig = px.imshow(df.corr(numeric_only=True), text_auto=".2f", zmin=-1, zmax=1,
                        color_continuous_scale="RdBu_r", title=o["title"])
    else:
        raise InvalidOptionError(f"No interactive version of '{kind}'. Try: scatter, line, bar, "
                         "hist, kde, count, box, violin, strip, ecdf, area, pie, donut, heatmap")
    fig.update_layout(template="plotly_dark" if o["theme"] in _DARK else "plotly_white",
                      width=int(o["figsize"][0] * 100), height=int(o["figsize"][1] * 100),
                      showlegend=bool(o["legend"]))
    if o["xlabel"]:
        fig.update_xaxes(title_text=o["xlabel"])
    if o["ylabel"]:
        fig.update_yaxes(title_text=o["ylabel"])
    if o["logx"]:
        fig.update_xaxes(type="log")
    if o["logy"]:
        fig.update_yaxes(type="log")
    if o["save"]:
        if str(o["save"]).endswith(".html"):
            _write_html(fig, str(o["save"]), use_cdn)
        else:
            raise InvalidOptionError("Interactive charts save to .html (PNG needs the kaleido package).")
    if o["show"]:
        fig.show()
    p.last = fig
    return fig


def _write_html(fig, path, use_cdn):
    """Embed Plotly (offline, default). cdn=True writes a pinned CDN tag with an SRI hash."""
    if not use_cdn:
        fig.write_html(path, include_plotlyjs=True)
        return
    import warnings
    from ._cdn import cdn_script_tag
    warnings.warn("cdn=True: this file loads Plotly from cdn.plot.ly (pinned version, "
                  "integrity-checked), so opening it needs an internet connection.", stacklevel=4)
    text = fig.to_html(include_plotlyjs=False, full_html=True)
    if "<head>" not in text:
        raise InvalidOptionError("Could not place the Plotly script tag in the generated HTML.")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.replace("<head>", "<head>" + cdn_script_tag(), 1))
