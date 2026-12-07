# Troubleshooting

**No invoices are synced.**
Run a **Testlauf** on the dashboard and check the **Logs**. Common causes: wrong
Papierkram API URL or key, or the invoices are still drafts (only `unpaid`, `open`,
`paid`, `overdue` are synced).

**"Settings not configured — aborting sync" in the logs.**
Papierkram API URL and Paperless Base URL must both be set under **Einstellungen**.

**"Failed to decrypt credentials".**
`SECRET_KEY` has changed since the credentials were saved. Enter the API key and token
again, or restore the old key.

**Login works, but I'm sent back to the login page.**
The session cookie is HTTPS-only in production. Access PaperSync through your HTTPS
proxy, see [Reverse proxy](reverse-proxy.md#https-and-cookies).

**Everyone has to log in again after a restart.**
Expected: sessions don't survive a container restart.

**Container won't start, permission error on `/app/logs` or `/app/data`.**
The entrypoint fixes ownership of the mounted directories on startup. If it persists,
check that the host directories exist and the Docker host allows `chown` on them.

**Uploads fail with `406 Not Acceptable` from Paperless-ngx.**
Current Paperless-ngx releases only accept REST API versions 9 and 10. PaperSync up to
1.1.5 asked for version 2. Update to 1.1.6 or later, then retry the documents that failed
in the meantime, see [Operations](operations.md#retrying-a-permanently-failed-document).

**"Sync skipped: another sync is already running" in the logs.**
Expected: only one sync runs at a time. The skipped trigger does nothing; the next
scheduled run picks up whatever is left.

**`Too Many Requests` from Papierkram.**
Increase the polling interval.

**Documents stay "Wartet auf Paperless".**
PaperSync asks Paperless-ngx for the result on every sync. If it doesn't change, check
the Paperless-ngx task list for failed consumption, e.g. a duplicate document.

**Still stuck?**
Open an [issue](https://github.com/furch-services/papersync/issues) with the PaperSync
version (`/health`), the steps to reproduce and the relevant log lines, with API keys removed.
