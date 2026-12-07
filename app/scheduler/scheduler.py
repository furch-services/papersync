import logging
from datetime import UTC, datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.database import get_db
from app.repositories import log_repo, settings_repo
from app.services.sync import SyncService

logger = logging.getLogger("papersync.scheduler")

_scheduler = BackgroundScheduler(timezone="UTC")
JOB_ID = "papersync_sync"
LOG_CLEANUP_JOB_ID = "papersync_log_cleanup"
LOG_CLEANUP_INTERVAL_HOURS = 24


def _sync_job() -> None:
    try:
        with get_db() as db:
            result = SyncService(db).run_sync()
            logger.info(
                "Scheduled sync complete: uploaded=%d skipped=%d errors=%d",
                result.uploaded,
                result.skipped,
                result.errors,
            )
    except Exception as exc:
        logger.error("Scheduled sync job crashed unexpectedly: %s", exc, exc_info=True)


def cleanup_logs() -> int:
    """Delete log entries older than the configured retention. Returns the count."""
    try:
        with get_db() as db:
            cfg = settings_repo.get_settings(db)
            days = cfg.log_retention_days if cfg else 0
            deleted = log_repo.delete_logs_older_than(db, days)
            if deleted:
                log_repo.write_log(
                    db,
                    "INFO",
                    "maintenance",
                    f"Deleted {deleted} log entries older than {days} days",
                )
            return deleted
    except Exception as exc:
        logger.error("Log cleanup failed: %s", exc, exc_info=True)
        return 0


def start(interval_minutes: int = 5) -> None:
    _scheduler.add_job(
        _sync_job,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id=JOB_ID,
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    _scheduler.add_job(
        cleanup_logs,
        trigger=IntervalTrigger(hours=LOG_CLEANUP_INTERVAL_HOURS),
        id=LOG_CLEANUP_JOB_ID,
        replace_existing=True,
        coalesce=True,
        max_instances=1,
        next_run_time=datetime.now(UTC),
    )
    _scheduler.start()
    logger.info("Scheduler started (interval: %d min)", interval_minutes)


def stop() -> None:
    if _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")


def reschedule(interval_minutes: int) -> None:
    if _scheduler.running:
        _scheduler.reschedule_job(JOB_ID, trigger=IntervalTrigger(minutes=interval_minutes))
        logger.info("Scheduler rescheduled to %d min", interval_minutes)


def get_status() -> dict:
    if not _scheduler.running:
        return {"running": False, "next_run": None}
    job = _scheduler.get_job(JOB_ID)
    return {
        "running": True,
        "next_run": job.next_run_time.isoformat() if job and job.next_run_time else None,
    }
