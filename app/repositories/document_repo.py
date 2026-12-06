from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.processed_document import FAILED, PENDING, UPLOADED, ProcessedDocument
from app.sources.base import SourceDocument


def _find(db: Session, document: SourceDocument) -> ProcessedDocument | None:
    return (
        db.query(ProcessedDocument)
        .filter_by(
            source=document.source,
            document_type=document.document_type,
            external_id=document.external_id,
        )
        .first()
    )


def is_processed(db: Session, document: SourceDocument) -> bool:
    doc = _find(db, document)
    return doc is not None and doc.status in (PENDING, UPLOADED)


def is_permanently_failed(db: Session, document: SourceDocument, max_retries: int) -> bool:
    doc = _find(db, document)
    return doc is not None and doc.status == FAILED and doc.retry_count >= max_retries


def _new_record(document: SourceDocument, status: str, retry_count: int) -> ProcessedDocument:
    return ProcessedDocument(
        source=document.source,
        document_type=document.document_type,
        external_id=document.external_id,
        document_no=document.document_no,
        document_date=document.document_date,
        total_gross=document.total_gross,
        uploaded_at=datetime.now(timezone.utc),
        status=status,
        retry_count=retry_count,
    )


def mark_processed(
    db: Session, document: SourceDocument, task_uuid: str | None
) -> ProcessedDocument:
    doc = _find(db, document)
    if doc is None:
        doc = _new_record(document, PENDING, 0)
        db.add(doc)
    else:
        doc.document_no = document.document_no
        doc.document_date = document.document_date
        doc.total_gross = document.total_gross
        doc.uploaded_at = datetime.now(timezone.utc)
        doc.status = PENDING
        doc.retry_count = 0
    doc.paperless_task_uuid = task_uuid
    db.flush()
    return doc


def mark_failed(db: Session, document: SourceDocument) -> ProcessedDocument:
    doc = _find(db, document)
    if doc is None:
        doc = _new_record(document, FAILED, 1)
        db.add(doc)
    else:
        doc.retry_count += 1
        doc.status = FAILED
    db.flush()
    return doc


def update_paperless_id(db: Session, record_id: int, paperless_id: int) -> None:
    db.query(ProcessedDocument).filter_by(id=record_id).update(
        {"paperless_document_id": paperless_id, "status": UPLOADED}
    )


def get_pending_tasks(db: Session) -> list[ProcessedDocument]:
    return (
        db.query(ProcessedDocument)
        .filter(
            ProcessedDocument.paperless_task_uuid.isnot(None),
            ProcessedDocument.paperless_document_id.is_(None),
            ProcessedDocument.status == PENDING,
        )
        .all()
    )


def count_total(db: Session) -> int:
    return (
        db.query(ProcessedDocument)
        .filter(ProcessedDocument.status.in_([PENDING, UPLOADED]))
        .count()
    )


def count_permanently_failed(db: Session, max_retries: int) -> int:
    return (
        db.query(ProcessedDocument)
        .filter(
            ProcessedDocument.status == FAILED,
            ProcessedDocument.retry_count >= max_retries,
        )
        .count()
    )


def get_daily_upload_counts(db: Session, days: int = 14) -> dict[str, int]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    rows = (
        db.query(
            func.date(ProcessedDocument.uploaded_at).label("day"),
            func.count().label("cnt"),
        )
        .filter(
            ProcessedDocument.uploaded_at >= cutoff,
            ProcessedDocument.status.in_([PENDING, UPLOADED]),
        )
        .group_by(func.date(ProcessedDocument.uploaded_at))
        .all()
    )
    return {row.day: row.cnt for row in rows}


def list_documents(
    db: Session,
    page: int = 1,
    page_size: int = 50,
    search: str | None = None,
) -> tuple[list[ProcessedDocument], int]:
    q = db.query(ProcessedDocument)
    if search:
        q = q.filter(ProcessedDocument.document_no.ilike(f"%{search}%"))
    total = q.count()
    items = (
        q.order_by(ProcessedDocument.uploaded_at.desc(), ProcessedDocument.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return items, total


def get_all_documents(db: Session) -> list[ProcessedDocument]:
    return (
        db.query(ProcessedDocument)
        .order_by(ProcessedDocument.uploaded_at.desc(), ProcessedDocument.id.desc())
        .all()
    )
