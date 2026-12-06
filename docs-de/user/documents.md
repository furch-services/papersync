# Dokumente & CSV-Export

**Dokumente** in der Seitenleiste listet alle Dokumente, die PaperSync verarbeitet hat,
neueste zuerst, 50 pro Seite.

## Spalten

| Spalte | Inhalt |
| --- | --- |
| Rechnungsnr. | Rechnungsnummer aus Papierkram |
| Rechnungsdatum | Rechnungsdatum |
| Bruttobetrag | Bruttobetrag |
| Status | siehe unten |
| Synchronisiert am | Wann PaperSync das Dokument verarbeitet hat |
| Paperless | Link, der das Dokument in Paperless-ngx öffnet |

Der Paperless-Link erscheint, sobald Paperless-ngx den Upload fertig verarbeitet hat.

## Status

| Status | Bedeutung |
| --- | --- |
| **Hochgeladen** | In Paperless-ngx, erledigt |
| **Wartet auf Paperless** | Hochgeladen; Paperless-ngx verarbeitet es noch. Wird beim nächsten Sync aufgelöst |
| **Fehlgeschlagen (n/max)** | Download oder Upload ist fehlgeschlagen. PaperSync versucht es beim nächsten Sync erneut |
| **Endgültig fehlgeschlagen** | Bei jedem Versuch fehlgeschlagen und wird nicht mehr wiederholt. Prüfen Sie die [Logs](logs.md) |

## Suche

Tippen Sie in das Suchfeld, um nach Rechnungsnummer zu filtern. Die Liste aktualisiert sich
beim Tippen, und die Adresszeile behält die Suche, sodass Sie sie als Lesezeichen speichern
oder teilen können.

## CSV-Export

**Export CSV** lädt die vollständige Sync-Historie als eine Datei herunter
(`papersync-sync-history-JJJJ-MM-TT.csv`), unabhängig von Suche und Seitenaufteilung.

| Spalte | Inhalt |
| --- | --- |
| `synced_at` | Verarbeitungszeitpunkt, ISO 8601, UTC |
| `invoice_no` | Rechnungsnummer |
| `document_date` | Rechnungsdatum |
| `total_gross` | Bruttobetrag mit Dezimalkomma, z. B. `1190,50` |
| `status` | `UPLOADED`, `PENDING` oder `FAILED` |
| `paperless_document_id` | Dokument-ID in Paperless-ngx, falls bekannt |

Die Datei ist für deutsche Tabellenprogramme gemacht: Semikolon als Trennzeichen,
Dezimalkomma, UTF-8 mit BOM. Sie öffnet sich direkt in Excel und LibreOffice Calc.
