import pandas as pd
import pytest

from backend.tools.data_quality import (
    detect_null_values,
    detect_duplicate_rows,
    calculate_quality_score,
    generate_data_quality_report,
)
from backend.schemas.data_quality import (
    DataQualityIssueType,
    DataQualitySeverity,
    DataQualityFinding,
)


def test_detect_null_values():
    df = pd.DataFrame({
        "name": ["A", None, "C", None, "E"],
    })

    findings = detect_null_values(df)

    assert len(findings) == 1
    assert findings[0].issue_type == DataQualityIssueType.NULL_VALUES
    assert findings[0].column_name == "name"
    assert findings[0].affected_rows == 2
    assert findings[0].affected_percentage == 40.0
    assert findings[0].severity == DataQualitySeverity.HIGH


def test_no_null_values():
    df = pd.DataFrame({
        "name": ["A", "B", "C"],
    })

    assert detect_null_values(df) == []


def test_warning_severity_for_null_values():
    df = pd.DataFrame({
        "name": [None] + ["A"] * 19,
    })

    findings = detect_null_values(df)

    assert findings[0].severity == DataQualitySeverity.WARNING
    assert findings[0].affected_percentage == 5.0


def test_info_severity_for_null_values():
    df = pd.DataFrame({
        "name": [None] + ["A"] * 99,
    })

    findings = detect_null_values(df)

    assert findings[0].severity == DataQualitySeverity.INFO


def test_detect_nulls_in_multiple_columns():
    df = pd.DataFrame({
        "name": [None, "B", None],
        "email": ["a@gmail.com", None, None],
    })

    findings = detect_null_values(df)

    assert len(findings) == 2


def test_empty_dataframe_returns_no_null_findings():
    df = pd.DataFrame(columns=["name", "age"])

    assert detect_null_values(df) == []


def test_detect_duplicate_rows():
    df = pd.DataFrame({
        "id": [1, 2, 2, 3],
        "name": ["A", "B", "B", "C"],
    })

    findings = detect_duplicate_rows(df)

    assert len(findings) == 1
    assert findings[0].issue_type == DataQualityIssueType.DUPLICATE_ROWS
    assert findings[0].affected_rows == 1
    assert findings[0].affected_percentage == 25.0
    assert findings[0].severity == DataQualitySeverity.HIGH


def test_no_duplicate_rows():
    df = pd.DataFrame({
        "id": [1, 2, 3],
    })

    assert detect_duplicate_rows(df) == []


def test_empty_dataframe_returns_no_duplicate_findings():
    df = pd.DataFrame(columns=["id", "name"])

    assert detect_duplicate_rows(df) == []


def test_invalid_threshold_rejected():
    df = pd.DataFrame({"age": [20, None]})

    with pytest.raises(ValueError):
        detect_null_values(df, warning_threshold=110)


def test_warning_threshold_cannot_exceed_high_threshold():
    df = pd.DataFrame({"age": [20, None]})

    with pytest.raises(ValueError):
        detect_null_values(
            df,
            warning_threshold=30,
            high_threshold=20,
        )


def test_non_dataframe_input_rejected():
    with pytest.raises(TypeError):
        detect_null_values([1, 2, 3])

from backend.tools.data_quality import detect_outliers


def test_detects_numeric_outlier():
    df = pd.DataFrame({
        "amount": [100, 120, 110, 130, 115, 125, 120, 5000],
    })

    findings = detect_outliers(df)

    assert len(findings) == 1

    finding = findings[0]

    assert finding.issue_type == DataQualityIssueType.OUTLIER
    assert finding.column_name == "amount"
    assert finding.affected_rows == 1
    assert finding.severity == DataQualitySeverity.WARNING


def test_no_outliers_detected():
    df = pd.DataFrame({
        "age": [20, 22, 23, 24, 25, 26, 27, 28],
    })

    assert detect_outliers(df) == []


def test_non_numeric_columns_are_ignored():
    df = pd.DataFrame({
        "city": ["Delhi", "Mumbai", "Pune", "Chennai"],
    })

    assert detect_outliers(df) == []


def test_multiple_numeric_columns():
    df = pd.DataFrame({
        "amount": [100, 120, 110, 130, 115, 125, 120, 5000],
        "temperature": [20, 21, 22, 21, 20, 22, 21, 100],
    })

    findings = detect_outliers(df)

    assert len(findings) == 2


def test_skips_column_with_insufficient_values():
    df = pd.DataFrame({
        "amount": [10, 20, 1000],
    })

    assert detect_outliers(df) == []


def test_rejects_invalid_iqr_multiplier():
    df = pd.DataFrame({
        "amount": [10, 20, 30, 40],
    })

    with pytest.raises(ValueError):
        detect_outliers(df, iqr_multiplier=0)


def test_rejects_negative_iqr_multiplier():
    df = pd.DataFrame({
        "amount": [10, 20, 30, 40],
    })

    with pytest.raises(ValueError):
        detect_outliers(df, iqr_multiplier=-1)


def test_does_not_modify_original_dataframe():
    df = pd.DataFrame({
        "amount": [100, 120, 110, 130, 115, 125, 120, 5000],
    })

    original = df.copy(deep=True)

    detect_outliers(df)

    pd.testing.assert_frame_equal(df, original)

from backend.tools.data_quality import detect_distribution_shift


def test_detects_distribution_shift():
    baseline = pd.DataFrame({
        "amount": list(range(100))
    })

    current = pd.DataFrame({
        "amount": list(range(100, 200))
    })

    findings = detect_distribution_shift(baseline, current)

    assert len(findings) == 1

    finding = findings[0]

    assert finding.issue_type == DataQualityIssueType.DISTRIBUTION_SHIFT
    assert finding.column_name == "amount"
    assert finding.severity == DataQualitySeverity.HIGH
    assert finding.metrics["psi"] >= 0.25


def test_no_distribution_shift():
    baseline = pd.DataFrame({
        "amount": list(range(100))
    })

    current = baseline.copy()

    findings = detect_distribution_shift(baseline, current)

    assert findings == []


def test_detects_shift_in_multiple_columns():
    baseline = pd.DataFrame({
        "amount": list(range(100)),
        "age": list(range(100)),
    })

    current = pd.DataFrame({
        "amount": list(range(100, 200)),
        "age": list(range(100, 200)),
    })

    findings = detect_distribution_shift(baseline, current)

    assert len(findings) == 2


def test_ignores_non_numeric_columns():
    baseline = pd.DataFrame({
        "city": ["Delhi", "Mumbai"] * 50,
    })

    current = pd.DataFrame({
        "city": ["Pune", "Chennai"] * 50,
    })

    assert detect_distribution_shift(baseline, current) == []


def test_skips_small_datasets():
    baseline = pd.DataFrame({
        "amount": [10, 20, 30, 40],
    })

    current = pd.DataFrame({
        "amount": [100, 200, 300, 400],
    })

    assert detect_distribution_shift(baseline, current) == []


def test_ignores_columns_missing_from_current_dataset():
    baseline = pd.DataFrame({
        "amount": list(range(100)),
    })

    current = pd.DataFrame({
        "age": list(range(100)),
    })

    assert detect_distribution_shift(baseline, current) == []


def test_invalid_bin_count_rejected():
    baseline = pd.DataFrame({"amount": list(range(100))})

    with pytest.raises(ValueError):
        detect_distribution_shift(baseline, baseline, bins=1)


def test_invalid_psi_thresholds_rejected():
    baseline = pd.DataFrame({"amount": list(range(100))})

    with pytest.raises(ValueError):
        detect_distribution_shift(
            baseline,
            baseline,
            warning_threshold=0.30,
            high_threshold=0.20,
        )


def test_does_not_modify_original_dataframes():
    baseline = pd.DataFrame({"amount": list(range(100))})
    current = pd.DataFrame({"amount": list(range(100, 200))})

    baseline_original = baseline.copy(deep=True)
    current_original = current.copy(deep=True)

    detect_distribution_shift(baseline, current)

    pd.testing.assert_frame_equal(baseline, baseline_original)
    pd.testing.assert_frame_equal(current, current_original)

def test_quality_score_with_no_findings():
    assert calculate_quality_score([]) == 100.0


def test_quality_score_with_high_severity_finding():
    finding = DataQualityFinding(
        issue_type=DataQualityIssueType.NULL_VALUES,
        severity=DataQualitySeverity.HIGH,
        column_name="email",
        affected_rows=50,
        affected_percentage=50.0,
        description="Many missing email values.",
    )

    score = calculate_quality_score([finding])

    assert score == 85.0


def test_quality_score_never_goes_below_zero():
    findings = [
        DataQualityFinding(
            issue_type=DataQualityIssueType.NULL_VALUES,
            severity=DataQualitySeverity.CRITICAL,
            column_name="email",
            affected_rows=100,
            affected_percentage=100.0,
            description="All email values are missing.",
        )
        for _ in range(3)
    ]

    assert calculate_quality_score(findings) == 0.0


def test_generate_data_quality_report():
    df = pd.DataFrame({
        "id": [1, 2, 3],
        "age": [20, None, 30],
    })

    findings = detect_null_values(df)

    report = generate_data_quality_report(
        df=df,
        dataset_name="customers.csv",
        findings=findings,
    )

    assert report.dataset_name == "customers.csv"
    assert report.row_count == 3
    assert report.column_count == 2
    assert len(report.findings) == 1
    assert 0 <= report.quality_score <= 100


def test_empty_dataset_gets_zero_quality_score():
    df = pd.DataFrame(columns=["id", "age"])

    report = generate_data_quality_report(
        df=df,
        dataset_name="empty.csv",
        findings=[],
    )

    assert report.quality_score == 0.0


def test_report_rejects_invalid_findings():
    df = pd.DataFrame({"id": [1, 2, 3]})

    with pytest.raises(TypeError):
        generate_data_quality_report(
            df=df,
            dataset_name="customers.csv",
            findings=["invalid finding"],
        )


def test_report_rejects_empty_dataset_name():
    df = pd.DataFrame({"id": [1, 2, 3]})

    with pytest.raises(ValueError):
        generate_data_quality_report(
            df=df,
            dataset_name=" ",
            findings=[],
        )