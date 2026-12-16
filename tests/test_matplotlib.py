import numpy as np
import pytest

from plotlark import InvalidOptionError, Plotter, UnknownChartError
from plotlark.backends import MATPLOTLIB_FUNCTIONS

CALLS = {
    "plot": dict(x="date", y="a"), "scatter": dict(x="a", y="b"), "hist": dict(column="a"),
    "bar": dict(x="g", y="c"), "barh": dict(x="g", y="c"), "boxplot": dict(column="a"),
    "violinplot": dict(column="a"), "pie": dict(labels="g", values="c"), "step": dict(x="a", y="b"),
    "stem": dict(x="a", y="b"), "errorbar": dict(x="a", y="b", yerr="c"), "hexbin": dict(x="a", y="b"),
    "hist2d": dict(x="a", y="b"), "fill_between": dict(x="date", y="a"),
    "stackplot": dict(x="date", y=["a", "c"]), "contour": dict(x="gx", y="gy", z="gz"),
    "contourf": dict(x="gx", y="gy", z="gz"), "pcolormesh": dict(x="gx", y="gy", z="gz"),
    "quiver": dict(x="gx", y="gy", u="gu", v="gv"), "streamplot": dict(x="gx", y="gy", u="gu", v="gv"),
    "eventplot": dict(column="a"), "specgram": dict(column="a"),
    "scatter3D": dict(x="a", y="b", z="c"), "plot3D": dict(x="a", y="b", z="c"),
    "plot_trisurf": dict(x="gx", y="gy", z="gz"), "plot_surface": dict(x="gx", y="gy", z="gz"),
    "plot_wireframe": dict(x="gx", y="gy", z="gz"), "contour3D": dict(x="gx", y="gy", z="gz"),
}


def test_every_native_function_is_covered_by_a_test():
    assert set(CALLS) | {"imshow"} == set(MATPLOTLIB_FUNCTIONS)


@pytest.mark.parametrize("name", sorted(CALLS))
def test_native_calls_return_matplotlib_axes(df, name):
    p = Plotter(df, show=False)
    ax = p.matplotlib(name, **CALLS[name])
    assert hasattr(ax, "figure") and p.last is ax
    ax.figure.canvas.draw()


def test_imshow_and_native_customisation(df):
    p = Plotter(df, show=False)
    ax = p.matplotlib("imshow", data=np.arange(12.0).reshape(3, 4), cmap="magma")
    assert ax.images[0].get_cmap().name == "magma"
    ax = p.matplotlib("scatter", x="a", y="b", marker="x", s=99, color="red")   # native kwargs
    ax.set_title("mine")                                                          # native methods
    ax.annotate("note", (0, 0))
    assert ax.get_title() == "mine"
    sub = p.matplotlib("bar", x="g", y="c", ax=None)
    assert sub.get_xlim()[1] > 1


def test_native_errors(df):
    p = Plotter(df, show=False)
    with pytest.raises(UnknownChartError, match="Did you mean 'scatter'"):
        p.matplotlib("scater", x="a", y="b")
    with pytest.raises(InvalidOptionError, match="needs"):
        p.matplotlib("scatter", x="a")
    with pytest.raises(InvalidOptionError):
        p.matplotlib("scatter", x="a", y="b", bogus=1)
    from plotlark import ColumnNotFoundError
    with pytest.raises(ColumnNotFoundError):
        p.matplotlib("hist", column="nope")


def test_object_access_for_subplots_and_colorbars(df):
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2)
    p = Plotter(df, show=False)
    p.matplotlib("hist", column="a", ax=axes[0])
    p.matplotlib("scatter", x="a", y="b", ax=axes[1])
    assert len(axes[0].patches) and len(axes[1].collections)
