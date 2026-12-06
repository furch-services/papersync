import csv
import io
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db_session
from app.models.processed_document import ProcessedDocument
from app.repositories import document_repo

router = APIRouter()

DbSession = Annotated[Session, Depends(get_db_session)]

CSV_COLUMNS = [
    "synced_at",
    "invoice_no",
    "document_date",
    "total_gross",
    "status",
    "paperless_document_id",
]

# Characters that make spreadsheet apps treat a cell as a formula (CSV injection)
_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _safe_text(value: str | None) -> str:
    if not value:
        return ""
    return f"'{value}" if value.startswith(_FORMULA_PREFIXES) else value


def _format_amount(value: float | None) -> str:
    # Decimal comma so German Excel/LibreOffice read it as a number
    return "" if value is None else f"{value:.2f}".replace(".", ",")


def _row(doc: ProcessedDocument) -> list[str]:
    return [
        doc.uploaded_at.isoformat(timespec="seconds") if doc.uploaded_at else "",
        _safe_text(doc.document_no),
        _safe_text(doc.document_date),
        _format_amount(doc.total_gross),
        doc.status,
        "" if doc.paperless_document_id is None else str(doc.paperless_document_id),
    ]


def build_sync_history_csv(docs: list[ProcessedDocument]) -> str:
    buffer = io.StringIO()
    # Semicolon delimiter: the default list separator for German spreadsheet apps
    writer = csv.writer(buffer, delimiter=";", lineterminator="\r\n")
    writer.writerow(CSV_COLUMNS)
    writer.writerows(_row(doc) for doc in docs)
    return buffer.getvalue()


@router.get("/api/export/sync-history.csv")
def export_sync_history(db: DbSession) -> Response:
    content = build_sync_history_csv(document_repo.get_all_documents(db))
    filename = f"papersync-sync-history-{datetime.now(UTC):%Y-%m-%d}.csv"
    return Response(
        # UTF-8 BOM so Excel detects the encoding (umlauts in invoice numbers etc.)
        content="﻿" + content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
