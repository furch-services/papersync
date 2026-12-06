from unittest.mock import patch

import pytest

from app.services.papierkram import Invoice
from app.sources.base import ESTIMATE, INVOICE, SourceDocument, document_label
from app.sources.papierkram import PapierkramSource


def _invoice(**kwargs) -> Invoice:
    defaults = dict(
        id=5,
        name="Website",
        invoice_no="RE-005",
        document_date="2026-03-01",
        state="open",
        total_gross=119.0,
    )
    return Invoice(**{**defaults, **kwargs})


def test_document_label_prefers_document_no():
    doc = SourceDocument("papierkram", INVOICE, "5", document_no="RE-005")
    assert document_label(doc) == "invoice RE-005"
    assert document_label(SourceDocument("papierkram", INVOICE, "5")) == "invoice 5"


def test_papierkram_source_lists_invoices_as_source_documents():
    with patch("app.sources.papierkram.PapierkramService") as client:
        client.return_value.list_sent_invoices.return_value = [_invoice()]
        source = PapierkramSource("https://x.papierkram.de", "key")

        docs = source.list_documents(INVOICE)

    assert source.supported_document_types() == (INVOICE,)
    assert docs == [
        SourceDocument(
            source="papierkram",
            document_type=INVOICE,
            external_id="5",
            document_no="RE-005",
            title="Website",
            document_date="2026-03-01",
            total_gross=119.0,
        )
    ]


def test_papierkram_source_download_uses_numeric_id_and_filename():
    with patch("app.sources.papierkram.PapierkramService") as client:
        client.return_value.download_pdf.return_value = b"%PDF"
        source = PapierkramSource("https://x.papierkram.de", "key")

        file = source.download(SourceDocument("papierkram", INVOICE, "5", document_no="RE-005"))
        fallback = source.download(SourceDocument("papierkram", INVOICE, "6"))

    client.return_value.download_pdf.assert_any_call(5)
    assert file.content == b"%PDF"
    assert file.filename == "invoice_RE-005.pdf"
    assert fallback.filename == "invoice_6.pdf"


def test_papierkram_source_rejects_unsupported_types():
    with patch("app.sources.papierkram.PapierkramService") as client:
        source = PapierkramSource("https://x.papierkram.de", "key")

        with pytest.raises(ValueError):
            source.list_documents(ESTIMATE)
        with pytest.raises(ValueError):
            source.download(SourceDocument("papierkram", ESTIMATE, "1"))

        source.close()

    client.return_value.close.assert_called_once()
