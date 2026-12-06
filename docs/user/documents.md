# Documents & CSV export

**Dokumente** in the sidebar lists every document PaperSync has processed, newest first,
50 per page.

## Columns

| Column | Content |
| --- | --- |
| Rechnungsnr. | Invoice number from Papierkram |
| Rechnungsdatum | Invoice date |
| Bruttobetrag | Gross amount |
| Status | See below |
| Synchronisiert am | When PaperSync processed the document |
| Paperless | Link that opens the document in Paperless-ngx |

The Paperless link appears once Paperless-ngx has finished processing the upload.

## Status

| Status | Meaning |
| --- | --- |
| **Hochgeladen** | In Paperless-ngx, done |
| **Wartet auf Paperless** | Uploaded; Paperless-ngx is still processing it. Resolved on the next sync |
| **Fehlgeschlagen (n/max)** | Download or upload failed. PaperSync retries on the next sync |
| **Endgültig fehlgeschlagen** | Failed on every attempt and is no longer retried. Check the [logs](logs.md) |

## Search

Type into the search field to filter by invoice number. The list updates as you type,
and the address bar keeps the search, so you can bookmark or share it.

## CSV export

**Export CSV** downloads the complete sync history as one file
(`papersync-sync-history-YYYY-MM-DD.csv`), independent of search and paging.

| Column | Content |
| --- | --- |
| `synced_at` | Processing time, ISO 8601, UTC |
| `invoice_no` | Invoice number |
| `document_date` | Invoice date |
| `total_gross` | Gross amount with decimal comma, e.g. `1190,50` |
| `status` | `UPLOADED`, `PENDING` or `FAILED` |
| `paperless_document_id` | Document ID in Paperless-ngx, if known |

The file is made for German spreadsheet apps: semicolon as separator, decimal comma,
UTF-8 with BOM. It opens directly in Excel and LibreOffice Calc.
