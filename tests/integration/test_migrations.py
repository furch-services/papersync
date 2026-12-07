import sqlite3
from pathlib import Path

from alembic import command
from alembic.config import Config


def _alembic_config(db_path: Path, monkeypatch) -> Config:
    url = f"sqlite:///{db_path}"
    # migrations/env.py prefers DATABASE_URL, which points at the test database
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", url)
    return cfg


def _settings_columns(conn: sqlite3.Connection) -> set[str]:
    return {row[1] for row in conn.execute("PRAGMA table_info(settings)")}


def test_003_adds_log_retention_to_existing_settings(tmp_path, monkeypatch):
    db_path = tmp_path / "papersync.db"
    cfg = _alembic_config(db_path, monkeypatch)
    command.upgrade(cfg, "002")

    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "INSERT INTO settings (id, papierkram_api_url, papierkram_api_key_encrypted, "
            "paperless_base_url, paperless_api_token_encrypted, polling_interval_minutes, "
            "sync_non_draft_only) VALUES (1, 'https://pk', 'enc', 'https://pl', 'enc', 7, 1)"
        )
        conn.execute(
            "INSERT INTO sync_logs (timestamp, level, source, message) "
            "VALUES ('2026-01-01 00:00:00', 'INFO', 'sync', 'kept')"
        )

    command.upgrade(cfg, "003")
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT polling_interval_minutes, log_retention_days FROM settings"
        ).fetchone()
        assert row == (7, 30)
        assert conn.execute("SELECT message FROM sync_logs").fetchall() == [("kept",)]

    command.downgrade(cfg, "002")
    with sqlite3.connect(db_path) as conn:
        assert "log_retention_days" not in _settings_columns(conn)
        assert conn.execute("SELECT polling_interval_minutes FROM settings").fetchone() == (7,)

    command.upgrade(cfg, "head")
    with sqlite3.connect(db_path) as conn:
        assert conn.execute("SELECT log_retention_days FROM settings").fetchone() == (30,)
