# Operations

## Health check

`GET /health` needs no login and returns:

```json
{"status": "ok", "database": "ok", "last_sync_at": null, "last_sync_status": "never", "version": "1.1.7"}
```

The Docker healthcheck in the [Compose example](installation.md#4-create-docker-composeyml)
uses this endpoint.

## Logs

- In the web UI under **Logs** (stored in the database)
- As a file: `/app/logs/app.log` (mounted to `./logs`), rotated at 10 MB, 5 files kept
- On the container's stdout: `docker compose logs -f papersync`

Set `LOG_LEVEL=DEBUG` temporarily for more detail.

### Log retention

Log entries in the database are kept for the number of days set under **Einstellungen** →
**Logs aufbewahren (Tage)** (default 30, `0` keeps everything). Older entries are deleted
once a day, on startup and when the settings are saved. The log file isn't affected; it
rotates on its own.

To delete all log entries in the database once:

```bash
docker compose exec papersync python -c \
  "import sqlite3; c=sqlite3.connect('/app/data/papersync.db'); \
   n=c.execute('DELETE FROM sync_logs').rowcount; c.commit(); c.execute('VACUUM'); print(n, 'deleted')"
```

`VACUUM` shrinks the database file. If it reports `database is locked`, a sync is running;
try again a moment later. Settings and processed documents are kept.

## Backup and restore

Everything persistent lives in `./data/papersync.db`: settings (credentials encrypted),
the list of processed documents, and the logs.

```bash
# Backup (safe while running)
docker compose exec papersync python -c \
  "import sqlite3; s=sqlite3.connect('/app/data/papersync.db'); d=sqlite3.connect('/app/data/backup.db'); s.backup(d)"
mv data/backup.db "papersync-$(date +%F).db"

# Restore
docker compose stop papersync
cp papersync-YYYY-MM-DD.db data/papersync.db
docker compose up -d
```

Also back up `.env`. Without the same `SECRET_KEY`, the stored credentials can't be decrypted.

## Upgrades

```bash
docker compose pull
docker compose up -d
```

Database migrations run automatically on startup. Take a backup before upgrading to a
new release; downgrading after a migration needs that backup.

## Retrying a permanently failed document

After `MAX_RETRIES` failed attempts a document is skipped. Once the cause is fixed,
remove its record so the next sync tries again:

```bash
docker compose exec papersync python -c \
  "import sqlite3; c=sqlite3.connect('/app/data/papersync.db'); \
   c.execute(\"DELETE FROM processed_documents WHERE status='FAILED'\"); c.commit()"
```

This resets *all* failed documents. Successfully uploaded documents aren't affected.
