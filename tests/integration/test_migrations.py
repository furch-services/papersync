"""Run the real Alembic migrations against a database that already holds data."""

import sqlite3

import pytest
from alembic import command
from alembic.config import Config


@pytest.fixture()
def alembic_cfg(tmp_path, monkeypatch):
    db_file = tmp_path / "migrate.db"
    url = f"sqlite:///{db_file}"
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", url)
    return cfg, db_file


def _rows(db_file, sql: str) -> list[tuple]:
    with sqlite3.connect(db_file) as conn:
        return conn.execute(sql).fetchall()


def test_003_moves_existing_rows_to_composite_key_and_back(alembic_cfg):
    cfg, db_file = alembic_cfg
    command.upgrade(cfg, "002")
    with sqlite3.connect(db_file) as conn:
        conn.execute(
            "INSERT INTO processed_documents (papierkram_document_id, invoice_no, uploaded_at, "
            "status, retry_count, paperless_document_id) "
            "VALUES (5, 'RE-005', '2026-12-01 10:00:00', 'UPLOADED', 0, 42), "
            "(7, 'RE-007', '2026-12-02 10:00:00', 'FAILED', 3, NULL)"
        )

    command.upgrade(cfg, "003")

    assert _rows(
        db_file,
        "SELECT source, document_type, external_id, document_no, status, retry_count, "
        "paperless_document_id FROM processed_documents ORDER BY id",
    ) == [
        ("papierkram", "invoice", "5", "RE-005", "UPLOADED", 0, 42),
        ("papierkram", "invoice", "7", "RE-007", "FAILED", 3, None),
    ]

    with sqlite3.connect(db_file) as conn:
        # Same external ID with a different document type is allowed now ...
        conn.execute(
            "INSERT INTO processed_documents (source, document_type, external_id, uploaded_at, "
            "status, retry_count) "
            "VALUES ('papierkram', 'estimate', '5', '2026-12-03', 'UPLOADED', 0)"
        )
        # ... but the composite key stays unique
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO processed_documents (source, document_type, external_id, uploaded_at, "
                "status, retry_count) "
                "VALUES ('papierkram', 'invoice', '5', '2026-12-03', 'UPLOADED', 0)"
            )

    command.downgrade(cfg, "002")

    # Only Papierkram invoices survive a downgrade
    assert _rows(
        db_file,
        "SELECT papierkram_document_id, invoice_no, status FROM processed_documents ORDER BY id",
    ) == [(5, "RE-005", "UPLOADED"), (7, "RE-007", "FAILED")]
