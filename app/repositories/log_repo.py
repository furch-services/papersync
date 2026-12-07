from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.models.sync_log import SyncLog


def write_log(db: Session, level: str, source: str, message: str) -> SyncLog:
    entry = SyncLog(
        timestamp=datetime.now(UTC),
        level=level.upper(),
        source=source,
        message=message,
    )
    db.add(entry)
    db.flush()
    return entry


def get_logs(
    db: Session,
    page: int = 1,
    page_size: int = 50,
    level: str | None = None,
    search: str | None = None,
) -> tuple[list[SyncLog], int]:
    q = db.query(SyncLog)
    if level:
        q = q.filter(SyncLog.level == level.upper())
    if search:
        q = q.filter(SyncLog.message.ilike(f"%{search}%"))
    total = q.count()
    items = (
        q.order_by(SyncLog.timestamp.desc()).offset((page - 1) * page_size).limit(page_size).all()
    )
    return items, total


def delete_logs_older_than(db: Session, days: int) -> int:
    """Delete log entries older than ``days`` days. ``days <= 0`` deletes nothing."""
    if days <= 0:
        return 0
    # write_log stores UTC timestamps, so the cutoff is UTC too
    cutoff = datetime.now(UTC) - timedelta(days=days)
    deleted = db.query(SyncLog).filter(SyncLog.timestamp < cutoff).delete(synchronize_session=False)
    db.flush()
    return deleted
