from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base

PENDING = "PENDING"
UPLOADED = "UPLOADED"
FAILED = "FAILED"


class ProcessedDocument(Base):
    __tablename__ = "processed_documents"
    __table_args__ = (
        UniqueConstraint("source", "document_type", "external_id", name="uq_processed_document"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(32), nullable=False, default="papierkram")
    document_type: Mapped[str] = mapped_column(String(32), nullable=False, default="invoice")
    external_id: Mapped[str] = mapped_column(String(64), nullable=False)
    paperless_document_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    paperless_task_uuid: Mapped[str | None] = mapped_column(String, nullable=True)
    document_no: Mapped[str | None] = mapped_column(String, nullable=True)
    document_date: Mapped[str | None] = mapped_column(String, nullable=True)
    total_gross: Mapped[float | None] = mapped_column(Float, nullable=True)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    status: Mapped[str] = mapped_column(String(16), nullable=False, default=UPLOADED)
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
