from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class EvidenceType(str, Enum):
    LOG = "log"
    SCHEMA = "schema"
    DATA_PROFILE = "data_profile"
    DEPENDENCY = "dependency"
    RUNBOOK = "runbook"
    HISTORICAL_INCIDENT = "historical_incident"


class EvidenceItem(BaseModel):
    """A piece of information used during incident investigation."""

    model_config = ConfigDict(extra="forbid")

    evidence_id: UUID = Field(default_factory=uuid4)
    incident_id: UUID | None = None

    evidence_type: EvidenceType
    title: str = Field(min_length=3, max_length=200)
    content: str = Field(min_length=1, max_length=20000)

    source: str = Field(min_length=1, max_length=500)
    observed_at: datetime | None = None

    metadata: dict[str, str | int | float | bool | None] = Field(
        default_factory=dict
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )