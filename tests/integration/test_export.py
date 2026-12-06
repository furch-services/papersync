import csv
import io
from datetime import datetime

from app.api.export import CSV_COLUMNS, build_sync_history_csv
from app.models.processed_document import FAILED, UPLOADED, ProcessedDocument


def _parse(text: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(text.lstrip("﻿")), delimiter=";"))


def _add_doc(db, papierkram_id: int, **kwargs) -> ProcessedDocument:
    doc = ProcessedDocument(papierkram_document_id=papierkram_id, **kwargs)
    db.add(doc)
    db.flush()
    return doc


def test_build_csv_empty_has_header_only():
    rows = _parse(build_sync_history_csv([]))

    assert rows == [CSV_COLUMNS]


def test_build_csv_formats_values():
    doc = ProcessedDocument(
        papierkram_document_id=1,
        invoice_no="RE-2026-001",
        document_date="2026-11-30",
        total_gross=1190.5,
        status=UPLOADED,
        paperless_document_id=77,
        uploaded_at=datetime(2026, 12, 1, 8, 30, 15),
    )
    missing = ProcessedDocument(papierkram_document_id=2, status=FAILED)

    rows = _parse(build_sync_history_csv([doc, missing]))

    assert rows[1] == [
        "2026-12-01T08:30:15",
        "RE-2026-001",
        "2026-11-30",
        "1190,50",
        "UPLOADED",
        "77",
    ]
    assert rows[2] == ["", "", "", "", "FAILED", ""]


def test_build_csv_neutralises_formulas():
    doc = ProcessedDocument(
        papierkram_document_id=1, invoice_no='=HYPERLINK("x")', status=UPLOADED
    )

    rows = _parse(build_sync_history_csv([doc]))

    assert rows[1][1] == "'=HYPERLINK(\"x\")"


def test_export_endpoint_returns_all_documents(client, db):
    for i in range(1, 61):  # more than one page of the documents list
        _add_doc(db, i, invoice_no=f"RE-{i:04d}", status=UPLOADED)
    db.commit()

    response = client.get("/api/export/sync-history.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    disposition = response.headers["content-disposition"]
    assert disposition.startswith('attachment; filename="papersync-sync-history-')
    assert disposition.endswith('.csv"')
    assert response.content.startswith(b"\xef\xbb\xbf")  # UTF-8 BOM
    rows = _parse(response.text)
    assert rows[0] == CSV_COLUMNS
    assert len(rows) == 61


def test_export_endpoint_empty(client):
    response = client.get("/api/export/sync-history.csv")

    assert response.status_code == 200
    assert _parse(response.text) == [CSV_COLUMNS]


def test_export_requires_login(anon_client):
    response = anon_client.get("/api/export/sync-history.csv", follow_redirects=False)

    assert response.status_code == 401


def test_unauthenticated_html_pages_still_redirect(anon_client):
    response = anon_client.get("/documents", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/login"


def test_documents_page_has_export_button(client):
    response = client.get("/documents")

    assert 'href="/api/export/sync-history.csv"' in response.text
