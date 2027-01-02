from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class DataQualityIssueType(str, Enum):
    NULL_VALUES = "null_values"
    DUPLICATE_ROWS = "duplicate_rows"
    OUTLIER = "outlier"
    DISTRIBUTION_SHIFT = "distribution_shift"


class DataQualitySeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    HIGH = "high"
    CRITICAL = "critical"


class DataQualityFinding(BaseModel):
    """Represents one detected data-quality issue."""

    model_config = ConfigDict(extra="forbid")

    finding_id: UUID = Field(default_factory=uuid4)

    issue_type: DataQualityIssueType
    severity: DataQualitySeverity

    column_name: str | None = None

    affected_rows: int = Field(ge=0)
    affected_percentage: float = Field(ge=0, le=100)

    description: str = Field(min_length=1, max_length=2000)

    metrics: dict[str, str | int | float | bool | None] = Field(
        default_factory=dict
    )

    evidence_ids: list[UUID] = Field(default_factory=list)


class DataQualityReport(BaseModel):
    """Complete data-quality analysis report for a dataset."""

    model_config = ConfigDict(extra="forbid")

    report_id: UUID = Field(default_factory=uuid4)

    dataset_name: str = Field(min_length=1, max_length=200)

    row_count: int = Field(ge=0)
    column_count: int = Field(ge=0)

    findings: list[DataQualityFinding] = Field(default_factory=list)

    quality_score: float = Field(ge=0, le=100)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )