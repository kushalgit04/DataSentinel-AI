from enum import Enum
import re


class Compatibility(str, Enum):
    UNCHANGED = "unchanged"
    SAFE_WIDENING = "safe_widening"
    RISKY_NARROWING = "risky_narrowing"
    INCOMPATIBLE = "incompatible"
    UNKNOWN = "unknown"


# PostgreSQL integer types ordered from smallest to largest.
INTEGER_RANK = {
    "SMALLINT": 1,
    "INT2": 1,
    "INTEGER": 2,
    "INT": 2,
    "INT4": 2,
    "BIGINT": 3,
    "INT8": 3,
}


def normalize_type(data_type: str) -> str:
    """Normalize common PostgreSQL type aliases and formatting."""
    return re.sub(r"\s+", " ", data_type.strip().upper())


def varchar_length(data_type: str) -> int | None:
    """Return VARCHAR length, or None if it is not a VARCHAR type."""
    match = re.fullmatch(r"VARCHAR\s*\(\s*(\d+)\s*\)", data_type)
    return int(match.group(1)) if match else None


def classify_type_change(old_type: str, new_type: str) -> Compatibility:
    """
    Classify a PostgreSQL column type change.

    SAFE_WIDENING is a heuristic, not a guarantee that every existing
    value or downstream consumer will remain compatible.
    """
    old_type = normalize_type(old_type)
    new_type = normalize_type(new_type)

    if old_type == new_type:
        return Compatibility.UNCHANGED

    old_rank = INTEGER_RANK.get(old_type)
    new_rank = INTEGER_RANK.get(new_type)

    if old_rank is not None and new_rank is not None:
        if new_rank > old_rank:
            return Compatibility.SAFE_WIDENING
        if new_rank < old_rank:
            return Compatibility.RISKY_NARROWING

    old_length = varchar_length(old_type)
    new_length = varchar_length(new_type)

    if old_length is not None and new_length is not None:
        if new_length > old_length:
            return Compatibility.SAFE_WIDENING
        if new_length < old_length:
            return Compatibility.RISKY_NARROWING

    if old_type.startswith("VARCHAR(") and new_type == "TEXT":
        return Compatibility.SAFE_WIDENING

    if old_type == "TEXT" and new_type.startswith("VARCHAR("):
        return Compatibility.RISKY_NARROWING

    return Compatibility.UNKNOWN
