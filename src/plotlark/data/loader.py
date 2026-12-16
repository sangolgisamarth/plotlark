from pathlib import Path

import pandas as pd

from ..exceptions import DataLoadError, InvalidValueError, OptionalDependencyError


def load(path, max_bytes=None, **kwargs):
    """Read CSV/TSV/Excel/JSON/Parquet into a DataFrame. Everything stays on this machine.

    max_bytes: refuse files larger than this many bytes on disk (default: no limit). The check
    uses the file size before parsing; compressed formats (xlsx, parquet) can expand in memory.
    """
    p = Path(path)
    if not p.is_file():
        raise DataLoadError(f"File not found: {p}")
    if max_bytes is not None:
        if isinstance(max_bytes, bool) or not isinstance(max_bytes, (int, float)) or max_bytes <= 0:
            raise InvalidValueError(f"max_bytes must be a positive number, got {max_bytes!r}.")
        size = p.stat().st_size
        if size > max_bytes:
            raise DataLoadError(f"'{p.name}' is {size:,} bytes, above the limit of {int(max_bytes):,} "
                                "bytes (max_bytes). Raise the limit if you trust the file.")
    ext = p.suffix.lower()
    try:
        if ext in (".csv", ".txt"):
            return pd.read_csv(p, **kwargs)
        if ext == ".tsv":
            return pd.read_csv(p, sep="\t", **kwargs)
        if ext in (".xlsx", ".xls"):
            return pd.read_excel(p, **kwargs)
        if ext == ".json":
            return pd.read_json(p, **kwargs)
        if ext == ".parquet":
            return pd.read_parquet(p, **kwargs)
    except ImportError as e:
        raise OptionalDependencyError(
            f"Reading '{ext}' files needs an optional package ({e}). "
            "Install it with: pip install plotlark[excel]") from e
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError, ValueError) as e:
        raise DataLoadError(f"Could not read '{p.name}': {e}") from e
    raise DataLoadError(f"Unsupported file type '{ext}'. Supported: .csv .tsv .txt .xlsx .xls .json .parquet")
