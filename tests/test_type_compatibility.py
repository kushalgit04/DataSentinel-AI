import pytest

from backend.tools.type_compatibility import (
    Compatibility,
    classify_type_change,
)


@pytest.mark.parametrize(
    "old_type,new_type,expected",
    [
        ("INTEGER", "INTEGER", Compatibility.UNCHANGED),
        ("INTEGER", "BIGINT", Compatibility.SAFE_WIDENING),
        ("SMALLINT", "INTEGER", Compatibility.SAFE_WIDENING),
        ("BIGINT", "INTEGER", Compatibility.RISKY_NARROWING),
        ("VARCHAR(20)", "VARCHAR(100)", Compatibility.SAFE_WIDENING),
        ("VARCHAR(100)", "VARCHAR(20)", Compatibility.RISKY_NARROWING),
        ("VARCHAR(20)", "TEXT", Compatibility.SAFE_WIDENING),
        ("TEXT", "VARCHAR(20)", Compatibility.RISKY_NARROWING),
        ("TEXT", "INTEGER", Compatibility.UNKNOWN),
        ("DATE", "BOOLEAN", Compatibility.UNKNOWN),
    ],
)
def test_classify_type_change(old_type, new_type, expected):
    assert classify_type_change(old_type, new_type) == expected


def test_type_aliases_are_normalized():
    assert (
        classify_type_change("INT4", "INT8")
        == Compatibility.SAFE_WIDENING
    )


def test_type_comparison_ignores_case_and_outer_spaces():
    assert (
        classify_type_change(" integer ", " BIGINT ")
        == Compatibility.SAFE_WIDENING
    )