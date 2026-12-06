"""Accessibility features of the rendered pages (see ACCESSIBILITY.md)."""

import re

from app.models.processed_document import UPLOADED, ProcessedDocument


def test_skip_link_targets_main_content(client):
    html = client.get("/dashboard").text

    assert 'href="#main-content"' in html
    assert 'id="main-content"' in html


def test_dashboard_chart_has_text_alternative(client):
    html = client.get("/dashboard").text

    assert re.search(r'<canvas id="activityChart"[^>]*aria-hidden="true"', html)
    assert "<caption>Uploads pro Tag, letzte 14 Tage</caption>" in html
    assert html.count("<tr><td>") == 14


def test_feedback_areas_are_status_regions(client):
    dashboard = client.get("/dashboard").text
    settings = client.get("/settings").text

    assert '<div id="sync-feedback" role="status">' in dashboard
    assert 'id="dry-run-result" class="mb-3" role="status"' in dashboard
    assert 'id="settings-feedback" class="mb-3" role="status"' in settings


def test_documents_search_result_count_is_announced(client, db):
    db.add(ProcessedDocument(papierkram_document_id=1, invoice_no="RE-0001", status=UPLOADED))
    db.commit()

    page = client.get("/documents").text
    partial = client.get("/documents", params={"search": "RE"}, headers={"HX-Request": "true"}).text

    # Full page: empty live region, no out-of-band update
    assert '<div id="documents-status" class="visually-hidden" role="status"></div>' in page
    assert "data-hx-swap-oob" not in page
    # HTMX response: updates the live region out of band
    assert '<div id="documents-status" data-hx-swap-oob="innerHTML">1 Dokument' in partial


def test_decorative_icons_are_hidden(client):
    for path in ("/dashboard", "/documents", "/logs", "/settings"):
        html = client.get(path).text
        icons = re.findall(r'<i class="bi [^"]*"[^>]*>', html)
        assert icons, path
        assert all('aria-hidden="true"' in icon for icon in icons), path
