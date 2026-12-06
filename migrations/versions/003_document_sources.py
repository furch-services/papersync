"""Key processed documents by (source, document_type, external_id)

Replaces the Papierkram-specific ``papierkram_document_id`` with a composite key
so several sources and document types can be tracked side by side, and renames
``invoice_no`` to ``document_no``. Existing rows become Papierkram invoices.

Revision ID: 003
Revises: 002
Create Date: 2026-12-06
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "processed_documents"


def upgrade() -> None:
    with op.batch_alter_table(TABLE, recreate="always") as batch:
        batch.add_column(
            sa.Column("source", sa.String(length=32), nullable=False, server_default="papierkram")
        )
        batch.add_column(
            sa.Column(
                "document_type", sa.String(length=32), nullable=False, server_default="invoice"
            )
        )
        batch.add_column(sa.Column("external_id", sa.String(length=64), nullable=True))

    op.execute(f"UPDATE {TABLE} SET external_id = CAST(papierkram_document_id AS TEXT)")
    op.drop_index("idx_processed_papierkram_id", table_name=TABLE)

    with op.batch_alter_table(TABLE, recreate="always") as batch:
        batch.drop_constraint("uq_papierkram_document_id", type_="unique")
        batch.drop_column("papierkram_document_id")
        batch.alter_column("external_id", existing_type=sa.String(length=64), nullable=False)
        batch.alter_column("invoice_no", new_column_name="document_no", existing_type=sa.String())
        batch.create_unique_constraint(
            "uq_processed_document", ["source", "document_type", "external_id"]
        )


def downgrade() -> None:
    # The old schema can only represent Papierkram invoices with numeric IDs
    op.execute(f"DELETE FROM {TABLE} WHERE source != 'papierkram' OR document_type != 'invoice'")

    with op.batch_alter_table(TABLE, recreate="always") as batch:
        batch.add_column(sa.Column("papierkram_document_id", sa.Integer(), nullable=True))

    op.execute(f"UPDATE {TABLE} SET papierkram_document_id = CAST(external_id AS INTEGER)")

    with op.batch_alter_table(TABLE, recreate="always") as batch:
        batch.drop_constraint("uq_processed_document", type_="unique")
        batch.drop_column("external_id")
        batch.drop_column("document_type")
        batch.drop_column("source")
        batch.alter_column("papierkram_document_id", existing_type=sa.Integer(), nullable=False)
        batch.alter_column("document_no", new_column_name="invoice_no", existing_type=sa.String())
        batch.create_unique_constraint("uq_papierkram_document_id", ["papierkram_document_id"])

    op.create_index("idx_processed_papierkram_id", TABLE, ["papierkram_document_id"], unique=True)
