import os
from pathlib import Path

from ..exceptions import ExportError, OverwriteError
from .vector import VECTOR, save_vector

RASTER = {"png", "jpg", "jpeg", "tiff", "tif"}


def save_figure(fig, path, dpi=100, overwrite=False, transparent=False, **kwargs):
    """Save a figure as PNG, JPG, SVG, PDF or TIFF. Never overwrites unless overwrite=True."""
    p = Path(path)
    ext = p.suffix.lower().lstrip(".")
    if ext not in RASTER | VECTOR:
        raise ExportError(f"Unsupported export format '.{ext}'. "
                          f"Use one of: {', '.join(sorted(RASTER | VECTOR))}")
    if p.exists() and not overwrite:
        raise OverwriteError(f"'{p}' already exists. Pass overwrite=True to replace it.")
    if not p.parent.exists():
        raise ExportError(f"Folder '{p.parent}' does not exist.")
    kwargs.setdefault("bbox_inches", "tight")
    if ext in VECTOR:
        save_vector(fig, os.fspath(p), transparent=transparent, **kwargs)
    else:
        fig.savefig(os.fspath(p), dpi=dpi, transparent=transparent, **kwargs)
    return p
