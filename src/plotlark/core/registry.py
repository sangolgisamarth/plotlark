"""The chart registry: the single source of truth for what is supported and how well."""
from dataclasses import dataclass, field

import pandas as pd

from ..exceptions import UnknownChartError
from ..utils.helpers import did_you_mean

STATUSES = ("planned", "implemented", "tested", "experimental")


@dataclass
class ChartSpec:
    name: str
    family: str
    summary: str
    backends: tuple                       # backends that have a draw function
    draw: dict = field(default_factory=dict)
    args: tuple = ("x", "y")              # data arguments this chart accepts
    required: tuple = ()                  # all of these must be given
    required_any: tuple = ()              # at least one must be given
    numeric: tuple = ()                   # arguments that must be numeric columns
    datetime_ok: tuple = ()               # numeric arguments that may also be dates
    params: dict = field(default_factory=dict)      # chart-specific parameters and defaults
    arg_map: dict = field(default_factory=dict)     # e.g. {"column": "x"}
    aliases: tuple = ()
    status: str = "tested"
    example: dict = field(default_factory=dict)     # used by the automated tests
    projection: str = None                # "3d" for 3D axes
    figure_level: bool = False            # returns a Seaborn grid / own figure
    own_figure: bool = False              # draw() makes its own Figure
    facet: tuple = None                   # (figure-level function name, kind) when col/row given
    matrix_data: bool = False             # data= is a matrix, not a replacement table
    grid_input: bool = False              # needs a complete x/y grid
    needs_data: bool = True
    note: str = ""


REGISTRY = {}
_ALIASES = {}


def register(spec):
    if spec.status not in STATUSES:
        raise ValueError(f"bad status {spec.status}")
    REGISTRY[spec.name] = spec
    for a in spec.aliases:
        _ALIASES[a] = spec.name
    return spec


def resolve(name):
    if not isinstance(name, str):
        raise UnknownChartError(f"Chart name must be text, got {type(name).__name__}.")
    key = name.strip().lower()
    key = _ALIASES.get(key, key)
    if key not in REGISTRY:
        every = list(REGISTRY) + list(_ALIASES)
        raise UnknownChartError(f"Unknown chart '{name}'.{did_you_mean(key, every)} "
                                f"Use Plotter.charts() to list all charts.")
    return REGISTRY[key]


def all_names():
    return list(REGISTRY) + list(_ALIASES)


def catalog(status=None, family=None):
    """A table of every chart: family, backends, status and a one-line summary."""
    rows = [{"chart": s.name, "family": s.family, "backends": ", ".join(s.backends),
             "status": s.status, "aliases": ", ".join(s.aliases), "summary": s.summary}
            for s in REGISTRY.values()
            if (status is None or s.status == status) and (family is None or s.family == family)]
    return pd.DataFrame(rows)


def markdown_catalog():
    lines = ["# Chart catalog", "",
             "Generated from the chart registry (`plotlark --catalog-md`). "
             "A chart is listed as **tested** only when automated tests cover it.", ""]
    df = catalog()
    for fam, g in df.groupby("family", sort=False):
        lines += [f"## {fam.title()}", "", "| Chart | Aliases | Backends | Status | Purpose |",
                  "| --- | --- | --- | --- | --- |"]
        for _, r in g.iterrows():
            lines.append(f"| `{r.chart}` | {', '.join('`'+a.strip()+'`' for a in r.aliases.split(',') if a.strip())} "
                         f"| {r.backends} | {r.status} | {r.summary} |")
        lines.append("")
    return "\n".join(lines)


def add(name, family, summary, seaborn=None, matplotlib=None, **kw):
    """Register a chart. seaborn=/matplotlib= are the draw functions for each backend."""
    draw = {}
    if seaborn:
        draw["seaborn"] = seaborn
    if matplotlib:
        draw["matplotlib"] = matplotlib
    return register(ChartSpec(name=name, family=family, summary=summary,
                              backends=tuple(draw), draw=draw, **kw))


def add(name, family, summary, seaborn=None, matplotlib=None, **kw):
    """Register a chart. seaborn=/matplotlib= are the draw functions for each backend."""
    draw = {}
    if seaborn:
        draw["seaborn"] = seaborn
    if matplotlib:
        draw["matplotlib"] = matplotlib
    return register(ChartSpec(name=name, family=family, summary=summary,
                              backends=tuple(draw), draw=draw, **kw))


if __name__ == "__main__":
    import plotlark  # noqa: F401  (loads every chart module)
    print(markdown_catalog())
