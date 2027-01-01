import pytest

from backend.schemas.schema import (
    ColumnDefinition,
    DriftSeverity,
    DriftType,
    TableSchema,
)
from backend.tools.schema_drift import compare_schemas


def make_schema(columns, table_name="customers"):
    return TableSchema(
        table_name=table_name,
        columns=[
            ColumnDefinition(**column)
            for column in columns
        ],
    )


def test_no_schema_drift():
    old = make_schema([
        {"name": "id", "data_type": "INTEGER"},
        {"name": "name", "data_type": "VARCHAR", "nullable": True},
    ])

    new = make_schema([
        {"name": "id", "data_type": "INTEGER"},
        {"name": "name", "data_type": "VARCHAR", "nullable": True},
    ])

    result = compare_schemas(old, new)

    assert result.has_drift is False
    assert result.findings == []


def test_detect_added_column():
    old = make_schema([
        {"name": "id", "data_type": "INTEGER"},
    ])

    new = make_schema([
        {"name": "id", "data_type": "INTEGER"},
        {"name": "email", "data_type": "VARCHAR"},
    ])

    result = compare_schemas(old, new)

    assert result.has_drift is True
    assert len(result.findings) == 1
    assert result.findings[0].change_type == DriftType.COLUMN_ADDED
    assert result.findings[0].column_name == "email"
    assert result.findings[0].severity == DriftSeverity.INFO


def test_detect_removed_column():
    old = make_schema([
        {"name": "id", "data_type": "INTEGER"},
        {"name": "email", "data_type": "VARCHAR"},
    ])

    new = make_schema([
        {"name": "id", "data_type": "INTEGER"},
    ])

    result = compare_schemas(old, new)

    assert result.findings[0].change_type == DriftType.COLUMN_REMOVED
    assert result.findings[0].column_name == "email"
    assert result.findings[0].severity == DriftSeverity.HIGH


def test_detect_data_type_change():
    old = make_schema([
        {"name": "id", "data_type": "INTEGER"},
    ])

    new = make_schema([
        {"name": "id", "data_type": "BIGINT"},
    ])

    result = compare_schemas(old, new)

    finding = result.findings[0]

    assert finding.change_type == DriftType.DATA_TYPE_CHANGED
    assert finding.old_value == "INTEGER"
    assert finding.new_value == "BIGINT"
    assert finding.severity == DriftSeverity.WARNING
    assert result.findings[0].compatibility == "safe_widening"


def test_detect_nullable_to_not_nullable():
    old = make_schema([
        {"name": "email", "data_type": "VARCHAR", "nullable": True},
    ])

    new = make_schema([
        {"name": "email", "data_type": "VARCHAR", "nullable": False},
    ])

    result = compare_schemas(old, new)

    finding = result.findings[0]

    assert finding.change_type == DriftType.NULLABILITY_CHANGED
    assert finding.severity == DriftSeverity.HIGH


def test_detect_not_nullable_to_nullable():
    old = make_schema([
        {"name": "email", "data_type": "VARCHAR", "nullable": False},
    ])

    new = make_schema([
        {"name": "email", "data_type": "VARCHAR", "nullable": True},
    ])

    result = compare_schemas(old, new)

    finding = result.findings[0]

    assert finding.change_type == DriftType.NULLABILITY_CHANGED
    assert finding.severity == DriftSeverity.INFO


def test_added_required_column_is_high_severity():
    old = make_schema([
        {"name": "id", "data_type": "INTEGER"},
    ])

    new = make_schema([
        {"name": "id", "data_type": "INTEGER"},
        {"name": "email", "data_type": "VARCHAR", "nullable": False},
    ])

    result = compare_schemas(old, new)

    finding = result.findings[0]

    assert finding.change_type == DriftType.COLUMN_ADDED
    assert finding.severity == DriftSeverity.HIGH


def test_different_table_names_rejected():
    old = make_schema([
        {"name": "id", "data_type": "INTEGER"},
    ], table_name="customers")

    new = make_schema([
        {"name": "id", "data_type": "INTEGER"},
    ], table_name="orders")

    with pytest.raises(ValueError):
        compare_schemas(old, new)


def test_duplicate_column_names_rejected():
    with pytest.raises(ValueError, match="unique"):
        make_schema([
            {"name": "id", "data_type": "INTEGER"},
            {"name": "id", "data_type": "BIGINT"},
        ])