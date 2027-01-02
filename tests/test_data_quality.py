import pytest
from pydantic import ValidationError

from backend.schemas.data_quality import (
    DataQualityFinding,
    DataQualityIssueType,
    DataQualityReport,
    DataQualitySeverity,
)


def test_valid_data_quality_finding():
    finding = DataQualityFinding(
        issue_type=DataQualityIssueType.NULL_VALUES,
        severity=DataQualitySeverity.WARNING,
        column_name="email",
        affected_rows=15,
        affected_percentage=5.0,
        description="15 missing email values detected.",
        metrics={"null_count": 15},
    )

    assert finding.column_name == "email"
    assert finding.affected_rows == 15
    assert finding.affected_percentage == 5.0


def test_finding_generates_id():
    finding = DataQualityFinding(
        issue_type=DataQualityIssueType.DUPLICATE_ROWS,
        severity=DataQualitySeverity.HIGH,
        affected_rows=5,
        affected_percentage=2.5,
        description="Duplicate rows detected.",
    )

    assert finding.finding_id is not None


def test_invalid_issue_type_rejected():
    with pytest.raises(ValidationError):
        DataQualityFinding(
            issue_type="invalid_type",
            severity="warning",
            affected_rows=5,
            affected_percentage=2.5,
            description="Test finding.",
        )


def test_negative_affected_rows_rejected():
    with pytest.raises(ValidationError):
        DataQualityFinding(
            issue_type=DataQualityIssueType.NULL_VALUES,
            severity=DataQualitySeverity.WARNING,
            affected_rows=-1,
            affected_percentage=5.0,
            description="Invalid finding.",
        )


def test_percentage_above_100_rejected():
    with pytest.raises(ValidationError):
        DataQualityFinding(
            issue_type=DataQualityIssueType.NULL_VALUES,
            severity=DataQualitySeverity.WARNING,
            affected_rows=5,
            affected_percentage=105,
            description="Invalid finding.",
        )


def test_extra_finding_fields_rejected():
    with pytest.raises(ValidationError):
        DataQualityFinding(
            issue_type=DataQualityIssueType.OUTLIER,
            severity=DataQualitySeverity.WARNING,
            affected_rows=1,
            affected_percentage=1.0,
            description="Outlier detected.",
            unexpected_field="invalid",
        )


def test_valid_data_quality_report():
    report = DataQualityReport(
        dataset_name="customers.csv",
        row_count=100,
        column_count=5,
        quality_score=95.0,
    )

    assert report.dataset_name == "customers.csv"
    assert report.row_count == 100
    assert report.column_count == 5
    assert report.quality_score == 95.0
    assert report.findings == []


def test_quality_score_above_100_rejected():
    with pytest.raises(ValidationError):
        DataQualityReport(
            dataset_name="customers.csv",
            row_count=100,
            column_count=5,
            quality_score=105,
        )


def test_negative_row_count_rejected():
    with pytest.raises(ValidationError):
        DataQualityReport(
            dataset_name="customers.csv",
            row_count=-10,
            column_count=5,
            quality_score=90,
        )


def test_report_generates_id():
    report = DataQualityReport(
        dataset_name="customers.csv",
        row_count=100,
        column_count=5,
        quality_score=90,
    )

    assert report.report_id is not None