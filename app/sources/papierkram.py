from app.services.papierkram import PapierkramService
from app.sources.base import INVOICE, DocumentFile, SourceDocument

SOURCE_NAME = "papierkram"


class PapierkramSource:
    """Papierkram as a document source. Currently delivers sent invoices."""

    name = SOURCE_NAME

    def __init__(self, api_url: str, api_key: str) -> None:
        self._client = PapierkramService(api_url, api_key)

    def supported_document_types(self) -> tuple[str, ...]:
        return (INVOICE,)

    def list_documents(self, document_type: str) -> list[SourceDocument]:
        if document_type != INVOICE:
            raise ValueError(f"Papierkram does not support document type {document_type!r}")
        return [
            SourceDocument(
                source=self.name,
                document_type=INVOICE,
                external_id=str(invoice.id),
                document_no=invoice.invoice_no,
                title=invoice.name,
                document_date=invoice.document_date,
                total_gross=invoice.total_gross,
            )
            for invoice in self._client.list_sent_invoices()
        ]

    def download(self, document: SourceDocument) -> DocumentFile:
        if document.document_type != INVOICE:
            raise ValueError(
                f"Papierkram does not support document type {document.document_type!r}"
            )
        content = self._client.download_pdf(int(document.external_id))
        return DocumentFile(
            content=content,
            filename=f"invoice_{document.document_no or document.external_id}.pdf",
        )

    def close(self) -> None:
        self._client.close()
