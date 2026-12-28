from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class IncidentCategory(str, Enum):
    SCHEMA_DRIFT = "schema_drift"
    DATA_QUALITY = "data_quality"
    PIPELINE_FAILURE = "pipeline_failure"


class IncidentSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentStatus(str, Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"


class IncidentCreate(BaseModel):
    """Validated input received when a user reports an incident."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=5, max_length=200)
    description: str = Field(min_length=10, max_length=5000)
    category: IncidentCategory
    severity: IncidentSeverity = IncidentSeverity.MEDIUM


class IncidentRecord(IncidentCreate):
    """Incident stored and managed by DataSentinel."""

    incident_id: UUID = Field(default_factory=uuid4)
    status: IncidentStatus = IncidentStatus.OPEN
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )