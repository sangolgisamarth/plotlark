"""plotlark: local-first plotting on Matplotlib and Seaborn."""
from . import visualization as _visualization  # noqa: F401  (registers every chart)
from .config import ARG_NAMES, DEFAULTS
from .core.registry import REGISTRY, catalog
from .exceptions import (BackendError, ColumnNotFoundError, ColumnTypeError, DataError,
                         DataLoadError, EmptyDataError, ExportError, InvalidOptionError, InvalidValueError,
                         OptionalDependencyError, OverwriteError, PlotlarkError, UnknownChartError)
from .interactive import Dashboard, Model, pivot, time_table
from .plotter import Plotter, plot
from .themes import THEMES, available_themes

KINDS = tuple(REGISTRY)
__version__ = "0.6.0"
__all__ = ["Plotter", "plot", "Dashboard", "Model", "time_table", "pivot", "catalog", "THEMES",
           "available_themes", "KINDS", "PlotlarkError", "ColumnNotFoundError", "ColumnTypeError",
           "DataError", "EmptyDataError", "DataLoadError", "UnknownChartError", "InvalidOptionError", "InvalidValueError",
           "BackendError", "OptionalDependencyError", "ExportError", "OverwriteError"]
