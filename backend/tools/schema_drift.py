from backend.tools.type_compatibility import classify_type_change
from backend.schemas.schema import (
    DriftSeverity,
    DriftType,
    SchemaComparisonResult,
    SchemaDriftFinding,
    TableSchema,
)


def compare_schemas(
    old_schema: TableSchema,
    new_schema: TableSchema,
) -> SchemaComparisonResult:
    """
    Compare two snapshots of the same database table.

    Returns structured findings for added, removed,
    type-changed, and nullability-changed columns.
    """

    if old_schema.table_name != new_schema.table_name:
        raise ValueError(
            "Cannot compare schemas belonging to different tables."
        )

    old_columns = {
        column.name: column
        for column in old_schema.columns
    }

    new_columns = {
        column.name: column
        for column in new_schema.columns
    }

    findings: list[SchemaDriftFinding] = []

    evidence_ids = [
        old_schema.evidence_id,
        new_schema.evidence_id,
    ]

    # 1. Detect removed columns
    for column_name in sorted(old_columns.keys() - new_columns.keys()):
        old_column = old_columns[column_name]

        findings.append(
            SchemaDriftFinding(
                change_type=DriftType.COLUMN_REMOVED,
                severity=DriftSeverity.HIGH,
                column_name=column_name,
                old_value=old_column.data_type,
                new_value=None,
                description=(
                    f"Column '{column_name}' was removed "
                    f"from table '{old_schema.table_name}'."
                ),
                evidence_ids=evidence_ids,
            )
        )

    # 2. Detect added columns
    for column_name in sorted(new_columns.keys() - old_columns.keys()):
        new_column = new_columns[column_name]

        severity = (
            DriftSeverity.HIGH
            if not new_column.nullable
            else DriftSeverity.INFO
        )

        findings.append(
            SchemaDriftFinding(
                change_type=DriftType.COLUMN_ADDED,
                severity=severity,
                column_name=column_name,
                old_value=None,
                new_value=new_column.data_type,
                description=(
                    f"Column '{column_name}' was added "
                    f"to table '{new_schema.table_name}'."
                ),
                evidence_ids=evidence_ids,
            )
        )

    # 3. Detect changes in existing columns
    for column_name in sorted(old_columns.keys() & new_columns.keys()):
        old_column = old_columns[column_name]
        new_column = new_columns[column_name]

        # Compare data types
        old_type = old_column.data_type.strip().upper()
        new_type = new_column.data_type.strip().upper()

        if old_type != new_type:
            findings.append(
                SchemaDriftFinding(
                    change_type=DriftType.DATA_TYPE_CHANGED,
                    severity=DriftSeverity.WARNING,
                    column_name=column_name,
                    old_value=old_column.data_type,
                    new_value=new_column.data_type,
                    description=(
                        f"Data type of column '{column_name}' "
                        f"changed from '{old_column.data_type}' "
                        f"to '{new_column.data_type}'."
                    ),
                    evidence_ids=evidence_ids,
                    compatibility=classify_type_change(
                        old_column.data_type,
                        new_column.data_type
                        ).value,
                )
            )

        # Compare nullability
        if old_column.nullable != new_column.nullable:
            severity = (
                DriftSeverity.HIGH
                if old_column.nullable and not new_column.nullable
                else DriftSeverity.INFO
            )

            findings.append(
                SchemaDriftFinding(
                    change_type=DriftType.NULLABILITY_CHANGED,
                    severity=severity,
                    column_name=column_name,
                    old_value=str(old_column.nullable),
                    new_value=str(new_column.nullable),
                    description=(
                        f"Nullability of column '{column_name}' "
                        f"changed from {old_column.nullable} "
                        f"to {new_column.nullable}."
                    ),
                    evidence_ids=evidence_ids,
                )
            )

    return SchemaComparisonResult(
        table_name=old_schema.table_name,
        has_drift=bool(findings),
        findings=findings,
    )