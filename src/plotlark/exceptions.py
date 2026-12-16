"""Plotlark exceptions. Each also inherits a standard type so old code keeps working."""


class PlotlarkError(Exception):
    """Base class for all plotlark errors."""


class ColumnNotFoundError(PlotlarkError, ValueError):
    """A requested column is not in the dataset."""


class ColumnTypeError(PlotlarkError, ValueError):
    """A column has the wrong type for the chart (for example text where numbers are needed)."""


class DataError(PlotlarkError, ValueError):
    """The data cannot be plotted as requested (wrong shape, incomplete grid, too short...)."""


class EmptyDataError(DataError):
    """The dataset, or a required column, has no usable values."""


class DataLoadError(PlotlarkError, ValueError):
    """A file could not be found, read or parsed."""


class UnknownChartError(PlotlarkError, ValueError):
    """The chart name is not in the registry."""


class InvalidOptionError(PlotlarkError, TypeError):
    """An option or argument is not valid for this chart or backend."""


class InvalidValueError(PlotlarkError, ValueError):
    """An option has an unsupported value (unknown aggregation, format, theme, frequency...)."""


class BackendError(PlotlarkError, ValueError):
    """The chart is not available on the requested backend."""


class OptionalDependencyError(PlotlarkError, ImportError):
    """An optional package is needed for this feature."""


class ExportError(PlotlarkError, ValueError):
    """The export format or options are not valid."""


class OverwriteError(PlotlarkError, FileExistsError):
    """The target file exists and overwrite was not requested."""
