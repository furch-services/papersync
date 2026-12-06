# Logs

**Logs** in the sidebar shows everything PaperSync has done, newest first, 50 entries per page.

- **Level filter**: show only `DEBUG`, `INFO`, `WARNING`, `ERROR` or `CRITICAL` entries
- **Suche**: full-text search in the log messages
- **Zurücksetzen**: clear all filters

Every sync writes a `Sync started` and a `Sync finished: uploaded=… skipped=… errors=…`
entry. Errors name the document and the cause, e.g. a failed PDF download or a rejected
upload.
