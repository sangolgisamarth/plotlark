from ..exceptions import InvalidOptionError
from ..utils.colors import OKABE_ITO

PALETTES = {"okabe_ito": OKABE_ITO,
            "midnight": ["#89b4fa", "#f38ba8", "#a6e3a1", "#fab387", "#cba6f7", "#94e2d5"]}


def resolve_palette(palette):
    """Return a palette usable by Seaborn: a name or a list of colours."""
    if isinstance(palette, str) and palette in PALETTES:
        return PALETTES[palette]
    if palette is not None and not isinstance(palette, (str, list, tuple, dict)):
        raise InvalidOptionError(f"palette must be a name or a list of colours, got {type(palette).__name__}.")
    return palette
