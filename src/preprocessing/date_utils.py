import pandas as pd


def normalize_datetime(value):
    """
    Convert a date/datetime value to a timezone-aware UTC datetime.

    Naive datetime values are assumed to be UTC.
    Invalid or missing values return None.
    """
    if value is None:
        return None

    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        return None

    try:
        parsed = pd.to_datetime(value, errors="coerce", utc=True)

        if pd.isna(parsed):
            return None

        return parsed.to_pydatetime()

    except (TypeError, ValueError, OverflowError):
        return None
