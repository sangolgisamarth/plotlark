import seaborn as sns

OKABE_ITO = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#56B4E9",
             "#CC79A7", "#F0E442", "#000000"]


def n_colors(palette, n):
    """n colours from a palette name or list."""
    return sns.color_palette(palette, n)
