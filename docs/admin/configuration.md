# Configuration

PaperSync has two kinds of settings:

- **Environment variables** for everything the container needs at startup
- **Web UI settings** (**Einstellungen**) for the sync itself, stored in the database

## Environment variables

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `SECRET_KEY` | yes | — | Fernet key. Encrypts stored API credentials and signs sessions and CSRF tokens |
| `APP_PASSWORD` | yes | — | Password for the web UI |
| `APP_USERNAME` | no | `admin` | Username for the web UI |
| `APP_ENV` | no | `production` | `production` sets the session cookie to HTTPS-only. Use `development` only for local plain-HTTP testing |
| `DATABASE_URL` | no | `sqlite:////app/data/papersync.db` | SQLAlchemy database URL |
| `LOG_LEVEL` | no | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `LOG_FILE` | no | `/app/logs/app.log` | Log file inside the container |
| `WEBHOOK_SECRET` | no | — | Enables the [webhook](webhook.md) `POST /sync/trigger` |
| `MAX_RETRIES` | no | `3` | Attempts before a document is marked as permanently failed |

Generate the secrets with:

```bash
# SECRET_KEY
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# WEBHOOK_SECRET
python3 -c "import secrets; print(secrets.token_hex(32))"
```

## Web UI settings

| Setting | Description |
| --- | --- |
| Papierkram API URL | e.g. `https://yourcompany.papierkram.de` (`/api/v1` is added automatically) |
| Papierkram API Key | Bearer token from Papierkram → Einstellungen → API |
| Paperless Base URL | URL of your Paperless-ngx instance |
| Paperless API Token | Token from your Paperless-ngx user profile |
| Polling-Intervall | Minutes between automatic syncs. Changes apply immediately |
| Logs aufbewahren (Tage) | Days to keep log entries (default 30, max 3650). Older entries are deleted once a day and when you save the settings. `0` keeps all logs |
| Standard-Tags | Paperless tag IDs as JSON array, e.g. `[5, 12]` |
| Standard-Dokumententyp | Paperless document type ID |
| Standard-Korrespondent | Paperless correspondent ID |

API key and token are stored encrypted with `SECRET_KEY`.
