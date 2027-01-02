import pandas as pd
import pytest

from backend.tools.data_profiler import profile_dataset


def test_profile_dataset_counts_rows_and_columns():
    df = pd.DataFrame({
        "id": [1, 2, 3],
        "age": [20, 25, 30],
    })

    result = profile_dataset(df)

    assert result["row_count"] == 3
    assert result["column_count"] == 2


def test_detects_null_values():
    df = pd.DataFrame({
        "age": [20, None, 30, None],
    })

    result = profile_dataset(df)

    age_profile = result["columns"][0]

    assert age_profile["null_count"] == 2
    assert age_profile["null_percentage"] == 50.0


def test_counts_unique_values():
    df = pd.DataFrame({
        "city": ["Delhi", "Mumbai", "Delhi", "Pune"],
    })

    result = profile_dataset(df)

    assert result["columns"][0]["unique_count"] == 3


def test_detects_duplicate_rows():
    df = pd.DataFrame({
        "id": [1, 2, 2, 3],
        "name": ["A", "B", "B", "C"],
    })

    result = profile_dataset(df)

    assert result["duplicate_rows"] == 1


def test_calculates_numeric_statistics():
    df = pd.DataFrame({
        "age": [10, 20, 30],
    })

    result = profile_dataset(df)

    stats = result["columns"][0]["numeric_statistics"]

    assert stats["mean"] == 20.0
    assert stats["median"] == 20.0
    assert stats["min"] == 10.0
    assert stats["max"] == 30.0


def test_empty_dataframe():
    df = pd.DataFrame()

    result = profile_dataset(df)

    assert result["row_count"] == 0
    assert result["column_count"] == 0
    assert result["duplicate_rows"] == 0


def test_empty_rows_with_columns():
    df = pd.DataFrame(columns=["id", "age"])

    result = profile_dataset(df)

    assert result["row_count"] == 0
    assert result["column_count"] == 2
    assert result["columns"][0]["null_percentage"] == 0.0


def test_rejects_non_dataframe_input():
    with pytest.raises(TypeError):
        profile_dataset([1, 2, 3])


def test_rejects_duplicate_column_names():
    df = pd.DataFrame(
        [[1, 2]],
        columns=["age", "age"],
    )

    with pytest.raises(ValueError):
        profile_dataset(df)