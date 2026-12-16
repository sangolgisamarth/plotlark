"""Optional add-ons: interactive Plotly charts and self-contained HTML dashboards.

These need the optional 'plotly' package for offline HTML files. Everything else in
plotlark works without it.
"""
from .bi import Dashboard, Model, pivot, time_table

__all__ = ["Dashboard", "Model", "pivot", "time_table"]
