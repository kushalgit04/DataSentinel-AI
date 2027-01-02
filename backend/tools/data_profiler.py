import pandas as pd


def profile_dataset(df: pd.DataFrame) -> dict:
    """
    Generate a basic statistical profile of a Pandas DataFrame.

    This function does not modify the original DataFrame.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame")

    if not df.columns.is_unique:
        raise ValueError("DataFrame column names must be unique")

    row_count = len(df)
    column_count = len(df.columns)

    column_profiles = []

    for column_name in df.columns:
        series = df[column_name]

        null_count = int(series.isna().sum())

        null_percentage = (
            (null_count / row_count) * 100
            if row_count > 0
            else 0.0
        )

        profile = {
            "column_name": str(column_name),
            "data_type": str(series.dtype),
            "null_count": null_count,
            "null_percentage": round(null_percentage, 2),
            "unique_count": int(series.nunique(dropna=True)),
        }

        # Calculate statistics only for numeric columns.
        if pd.api.types.is_numeric_dtype(series):
            if series.count() > 0:
                profile["numeric_statistics"] = {
                    "mean": float(series.mean()),
                    "median": float(series.median()),
                    "std": (
                        float(series.std())
                        if series.count() > 1
                        else None
                    ),
                    "min": float(series.min()),
                    "max": float(series.max()),
                }
            else:
                profile["numeric_statistics"] = None

        column_profiles.append(profile)

    return {
        "row_count": row_count,
        "column_count": column_count,
        "duplicate_rows": int(df.duplicated().sum()),
        "columns": column_profiles,
    }