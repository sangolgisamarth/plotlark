from .cleaning import STRATEGIES, clean_missing, remove_duplicates
from .dataframe import to_frame
from .loader import load
from .profiling import describe, duplicates, insights, missing_values, profile
from .types import kind_of

__all__ = ["STRATEGIES", "clean_missing", "remove_duplicates", "to_frame", "load",
           "describe", "duplicates", "insights", "missing_values", "profile", "kind_of"]
