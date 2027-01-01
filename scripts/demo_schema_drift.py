from backend.schemas.schema import ColumnDefinition, TableSchema
from backend.tools.schema_drift import compare_schemas


def main():
    # Previous database schema
    old_schema = TableSchema(
        table_name="customers",
        columns=[
            ColumnDefinition(
                name="customer_id",
                data_type="INTEGER",
                nullable=False,
            ),
            ColumnDefinition(
                name="name",
                data_type="VARCHAR(100)",
            ),
            ColumnDefinition(
                name="email",
                data_type="VARCHAR(255)",
            ),
            ColumnDefinition(
                name="age",
                data_type="INTEGER",
            ),
        ],
    )

    # Current database schema
    new_schema = TableSchema(
        table_name="customers",
        columns=[
            ColumnDefinition(
                name="customer_id",
                data_type="BIGINT",
                nullable=False,
            ),
            ColumnDefinition(
                name="name",
                data_type="VARCHAR(100)",
            ),
            ColumnDefinition(
                name="email",
                data_type="VARCHAR(255)",
                nullable=False,
            ),
            ColumnDefinition(
                name="phone",
                data_type="VARCHAR(20)",
            ),
        ],
    )

    # Compare schemas
    result = compare_schemas(old_schema, new_schema)

    # Display report
    print("\n========== DATASENTINEL SCHEMA DRIFT REPORT ==========")

    print(f"\nTable: {result.table_name}")
    print(f"Drift detected: {result.has_drift}")
    print(f"Total findings: {len(result.findings)}")

    print("\n---------------- FINDINGS ----------------")

    for index, finding in enumerate(result.findings, start=1):
        print(f"\nFinding {index}")
        print(f"Type: {finding.change_type.value}")
        print(f"Severity: {finding.severity.value}")
        print(f"Column: {finding.column_name}")
        print(f"Old value: {finding.old_value}")
        print(f"New value: {finding.new_value}")
        print(f"Description: {finding.description}")
        print(f"Evidence IDs: {finding.evidence_ids}")

    print("\n=======================================================")


if __name__ == "__main__":
    main()