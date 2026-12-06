from datetime import UTC, datetime, timedelta

from app.api.stats import build_stats
from app.core.config import settings
from app.repositories import document_repo, log_repo


def _upload(db, papierkram_id: int) -> None:
    document_repo.mark_processed(
        db,
        papierkram_id=papierkram_id,
        task_uuid=f"task-{papierkram_id}",
        invoice_no=f"RE-{papierkram_id}",
        document_date=None,
        total_gross=None,
    )


def test_stats_empty_database(db):
    stats = build_stats(db)

    assert len(stats.labels) == 14
    assert stats.uploads_per_day == [0] * 14
    assert stats.total_uploaded == 0
    assert stats.total_skipped == 0
    assert stats.total_errors == 0
    assert stats.permanently_failed == 0


def test_stats_labels_end_today_in_utc(db):
    stats = build_stats(db)

    today = datetime.now(UTC).date()
    assert stats.labels[-1] == today.strftime("%d.%m")
    assert stats.labels[0] == (today - timedelta(days=13)).strftime("%d.%m")


def test_stats_counts_todays_uploads(db):
    _upload(db, 1)
    _upload(db, 2)

    stats = build_stats(db)

    assert stats.uploads_per_day[-1] == 2
    assert sum(stats.uploads_per_day) == 2
    assert stats.total_uploaded == 2


def test_stats_aggregates_sync_finished_logs(db):
    log_repo.write_log(db, "INFO", "sync", "Sync finished: uploaded=1 skipped=3 errors=0")
    log_repo.write_log(db, "INFO", "sync", "Sync finished: uploaded=0 skipped=2 errors=1")
    log_repo.write_log(db, "INFO", "sync", "Sync started (dry_run=False)")

    stats = build_stats(db)

    assert stats.total_skipped == 5
    assert stats.total_errors == 1


def test_stats_counts_permanently_failed(db):
    for _ in range(settings.MAX_RETRIES):
        document_repo.mark_failed(
            db,
            papierkram_id=99,
            invoice_no="RE-99",
            document_date=None,
            total_gross=None,
        )

    stats = build_stats(db)

    assert stats.permanently_failed == 1
    assert sum(stats.uploads_per_day) == 0


def test_stats_endpoint_returns_json(client):
    response = client.get("/api/stats")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {
        "labels",
        "uploads_per_day",
        "total_uploaded",
        "total_skipped",
        "total_errors",
        "permanently_failed",
    }


def test_stats_endpoint_requires_login(anon_client):
    response = anon_client.get("/api/stats", follow_redirects=False)

    assert response.status_code in (302, 303, 401)
