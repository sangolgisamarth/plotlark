import pytest

from plotlark import InvalidOptionError, Plotter, available_themes
from plotlark.themes import resolve_palette

SPEC_THEMES = ["default", "whitegrid", "darkgrid", "dark", "ticks", "minimal", "midnight"]


def test_all_spec_themes_exist():
    assert set(SPEC_THEMES) <= set(available_themes())


@pytest.mark.parametrize("theme", SPEC_THEMES)
def test_each_theme_draws(df, theme):
    ax = Plotter(df, theme=theme, show=False).plot("scatter", x="a", y="b", title="t")
    assert ax.get_title() == "t"


def test_midnight_is_dark_and_does_not_leak(df):
    import matplotlib as mpl
    before = mpl.rcParams["axes.facecolor"]
    ax = Plotter(df, theme="midnight", show=False).plot("scatter", x="a", y="b")
    assert ax.get_facecolor()[:3] != (1.0, 1.0, 1.0)
    assert mpl.rcParams["axes.facecolor"] == before                    # style restored


def test_styling_options(df):
    p = Plotter(df, show=False)
    ax = p.plot("line", x="date", y="a", palette="viridis", title="T", xlabel="X", ylabel="Y",
                grid=False, xlim=(0, 1), rotate_x=30, axes_background="#eeeeee",
                figure_background="#ffffff", font_family="DejaVu Sans", figsize=(4, 3), marker="o",
                linestyle="--", alpha=0.5)
    assert (ax.get_title(), ax.get_xlabel(), ax.get_ylabel()) == ("T", "X", "Y")
    assert ax.get_xlim() == (0, 1) and tuple(ax.figure.get_size_inches()) == (4.0, 3.0)
    assert ax.get_facecolor()[:3] == pytest.approx((238 / 255,) * 3, abs=0.01)


def test_palette_registry_and_errors(df):
    assert resolve_palette("okabe_ito")[0] == "#0072B2"
    assert Plotter(df, show=False).plot("scatter", x="a", y="b", hue="g", palette="okabe_ito")
    with pytest.raises(InvalidOptionError, match="palette"):
        resolve_palette(3.5)


def test_legend_controls(df):
    p = Plotter(df, show=False)
    assert p.plot("scatter", x="a", y="b", hue="g", legend=False).get_legend() is None
    assert p.plot("scatter", x="a", y="b", hue="g", legend_loc="upper left").get_legend() is not None
