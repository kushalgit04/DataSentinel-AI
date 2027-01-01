from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


class DriftType(str, Enum):
    COLUMN_ADDED = "column_added"
    COLUMN_REMOVED = "column_removed"
    DATA_TYPE_CHANGED = "data_type_changed"
    NULLABILITY_CHANGED = "nullability_changed"


class DriftSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    HIGH = "high"


class ColumnDefinition(BaseModel):
    """Describes one column in a database table."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    data_type: str = Field(min_length=1)
    nullable: bool = True


class TableSchema(BaseModel):
    """Represents a snapshot of a database table's schema."""

    model_config = ConfigDict(extra="forbid")

    table_name: str = Field(min_length=1)
    columns: list[ColumnDefinition] = Field(min_length=1)
    evidence_id: UUID = Field(default_factory=uuid4)

    @model_validator(mode="after")
    def validate_unique_column_names(self):
        names = [column.name for column in self.columns]

        if len(names) != len(set(names)):
            raise ValueError("Column names must be unique")

        return self


class SchemaDriftFinding(BaseModel):
    """One detected schema change."""

    model_config = ConfigDict(extra="forbid")

    finding_id: UUID = Field(default_factory=uuid4)
    change_type: DriftType
    severity: DriftSeverity

    column_name: str
    old_value: str | None = None
    new_value: str | None = None

    description: str
    evidence_ids: list[UUID] = Field(min_length=1)
    compatibility: str | None = None


class SchemaComparisonResult(BaseModel):
    """Complete result of comparing two schema snapshots."""

    table_name: str
    has_drift: bool
    findings: list[SchemaDriftFinding] = Field(default_factory=list)