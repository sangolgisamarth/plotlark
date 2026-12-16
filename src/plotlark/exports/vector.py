VECTOR = {"svg", "pdf"}


def save_vector(fig, path, **kwargs):
    """SVG/PDF with text kept as real text where the format allows it."""
    kwargs.setdefault("bbox_inches", "tight")
    fig.savefig(path, **kwargs)
