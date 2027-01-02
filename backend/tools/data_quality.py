import pandas as pd
import math
import numpy as np

from backend.schemas.data_quality import (
    DataQualityFinding,
    DataQualityIssueType,
    DataQualitySeverity,
    DataQualityReport,
)


def _get_severity(
    percentage: float,
    warning_threshold: float,
    high_threshold: float,
) -> DataQualitySeverity:
    """Determine severity using configurable percentage thresholds."""

    if percentage >= high_threshold:
        return DataQualitySeverity.HIGH

    if percentage >= warning_threshold:
        return DataQualitySeverity.WARNING

    return DataQualitySeverity.INFO


def detect_null_values(
    df: pd.DataFrame,
    warning_threshold: float = 5.0,
    high_threshold: float = 20.0,
) -> list[DataQualityFinding]:
    """Detect missing values in individual DataFrame columns."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame")

    if not df.columns.is_unique:
        raise ValueError("DataFrame column names must be unique")

    if not 0 <= warning_threshold <= 100:
        raise ValueError("warning_threshold must be between 0 and 100")

    if not 0 <= high_threshold <= 100:
        raise ValueError("high_threshold must be between 0 and 100")

    if warning_threshold > high_threshold:
        raise ValueError(
            "warning_threshold cannot exceed high_threshold"
        )

    findings = []
    row_count = len(df)

    if row_count == 0:
        return findings

    for column_name in df.columns:
        null_count = int(df[column_name].isna().sum())

        if null_count == 0:
            continue

        null_percentage = (null_count / row_count) * 100

        severity = _get_severity(
            null_percentage,
            warning_threshold,
            high_threshold,
        )

        findings.append(
            DataQualityFinding(
                issue_type=DataQualityIssueType.NULL_VALUES,
                severity=severity,
                column_name=str(column_name),
                affected_rows=null_count,
                affected_percentage=round(null_percentage, 2),
                description=(
                    f"Column '{column_name}' contains "
                    f"{null_count} missing values "
                    f"({null_percentage:.2f}% of rows)."
                ),
                metrics={
                    "null_count": null_count,
                    "null_percentage": round(null_percentage, 2),
                    "total_rows": row_count,
                },
            )
        )

    return findings


def detect_duplicate_rows(
    df: pd.DataFrame,
    warning_threshold: float = 5.0,
    high_threshold: float = 20.0,
) -> list[DataQualityFinding]:
    """Detect duplicate rows in a DataFrame."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame")

    if not df.columns.is_unique:
        raise ValueError("DataFrame column names must be unique")

    if not 0 <= warning_threshold <= 100:
        raise ValueError("warning_threshold must be between 0 and 100")

    if not 0 <= high_threshold <= 100:
        raise ValueError("high_threshold must be between 0 and 100")

    if warning_threshold > high_threshold:
        raise ValueError(
            "warning_threshold cannot exceed high_threshold"
        )

    row_count = len(df)

    if row_count == 0:
        return []

    duplicate_count = int(df.duplicated().sum())

    if duplicate_count == 0:
        return []

    duplicate_percentage = (duplicate_count / row_count) * 100

    severity = _get_severity(
        duplicate_percentage,
        warning_threshold,
        high_threshold,
    )

    finding = DataQualityFinding(
        issue_type=DataQualityIssueType.DUPLICATE_ROWS,
        severity=severity,
        affected_rows=duplicate_count,
        affected_percentage=round(duplicate_percentage, 2),
        description=(
            f"Detected {duplicate_count} duplicate rows "
            f"({duplicate_percentage:.2f}% of rows)."
        ),
        metrics={
            "duplicate_count": duplicate_count,
            "duplicate_percentage": round(duplicate_percentage, 2),
            "total_rows": row_count,
        },
    )

    return [finding]

def detect_outliers(
    df: pd.DataFrame,
    iqr_multiplier: float = 1.5,
    warning_threshold: float = 5.0,
    high_threshold: float = 20.0,
) -> list[DataQualityFinding]:
    """
    Detect numerical outliers using the Interquartile Range method.

    Outliers are flagged, not removed or modified.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame")

    if not df.columns.is_unique:
        raise ValueError("DataFrame column names must be unique")

    if not math.isfinite(iqr_multiplier) or iqr_multiplier <= 0:
        raise ValueError("iqr_multiplier must be a positive finite number")

    if not 0 <= warning_threshold <= 100:
        raise ValueError("warning_threshold must be between 0 and 100")

    if not 0 <= high_threshold <= 100:
        raise ValueError("high_threshold must be between 0 and 100")

    if warning_threshold > high_threshold:
        raise ValueError(
            "warning_threshold cannot exceed high_threshold"
        )

    findings = []
    row_count = len(df)

    if row_count == 0:
        return findings

    for column_name in df.columns:
        series = df[column_name]

        # Ignore non-numeric columns and boolean columns.
        if not pd.api.types.is_numeric_dtype(series):
            continue

        if pd.api.types.is_bool_dtype(series):
            continue

        # Ignore missing and non-finite values for IQR calculations.
        values = series.dropna()
        values = values[np.isfinite(values)]

        if len(values) < 4:
            continue

        q1 = float(values.quantile(0.25))
        q3 = float(values.quantile(0.75))

        iqr = q3 - q1

        # A zero IQR provides no useful outlier range.
        if iqr == 0:
            continue

        lower_bound = q1 - (iqr_multiplier * iqr)
        upper_bound = q3 + (iqr_multiplier * iqr)

        outlier_mask = (
            (values < lower_bound) | (values > upper_bound)
        )

        outlier_count = int(outlier_mask.sum())

        if outlier_count == 0:
            continue

        outlier_percentage = (outlier_count / row_count) * 100

        severity = _get_severity(
            outlier_percentage,
            warning_threshold,
            high_threshold,
        )

        findings.append(
            DataQualityFinding(
                issue_type=DataQualityIssueType.OUTLIER,
                severity=severity,
                column_name=str(column_name),
                affected_rows=outlier_count,
                affected_percentage=round(outlier_percentage, 2),
                description=(
                    f"Column '{column_name}' contains {outlier_count} "
                    f"potential outliers outside the IQR boundaries "
                    f"({lower_bound:.2f}, {upper_bound:.2f})."
                ),
                metrics={
                    "outlier_count": outlier_count,
                    "q1": q1,
                    "q3": q3,
                    "iqr": iqr,
                    "lower_bound": lower_bound,
                    "upper_bound": upper_bound,
                    "iqr_multiplier": iqr_multiplier,
                },
            )
        )

    return findings

def detect_distribution_shift(
    baseline_df: pd.DataFrame,
    current_df: pd.DataFrame,
    bins: int = 10,
    warning_threshold: float = 0.10,
    high_threshold: float = 0.25,
    min_samples: int = 20,
) -> list[DataQualityFinding]:
    """
    Detect numeric distribution shifts using Population Stability Index.

    Baseline quantile bins are used for both datasets.
    The original DataFrames are never modified.
    """

    if not isinstance(baseline_df, pd.DataFrame):
        raise TypeError("baseline_df must be a Pandas DataFrame")

    if not isinstance(current_df, pd.DataFrame):
        raise TypeError("current_df must be a Pandas DataFrame")

    if not baseline_df.columns.is_unique:
        raise ValueError("Baseline column names must be unique")

    if not current_df.columns.is_unique:
        raise ValueError("Current column names must be unique")

    if not isinstance(bins, int) or isinstance(bins, bool) or bins < 2:
        raise ValueError("bins must be an integer of at least 2")

    if (
        not math.isfinite(warning_threshold)
        or not math.isfinite(high_threshold)
        or warning_threshold < 0
        or high_threshold <= warning_threshold
    ):
        raise ValueError("Invalid PSI severity thresholds")

    if not isinstance(min_samples, int) or isinstance(min_samples, bool) or min_samples < 1:
        raise ValueError("min_samples must be a positive integer")

    findings = []

    # Only compare columns present in both datasets.
    common_columns = sorted(
        set(baseline_df.columns) & set(current_df.columns)
    )

    for column_name in common_columns:

        baseline_series = baseline_df[column_name]
        current_series = current_df[column_name]

        # Only compare numeric columns.
        if not pd.api.types.is_numeric_dtype(baseline_series):
            continue

        if not pd.api.types.is_numeric_dtype(current_series):
            continue

        if (
            pd.api.types.is_bool_dtype(baseline_series)
            or pd.api.types.is_bool_dtype(current_series)
        ):
            continue

        baseline_values = baseline_series.dropna().to_numpy(dtype=float)
        current_values = current_series.dropna().to_numpy(dtype=float)

        baseline_values = baseline_values[np.isfinite(baseline_values)]
        current_values = current_values[np.isfinite(current_values)]

        # Require enough usable observations in both datasets.
        if (
            len(baseline_values) < min_samples
            or len(current_values) < min_samples
        ):
            continue

        # Build bin boundaries using the baseline distribution.
        quantiles = np.linspace(0, 1, bins + 1)[1:-1]

        internal_edges = np.unique(
            np.quantile(baseline_values, quantiles)
        )

        # Infinite outer boundaries include all current observations.
        edges = np.concatenate((
            [-np.inf],
            internal_edges,
            [np.inf],
        ))

        # Calculate proportions in the same bins.
        baseline_counts, _ = np.histogram(
            baseline_values,
            bins=edges,
        )

        current_counts, _ = np.histogram(
            current_values,
            bins=edges,
        )

        baseline_proportions = baseline_counts / len(baseline_values)
        current_proportions = current_counts / len(current_values)

        # Smoothing prevents division by zero and log(0).
        epsilon = 1e-6

        baseline_proportions = np.maximum(
            baseline_proportions, epsilon
        )
        current_proportions = np.maximum(
            current_proportions, epsilon
        )

        # Normalize after smoothing.
        baseline_proportions /= baseline_proportions.sum()
        current_proportions /= current_proportions.sum()

        psi = float(np.sum(
            (current_proportions - baseline_proportions)
            * np.log(current_proportions / baseline_proportions)
        ))

        if psi < warning_threshold:
            continue

        if psi >= high_threshold:
            severity = DataQualitySeverity.HIGH
        else:
            severity = DataQualitySeverity.WARNING

        # Count current observations outside the baseline's
        # observed minimum and maximum.
        outside_baseline = (
            (current_values < baseline_values.min())
            | (current_values > baseline_values.max())
        )

        affected_rows = int(outside_baseline.sum())

        affected_percentage = (
            affected_rows / len(current_values)
        ) * 100

        findings.append(
            DataQualityFinding(
                issue_type=DataQualityIssueType.DISTRIBUTION_SHIFT,
                severity=severity,
                column_name=str(column_name),
                affected_rows=affected_rows,
                affected_percentage=round(affected_percentage, 2),
                description=(
                    f"Column '{column_name}' shows a distribution shift. "
                    f"PSI = {psi:.4f}."
                ),
                metrics={
                    "psi": round(psi, 6),
                    "baseline_samples": len(baseline_values),
                    "current_samples": len(current_values),
                    "bins": len(edges) - 1,
                    "baseline_min": float(baseline_values.min()),
                    "baseline_max": float(baseline_values.max()),
                    "current_min": float(current_values.min()),
                    "current_max": float(current_values.max()),
                    "outside_baseline_range": affected_rows,
                },
            )
        )

    return findings


def calculate_quality_score(
    findings: list[DataQualityFinding],
) -> float:
    """
    Calculate a deterministic heuristic quality score from 0 to 100.

    The score uses severity-weighted affected percentages.
    It is not a universal measure of dataset correctness.
    """

    severity_weights = {
        DataQualitySeverity.INFO: 5,
        DataQualitySeverity.WARNING: 15,
        DataQualitySeverity.HIGH: 30,
        DataQualitySeverity.CRITICAL: 50,
    }

    total_penalty = 0.0

    for finding in findings:
        weight = severity_weights[finding.severity]

        penalty = (
            weight * finding.affected_percentage / 100
        )

        total_penalty += penalty

    score = max(0.0, 100.0 - total_penalty)

    return round(score, 2)


def generate_data_quality_report(
    df: pd.DataFrame,
    dataset_name: str,
    findings: list[DataQualityFinding],
) -> DataQualityReport:
    """Generate a structured report from a dataset and its findings."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame")

    if not df.columns.is_unique:
        raise ValueError("DataFrame column names must be unique")

    if not dataset_name or not dataset_name.strip():
        raise ValueError("dataset_name cannot be empty")

    if not all(
        isinstance(finding, DataQualityFinding)
        for finding in findings
    ):
        raise TypeError(
            "All findings must be DataQualityFinding instances"
        )

    score = (
        calculate_quality_score(findings)
        if len(df) > 0 and len(df.columns) > 0
        else 0.0
    )

    return DataQualityReport(
        dataset_name=dataset_name,
        row_count=len(df),
        column_count=len(df.columns),
        findings=findings,
        quality_score=score,
    )