from datetime import UTC, datetime, timedelta

from app.models.sync_log import SyncLog
from app.repositories import log_repo


def _add(db, days_ago: float, message: str) -> None:
    ts = datetime.now(UTC) - timedelta(days=days_ago)
    db.add(SyncLog(timestamp=ts, level="INFO", source="test", message=message))


def test_delete_logs_older_than_removes_only_old_entries(db):
    _add(db, 40, "old")
    _add(db, 31, "just-too-old")
    _add(db, 29, "recent")
    _add(db, 0, "now")
    db.commit()

    deleted = log_repo.delete_logs_older_than(db, 30)
    db.commit()

    assert deleted == 2
    assert sorted(log.message for log in db.query(SyncLog).all()) == ["now", "recent"]


def test_delete_logs_with_zero_days_keeps_everything(db):
    _add(db, 1000, "ancient")
    db.commit()

    assert log_repo.delete_logs_older_than(db, 0) == 0
    assert db.query(SyncLog).count() == 1


def test_write_log_entry_survives_cleanup(db):
    log_repo.write_log(db, "INFO", "test", "fresh")
    db.commit()

    assert log_repo.delete_logs_older_than(db, 1) == 0
    assert db.query(SyncLog).count() == 1
