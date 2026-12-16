import pytest
import seaborn as sns

from plotlark import ColumnNotFoundError, InvalidOptionError, Plotter, UnknownChartError
from plotlark.backends import SEABORN_FUNCTIONS

AXES = {
    "scatterplot": dict(x="a", y="b", hue="g"), "lineplot": dict(x="date", y="a"),
    "histplot": dict(x="a"), "kdeplot": dict(x="a"), "ecdfplot": dict(x="a"), "rugplot": dict(x="a"),
    "boxplot": dict(x="g", y="a"), "violinplot": dict(x="g", y="a"), "boxenplot": dict(x="g", y="a"),
    "stripplot": dict(x="g", y="a"), "swarmplot": dict(x="g", y="a"), "barplot": dict(x="g", y="a"),
    "countplot": dict(x="g"), "pointplot": dict(x="g", y="a"), "regplot": dict(x="a", y="b"),
    "residplot": dict(x="a", y="b"), "heatmap": dict(data="correlation"),
}
GRID = {
    "relplot": dict(x="a", y="b", kind="scatter"), "displot": dict(x="a"),
    "catplot": dict(x="g", y="a", kind="box"), "lmplot": dict(x="a", y="b"),
    "jointplot": dict(x="a", y="b"), "pairplot": dict(columns=["a", "b"]),
    "clustermap": dict(data="correlation"),
}


def test_every_spec_seaborn_function_is_available():
    spec_list = ["scatterplot", "lineplot", "relplot", "histplot", "kdeplot", "ecdfplot", "rugplot",
                 "boxplot", "violinplot", "boxenplot", "stripplot", "swarmplot", "barplot", "countplot",
                 "pointplot", "regplot", "residplot", "lmplot", "heatmap", "clustermap", "pairplot",
                 "jointplot", "catplot"]
    assert set(spec_list) <= set(SEABORN_FUNCTIONS) and set(AXES) | set(GRID) == set(SEABORN_FUNCTIONS)


@pytest.mark.parametrize("name", sorted(AXES))
def test_axes_level_returns_axes(df, name):
    ax = Plotter(df, show=False).seaborn(name, **AXES[name])
    assert hasattr(ax, "get_xlabel")


@pytest.mark.parametrize("name", sorted(GRID))
def test_figure_level_returns_seaborn_grids(df, name):
    g = Plotter(df, show=False).seaborn(name, **GRID[name])
    assert type(g).__name__ in {"FacetGrid", "JointGrid", "PairGrid", "ClusterGrid"}
    assert g.figure is not None if hasattr(g, "figure") else g.fig is not None


def test_native_results_match_seaborn_itself(df):
    import matplotlib.pyplot as plt
    ours = Plotter(df, show=False).seaborn("barplot", x="g", y="a")
    _, ax = plt.subplots()
    sns.barplot(data=df, x="g", y="a", ax=ax)
    assert [round(p.get_height(), 9) for p in ours.patches] == [round(p.get_height(), 9) for p in ax.patches]


def test_facets_from_unified_api(df):
    p = Plotter(df, show=False)
    g = p.plot("scatter", x="a", y="b", col="h")
    assert type(g).__name__ == "FacetGrid" and len(g.axes.flat) == 2
    assert type(p.plot("box", x="g", y="a", row="h")).__name__ == "FacetGrid"
    with pytest.raises(Exception):
        p.plot("scatter", x="a", y="b", col="h", backend="matplotlib")


def test_seaborn_errors(df):
    p = Plotter(df, show=False)
    with pytest.raises(UnknownChartError):
        p.seaborn("barplott", x="g", y="a")
    with pytest.raises(ColumnNotFoundError):
        p.seaborn("barplot", x="g", y="nope")
    with pytest.raises(InvalidOptionError):
        p.seaborn("barplot", x="g", y="a", bogus=1)
    with pytest.raises(InvalidOptionError, match="does not take data"):
        p.seaborn("barplot", x="g", y="a", data="correlation")
