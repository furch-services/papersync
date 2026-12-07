# Database & migrations

PaperSync uses SQLite through SQLAlchemy. The schema is managed with Alembic; migrations
live in `migrations/versions/` and run automatically when the app starts
(`alembic upgrade head` in the lifespan handler).

## Tables

| Table | Content |
| --- | --- |
| `settings` | Web UI settings, a single row; API credentials encrypted; `log_retention_days` (default 30, `0` keeps all logs) |
| `processed_documents` | One row per synced document: status, retry count, Paperless IDs, invoice metadata. This is the dedup table |
| `sync_state` | Last sync, last successful sync, last error, total count |
| `sync_logs` | Log entries shown in the web UI; older than `log_retention_days` are deleted daily |

### Document status

| Status | Meaning |
| --- | --- |
| `PENDING` | Uploaded to Paperless-ngx, task result not yet known |
| `UPLOADED` | Paperless document ID known, done |
| `FAILED` | Last attempt failed; `retry_count` counts attempts. At `MAX_RETRIES` it's skipped |

## Writing a migration

1. Change the model in `app/models/`.
2. Create the revision:

    ```bash
    alembic revision -m "short description"
    ```

    Number it like the existing ones (`004_…`) and set `down_revision`.
3. SQLite can't alter or drop most constraints in place. Use batch mode:

    ```python
    with op.batch_alter_table("processed_documents", recreate="always") as batch:
        batch.add_column(...)
    ```

4. Implement `downgrade()` as well.
5. Test against a database that **already contains data**, not only an empty one:
   upgrade, check the rows, downgrade, upgrade again. Add a test to
   `tests/integration/test_migrations.py`.
