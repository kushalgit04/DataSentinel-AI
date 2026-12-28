import pytest
from pydantic import ValidationError

from backend.schemas.incident import (
    IncidentCreate,
    IncidentRecord,
    IncidentCategory,
    IncidentSeverity,
    IncidentStatus,
)

from backend.schemas.evidence import EvidenceItem, EvidenceType


def test_valid_incident_creation():
    incident = IncidentCreate(
        title="Customer ETL pipeline failed",
        description="The pipeline failed after a schema change.",
        category=IncidentCategory.SCHEMA_DRIFT,
        severity=IncidentSeverity.HIGH,
    )

    assert incident.category == IncidentCategory.SCHEMA_DRIFT
    assert incident.severity == IncidentSeverity.HIGH


def test_invalid_incident_category():
    with pytest.raises(ValidationError):
        IncidentCreate(
            title="Customer ETL pipeline failed",
            description="The pipeline failed after a schema change.",
            category="unknown_category",
        )


def test_unexpected_incident_field():
    with pytest.raises(ValidationError):
        IncidentCreate(
            title="Customer ETL pipeline failed",
            description="The pipeline failed after a schema change.",
            category="schema_drift",
            unknown_field="unexpected",
        )


def test_incident_record_generates_id():
    incident = IncidentRecord(
        title="Customer ETL pipeline failed",
        description="The pipeline failed after a schema change.",
        category="schema_drift",
    )

    assert incident.incident_id is not None
    assert incident.status == IncidentStatus.OPEN
    assert incident.created_at is not None


def test_valid_evidence_creation():
    evidence = EvidenceItem(
        evidence_type=EvidenceType.LOG,
        title="ETL execution log",
        content="Column customer_id was not found.",
        source="pipeline/customer_etl.log",
    )

    assert evidence.evidence_id is not None
    assert evidence.evidence_type == EvidenceType.LOG


def test_empty_evidence_content_rejected():
    with pytest.raises(ValidationError):
        EvidenceItem(
            evidence_type="log",
            title="ETL execution log",
            content="",
            source="pipeline/customer_etl.log",
        )