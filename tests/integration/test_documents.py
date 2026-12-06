from app.api.documents import format_eur, page_numbers, paperless_document_url, status_info
from app.core.config import settings
from app.models.app_settings import AppSettings
from app.models.processed_document import FAILED, PENDING, UPLOADED, ProcessedDocument
from app.repositories import document_repo


def _add_doc(db, papierkram_id: int, **kwargs) -> ProcessedDocument:
    doc = ProcessedDocument(
        external_id=str(papierkram_id),
        document_no=kwargs.pop("document_no", f"RE-{papierkram_id:04d}"),
        status=kwargs.pop("status", UPLOADED),
        **kwargs,
    )
    db.add(doc)
    db.flush()
    return doc


# --- helpers -----------------------------------------------------------------


def test_format_eur():
    assert format_eur(1234.5) == "1.234,50 €"
    assert format_eur(0) == "0,00 €"
    assert format_eur(None) == "—"


def test_paperless_document_url():
    assert paperless_document_url("https://paperless.example.com/", 42) == (
        "https://paperless.example.com/documents/42/details"
    )
    assert paperless_document_url("https://paperless.example.com", None) is None
    assert paperless_document_url("", 42) is None
    assert paperless_document_url("javascript:alert(1)", 42) is None


def test_status_info():
    def info(status: str, retry_count: int = 0) -> tuple[str, str]:
        return status_info(ProcessedDocument(status=status, retry_count=retry_count), 3)

    assert info(UPLOADED) == ("Hochgeladen", "success")
    assert info(PENDING)[1] == "warning"
    assert info(FAILED, 1) == ("Fehlgeschlagen (1/3)", "danger")
    assert info(FAILED, 3) == ("Endgültig fehlgeschlagen", "danger")
    assert info("OTHER") == ("OTHER", "secondary")


def test_page_numbers_window():
    assert page_numbers(1, 1) == [1]
    assert page_numbers(1, 10) == [1, 2, 3]
    assert page_numbers(5, 10) == [3, 4, 5, 6, 7]
    assert page_numbers(10, 10) == [8, 9, 10]


# --- repository --------------------------------------------------------------


def test_list_documents_search_and_pagination(db):
    for i in range(1, 6):
        _add_doc(db, i)
    _add_doc(db, 100, document_no="SPECIAL-1")

    items, total = document_repo.list_documents(db, page=1, page_size=4)
    assert total == 6
    assert len(items) == 4

    items, total = document_repo.list_documents(db, page=2, page_size=4)
    assert len(items) == 2

    items, total = document_repo.list_documents(db, search="special")
    assert total == 1
    assert items[0].document_no == "SPECIAL-1"


# --- routes ------------------------------------------------------------------


def test_documents_page_empty(client):
    response = client.get("/documents")

    assert response.status_code == 200
    assert "Noch keine Dokumente synchronisiert" in response.text
    assert 'href="/documents"' in response.text  # navigation entry


def test_documents_page_lists_documents_with_paperless_link(client, db):
    db.add(AppSettings(id=1, paperless_base_url="https://paperless.example.com"))
    _add_doc(db, 1, document_no="RE-2026-001", total_gross=1190.0, paperless_document_id=77)
    _add_doc(db, 2, document_no="RE-2026-002", status=FAILED, retry_count=settings.MAX_RETRIES)
    db.commit()

    response = client.get("/documents")

    assert response.status_code == 200
    assert "RE-2026-001" in response.text
    assert "1.190,00 €" in response.text
    assert "https://paperless.example.com/documents/77/details" in response.text
    assert "Endgültig fehlgeschlagen" in response.text


def test_documents_search_filters(client, db):
    _add_doc(db, 1, document_no="RE-2026-001")
    _add_doc(db, 2, document_no="GS-2026-001")
    db.commit()

    response = client.get("/documents", params={"search": "GS-"})

    assert "GS-2026-001" in response.text
    assert "RE-2026-001" not in response.text


def test_documents_search_no_results(client):
    response = client.get("/documents", params={"search": "nothing"})

    assert "Keine Dokumente für" in response.text


def test_documents_htmx_returns_partial(client, db):
    _add_doc(db, 1)
    db.commit()

    response = client.get("/documents", headers={"HX-Request": "true"})

    assert response.status_code == 200
    assert "<html" not in response.text
    assert "RE-0001" in response.text


def test_documents_pagination_links(client, db):
    for i in range(1, 52):
        _add_doc(db, i)
    db.commit()

    response = client.get("/documents", params={"page": 2})

    assert response.status_code == 200
    assert "/documents?page=1&amp;search=" in response.text
    assert "51 Dokumente" in response.text


def test_documents_requires_login(anon_client):
    response = anon_client.get("/documents", follow_redirects=False)

    assert response.status_code in (302, 303, 401)
