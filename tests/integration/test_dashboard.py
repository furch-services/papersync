from app import __version__


def test_dashboard_returns_200(client):
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert "PaperSync" in response.text


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["last_sync_status"] == "never"
    assert body["version"] == __version__


def test_settings_page_loads(client):
    response = client.get("/settings")
    assert response.status_code == 200
    assert "Papierkram" in response.text


def test_logs_page_loads(client):
    response = client.get("/logs")
    assert response.status_code == 200


def test_logs_pagination_links_are_url_encoded(client, db):
    from app.repositories import log_repo

    for _ in range(51):
        log_repo.write_log(db, "INFO", "sync", "a&b match")
    db.commit()

    response = client.get("/logs", params={"search": "a&b"})

    assert "search=a%26b" in response.text
