# Architecture

PaperSync is a single FastAPI application. Everything, including the scheduler, runs in
one container. There is deliberately no Redis, message queue, separate worker or
external database.

```text
                 ┌────────────── PaperSync container ──────────────┐
Browser ──HTTPS──▶ Proxy ──▶ FastAPI (web UI, /health, /api/*)       │
                 │              │                                    │
                 │       APScheduler ──▶ SyncService ──▶ Papierkram API
                 │              │              └─────▶ Paperless-ngx API
                 │          SQLite (settings, dedup, logs)           │
                 └──────────────────────────────────────────────────┘
```

## Components

| Component | Role |
| --- | --- |
| **FastAPI + Jinja2 + HTMX** | Server-rendered web UI with partial updates; JSON endpoints under `/api/*` |
| **APScheduler** | Runs the sync every N minutes inside the app process |
| **SQLAlchemy + Alembic** | Data access and schema migrations (run on startup) |
| **SQLite** | Settings, processed documents (dedup), sync state, logs |
| **httpx + tenacity** | API clients with retries on network errors and timeouts |
| **cryptography (Fernet)** | Encryption of stored API credentials |
| **itsdangerous / Argon2** | Signed session cookies and CSRF tokens / password hashing |

## Project layout

```text
app/
  api/            Route handlers (dashboard, documents, export, logs, settings, stats, sync, auth)
  core/           Config, database, auth, CSRF, crypto, logging
  models/         SQLAlchemy models
  repositories/   Database queries, one module per model
  scheduler/      APScheduler setup
  services/       Papierkram and Paperless-ngx API clients, SyncService
  templates/      Jinja2 templates (files starting with _ are HTMX partials)
  static/         Fonts and images
migrations/       Alembic migrations
tests/            unit/ and integration/ pytest suites
unraid/           Unraid Community Applications template
docs/, docs-de/   This documentation (MkDocs), English and German
```

## Sync flow

1. **Trigger**: scheduler, **Jetzt synchronisieren**, **Testlauf** or the webhook
2. **Fetch**: list sent invoices from Papierkram (all pages, drafts skipped)
3. **Filter**: skip documents already uploaded or permanently failed (`MAX_RETRIES`)
4. **Upload**: download the PDF, upload it to Paperless-ngx with the configured metadata,
   record it as `PENDING`
5. **Resolve**: ask Paperless-ngx for the result of pending upload tasks; store the
   Paperless document ID and mark the document `UPLOADED`
6. **Record**: write sync state and a `Sync finished: uploaded=… skipped=… errors=…` log entry

A failed download or upload marks the document `FAILED` and increments its retry count;
the next sync tries again.

## Request handling

- `AuthMiddleware` checks the session cookie on every request except `/login`,
  `/health`, `/sync/trigger` and `/static`. Pages redirect to `/login`, `/api/*` returns `401`.
- `SecurityHeadersMiddleware` adds security headers to every response.
- Routes that serve HTMX check the `HX-Request` header and return a partial template.
