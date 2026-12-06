from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db_session
from app.models.processed_document import FAILED, PENDING, UPLOADED, ProcessedDocument
from app.repositories import document_repo, settings_repo

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

PAGE_SIZE = 50
PAGE_WINDOW = 2

DbSession = Annotated[Session, Depends(get_db_session)]


def format_eur(value: float | None) -> str:
    """Format an amount the German way, e.g. 1234.5 -> '1.234,50 €'."""
    if value is None:
        return "—"
    formatted = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{formatted} €"


templates.env.filters["eur"] = format_eur


def paperless_document_url(base_url: str, document_id: int | None) -> str | None:
    """Link to the document in the Paperless-ngx web UI, or None if it can't be built safely."""
    if document_id is None or not base_url.startswith(("http://", "https://")):
        return None
    return f"{base_url.rstrip('/')}/documents/{document_id}/details"


def status_info(doc: ProcessedDocument, max_retries: int) -> tuple[str, str]:
    """Return (label, Bootstrap colour) for a document's sync status."""
    if doc.status == UPLOADED:
        return "Hochgeladen", "success"
    if doc.status == PENDING:
        return "Wartet auf Paperless", "warning"
    if doc.status == FAILED and doc.retry_count >= max_retries:
        return "Endgültig fehlgeschlagen", "danger"
    if doc.status == FAILED:
        return f"Fehlgeschlagen ({doc.retry_count}/{max_retries})", "danger"
    return doc.status, "secondary"


def page_numbers(page: int, total_pages: int) -> list[int]:
    start = max(1, page - PAGE_WINDOW)
    end = min(total_pages, page + PAGE_WINDOW)
    return list(range(start, end + 1))


@router.get("/documents", response_class=HTMLResponse)
def documents_page(
    request: Request,
    db: DbSession,
    page: Annotated[int, Query(ge=1)] = 1,
    search: Annotated[str, Query(max_length=100)] = "",
) -> HTMLResponse:
    search = search.strip()
    items, total = document_repo.list_documents(
        db, page=page, page_size=PAGE_SIZE, search=search or None
    )
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)

    cfg = settings_repo.get_settings(db)
    base_url = cfg.paperless_base_url if cfg else ""
    rows = [
        {
            "doc": doc,
            "paperless_url": paperless_document_url(base_url, doc.paperless_document_id),
            "status": status_info(doc, settings.MAX_RETRIES),
        }
        for doc in items
    ]

    template = "_documents_table.html" if request.headers.get("HX-Request") else "documents.html"
    return templates.TemplateResponse(
        request,
        template,
        {
            "rows": rows,
            "page": page,
            "total_pages": total_pages,
            "page_numbers": page_numbers(page, total_pages),
            "total": total,
            "search": search,
            "htmx": bool(request.headers.get("HX-Request")),
        },
    )
