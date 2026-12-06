"""Common interface for document sources (Papierkram today, e.g. Kimai later).

A source delivers documents of one or more types. The sync service only talks to
sources through this interface, so adding a source or a document type does not
touch sync orchestration, dedup, the Paperless client or the UI.
"""

from dataclasses import dataclass
from typing import Protocol

# Document types. A source declares which of these it supports.
INVOICE = "invoice"
ESTIMATE = "estimate"
EXPENSE_VOUCHER = "expense_voucher"

# German labels for the UI and as Paperless title fallback
DOCUMENT_TYPE_LABELS: dict[str, str] = {
    INVOICE: "Rechnung",
    ESTIMATE: "Angebot",
    EXPENSE_VOUCHER: "Eingangsbeleg",
}


@dataclass(frozen=True)
class SourceDocument:
    """One document a source wants synced to Paperless-ngx.

    ``(source, document_type, external_id)`` identifies it uniquely and is the
    dedup key. ``external_id`` is a string so sources can use composite IDs,
    e.g. ``"650/3"`` for attachment 3 of expense voucher 650.
    """

    source: str
    document_type: str
    external_id: str
    document_no: str | None = None
    title: str | None = None
    document_date: str | None = None  # ISO date, YYYY-MM-DD
    total_gross: float | None = None


@dataclass(frozen=True)
class DocumentFile:
    """The file to upload to Paperless-ngx (PDF or image)."""

    content: bytes
    filename: str


class DocumentSource(Protocol):
    """Interface every document source implements."""

    name: str  # stable identifier stored in the database, e.g. "papierkram"

    def supported_document_types(self) -> tuple[str, ...]:
        """Document types this source can deliver."""
        ...

    def list_documents(self, document_type: str) -> list[SourceDocument]:
        """All documents of this type that are ready to be synced (no drafts)."""
        ...

    def download(self, document: SourceDocument) -> DocumentFile:
        """Fetch the file for a document returned by ``list_documents``."""
        ...

    def close(self) -> None:
        """Release network resources."""
        ...


def document_label(document: SourceDocument) -> str:
    """Human-readable reference for logs, e.g. 'invoice RE-2026-001'."""
    return f"{document.document_type} {document.document_no or document.external_id}"
