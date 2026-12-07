# Dashboard

The dashboard is the start page after login.

## Actions

| Button | What it does |
| --- | --- |
| **Testlauf** | Dry run: lists the invoices that would be uploaded, uploads nothing |
| **Jetzt synchronisieren** | Starts a sync right away, independent of the schedule |

## Status cards

| Card | Meaning |
| --- | --- |
| **Scheduler** | Whether automatic syncing is running, and when the next run is due |
| **Letzter Sync** | Time of the last successful sync |
| **Hochgeladen (gesamt)** | Documents uploaded to Paperless-ngx so far |
| **Letzter Fehler** | The most recent error, if any, with its time |

## Statistics

- **Hochgeladen / Übersprungen / Fehler (gesamt)**: totals across all syncs. *Skipped*
  means a document was already uploaded or has permanently failed.
- **Uploads — letzte 14 Tage**: uploads per day as a bar chart. Days are counted in UTC.

## Only one sync at a time

If you click **Jetzt synchronisieren** or **Testlauf** while a sync is running (for example
a scheduled one), PaperSync doesn't start a second one and shows
„Es läuft bereits eine Synchronisation“. Wait until it has finished and try again.

## Recent log entries

The last ten log entries, refreshed automatically every 30 seconds. **Alle anzeigen**
opens the full [log page](logs.md).
