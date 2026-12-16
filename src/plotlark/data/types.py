from pandas.api.types import is_bool_dtype, is_datetime64_any_dtype, is_numeric_dtype


def kind_of(series):
    """'date', 'num', 'bool' or 'cat'."""
    if is_datetime64_any_dtype(series):
        return "date"
    if is_bool_dtype(series):
        return "bool"
    if is_numeric_dtype(series):
        return "num"
    return "cat"
