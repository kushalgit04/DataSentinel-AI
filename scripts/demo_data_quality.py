import pandas as pd

from backend.tools.data_profiler import profile_dataset

from backend.tools.data_quality import (
    detect_null_values,
    detect_duplicate_rows,
    detect_outliers,
    detect_distribution_shift,
    generate_data_quality_report,
)


def main():
    # Historical dataset: baseline behaviour.
    baseline_df = pd.DataFrame({
        "customer_id": range(1, 101),
        "age": [20 + (i % 50) for i in range(100)],
        "email": [f"user{i}@example.com" for i in range(100)],
    })

    # Current dataset: deliberately introduce quality problems.
    current_df = pd.DataFrame({
        "customer_id": range(1, 101),
        "age": [30 + (i % 20) for i in range(100)],
        "email": [f"user{i}@example.com" for i in range(100)],
    })

    # Introduce missing values.
    current_df.loc[0:9, "email"] = None

    # Introduce an extreme numerical value.
    current_df.loc[50, "age"] = 5000

    # Introduce a duplicate record.
    current_df = pd.concat(
        [current_df, current_df.iloc[[0]]],
        ignore_index=True,
    )

    print("\n========== DATASET PROFILING ==========")

    profile = profile_dataset(current_df)

    print(f"Rows: {profile['row_count']}")
    print(f"Columns: {profile['column_count']}")
    print(f"Duplicate rows: {profile['duplicate_rows']}")

    print("\n========== ANOMALY DETECTION ==========")

    findings = []

    findings.extend(detect_null_values(current_df))
    findings.extend(detect_duplicate_rows(current_df))
    findings.extend(detect_outliers(current_df))

    findings.extend(
        detect_distribution_shift(
            baseline_df=baseline_df,
            current_df=current_df,
        )
    )

    for index, finding in enumerate(findings, start=1):
        print(f"\nFinding {index}")
        print(f"Type: {finding.issue_type.value}")
        print(f"Severity: {finding.severity.value}")
        print(f"Column: {finding.column_name}")
        print(f"Affected rows: {finding.affected_rows}")
        print(f"Affected percentage: {finding.affected_percentage}%")
        print(f"Description: {finding.description}")
        print(f"Metrics: {finding.metrics}")

    print("\n========== FINAL QUALITY REPORT ==========")

    report = generate_data_quality_report(
        df=current_df,
        dataset_name="customers.csv",
        findings=findings,
    )

    print(f"Dataset: {report.dataset_name}")
    print(f"Total rows: {report.row_count}")
    print(f"Total columns: {report.column_count}")
    print(f"Total findings: {len(report.findings)}")
    print(f"Quality score: {report.quality_score}/100")


if __name__ == "__main__":
    main()