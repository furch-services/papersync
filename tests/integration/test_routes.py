from unittest.mock import patch

from app.core.csrf import generate_csrf_token


def test_settings_post_saves(client, db):
    from app.core.crypto import encrypt
    from app.models.app_settings import AppSettings

    db.add(
        AppSettings(
            id=1,
            papierkram_api_url="https://old.papierkram.de",
            papierkram_api_key_encrypted=encrypt("old-key"),
            paperless_base_url="https://old-paperless.example.com",
            paperless_api_token_encrypted=encrypt("old-token"),
            polling_interval_minutes=5,
        )
    )
    db.commit()

    with patch("app.api.settings.scheduler"):
        response = client.post(
            "/settings",
            data={
                "csrf_token": generate_csrf_token(),
                "papierkram_api_url": "https://new.papierkram.de",
                "paperless_base_url": "https://new-paperless.example.com",
                "polling_interval_minutes": "10",
                "papierkram_api_key": "",
                "paperless_api_token": "",
                "default_tags": "",
                "default_document_type": "",
                "default_correspondent": "",
            },
            follow_redirects=False,
        )

    assert response.status_code == 303


def test_settings_post_invalid_csrf(client, db):
    response = client.post(
        "/settings",
        data={
            "csrf_token": "invalid-token",
            "papierkram_api_url": "https://x.papierkram.de",
            "paperless_base_url": "https://x-paperless.example.com",
            "polling_interval_minutes": "5",
        },
        follow_redirects=False,
    )

    assert response.status_code == 403


def test_sync_run_triggers_background_task(client):
    with patch("app.api.sync._run_sync") as mock_sync:
        response = client.post(
            "/sync/run",
            data={
                "csrf_token": generate_csrf_token(),
            },
            follow_redirects=False,
        )

    assert response.status_code == 303
    assert "/dashboard" in response.headers["location"]
    mock_sync.assert_called_once()


def test_sync_run_invalid_csrf(client):
    response = client.post(
        "/sync/run",
        data={
            "csrf_token": "bad",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert "error=csrf" in response.headers["location"]


def test_sync_test_dry_run(client, db):
    from unittest.mock import patch

    from app.services.sync import SyncResult

    with patch("app.api.sync.SyncService") as MockSvc:
        MockSvc.return_value.run_sync.return_value = SyncResult(
            uploaded=3, skipped=1, errors=0, dry_run=True
        )
        response = client.post(
            "/sync/test",
            data={
                "csrf_token": generate_csrf_token(),
            },
        )

    assert response.status_code == 200
    assert "3" in response.text


def test_sync_run_reports_already_running(client):
    with (
        patch("app.api.sync.is_sync_running", return_value=True),
        patch("app.api.sync._run_sync") as mock_sync,
    ):
        response = client.post(
            "/sync/run",
            data={"csrf_token": generate_csrf_token()},
            headers={"HX-Request": "true"},
        )

    assert response.status_code == 200
    assert "läuft bereits" in response.text
    mock_sync.assert_not_called()


def test_sync_test_reports_already_running(client):
    from app.services.sync import SyncResult

    with patch("app.api.sync.SyncService") as MockSvc:
        MockSvc.return_value.run_sync.return_value = SyncResult(
            uploaded=0, skipped=0, errors=0, dry_run=True, already_running=True
        )
        response = client.post("/sync/test", data={"csrf_token": generate_csrf_token()})

    assert response.status_code == 200
    assert "läuft gerade eine Synchronisation" in response.text
    assert "Würden hochgeladen" not in response.text


def _settings_row(db, **kwargs):
    from app.models.app_settings import AppSettings

    row = AppSettings(
        id=1,
        papierkram_api_url="https://x.papierkram.de",
        paperless_base_url="https://x-paperless.example.com",
        **kwargs,
    )
    db.add(row)
    db.commit()
    return row


def _post_settings(client, **extra):
    data = {
        "csrf_token": generate_csrf_token(),
        "papierkram_api_url": "https://x.papierkram.de",
        "paperless_base_url": "https://x-paperless.example.com",
        "polling_interval_minutes": "5",
    }
    data.update(extra)
    with patch("app.api.settings.scheduler"):
        return client.post("/settings", data=data, follow_redirects=False)


def test_settings_log_retention_saved_and_clamped(client, db):
    cfg = _settings_row(db)
    assert cfg.log_retention_days == 30

    assert _post_settings(client, log_retention_days="7").status_code == 303
    db.refresh(cfg)
    assert cfg.log_retention_days == 7

    _post_settings(client, log_retention_days="999999")
    db.refresh(cfg)
    assert cfg.log_retention_days == 3650

    _post_settings(client, log_retention_days="-5")
    db.refresh(cfg)
    assert cfg.log_retention_days == 0


def test_settings_without_retention_field_keeps_value(client, db):
    cfg = _settings_row(db, log_retention_days=90)
    _post_settings(client)
    db.refresh(cfg)
    assert cfg.log_retention_days == 90


def test_settings_page_shows_retention_field(client, db):
    _settings_row(db, log_retention_days=45)
    response = client.get("/settings")
    assert 'id="log_retention_days"' in response.text
    assert 'value="45"' in response.text


def test_settings_save_applies_retention_immediately(client, db):
    from datetime import UTC, datetime, timedelta

    from app.models.sync_log import SyncLog

    _settings_row(db)
    now = datetime.now(UTC)
    db.add_all(
        [
            SyncLog(timestamp=now - timedelta(days=10), level="INFO", source="t", message="old"),
            SyncLog(timestamp=now, level="INFO", source="t", message="new"),
        ]
    )
    db.commit()

    _post_settings(client, log_retention_days="5")

    assert [log.message for log in db.query(SyncLog).all()] == ["new"]


def test_logs_pagination_is_compact(client, db):
    from datetime import UTC, datetime

    from app.models.sync_log import SyncLog

    now = datetime.now(UTC)
    db.add_all(
        SyncLog(timestamp=now, level="INFO", source="t", message=f"m{i}") for i in range(50 * 60)
    )
    db.commit()

    response = client.get("/logs?page=30&level=INFO")
    assert response.status_code == 200
    html = response.text
    assert html.count('class="page-item') <= 11
    assert "?page=60&" in html and "?page=1&" in html
    assert "?page=45&" not in html
    assert 'aria-label="Seite 30">30<' in html
    assert '<li class="page-item  active">' in html
    assert "level=INFO" in html


def test_logs_page_beyond_last_page(client, db):
    from datetime import UTC, datetime

    from app.models.sync_log import SyncLog

    db.add_all(
        SyncLog(timestamp=datetime.now(UTC), level="INFO", source="t", message=str(i))
        for i in range(120)
    )
    db.commit()
    assert client.get("/logs?page=99").status_code == 200
