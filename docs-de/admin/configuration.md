# Konfiguration

PaperSync hat zwei Arten von Einstellungen:

- **Umgebungsvariablen** für alles, was der Container beim Start braucht
- **Einstellungen in der Weboberfläche** (**Einstellungen**) für den Sync selbst, in der Datenbank gespeichert

## Umgebungsvariablen

| Variable | Pflicht | Standard | Beschreibung |
| --- | --- | --- | --- |
| `SECRET_KEY` | ja | — | Fernet-Schlüssel. Verschlüsselt gespeicherte API-Zugangsdaten und signiert Sitzungen und CSRF-Tokens |
| `APP_PASSWORD` | ja | — | Passwort für die Weboberfläche |
| `APP_USERNAME` | nein | `admin` | Benutzername für die Weboberfläche |
| `APP_ENV` | nein | `production` | `production` erlaubt das Sitzungs-Cookie nur über HTTPS. `development` nur für lokale Tests über HTTP |
| `DATABASE_URL` | nein | `sqlite:////app/data/papersync.db` | SQLAlchemy-Datenbank-URL |
| `LOG_LEVEL` | nein | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `LOG_FILE` | nein | `/app/logs/app.log` | Logdatei im Container |
| `WEBHOOK_SECRET` | nein | — | Aktiviert den [Webhook](webhook.md) `POST /sync/trigger` |
| `MAX_RETRIES` | nein | `3` | Versuche, bevor ein Dokument als endgültig fehlgeschlagen gilt |

Die Geheimnisse erzeugen Sie so:

```bash
# SECRET_KEY
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# WEBHOOK_SECRET
python3 -c "import secrets; print(secrets.token_hex(32))"
```

## Einstellungen in der Weboberfläche

| Einstellung | Beschreibung |
| --- | --- |
| Papierkram API URL | z. B. `https://ihrefirma.papierkram.de` (`/api/v1` wird automatisch ergänzt) |
| Papierkram API Key | Bearer-Token aus Papierkram → Einstellungen → API |
| Paperless Base URL | URL Ihrer Paperless-ngx-Instanz |
| Paperless API Token | Token aus Ihrem Paperless-ngx-Benutzerprofil |
| Polling-Intervall | Minuten zwischen automatischen Syncs. Änderungen gelten sofort |
| Logs aufbewahren (Tage) | Wie lange Log-Einträge erhalten bleiben (Standard 30, höchstens 3650). Ältere Einträge werden einmal täglich und beim Speichern der Einstellungen gelöscht. `0` behält alle Logs |
| Standard-Tags | Paperless-Tag-IDs als JSON-Array, z. B. `[5, 12]` |
| Standard-Dokumententyp | Paperless-Dokumenttyp-ID |
| Standard-Korrespondent | Paperless-Korrespondenten-ID |

API-Key und Token werden mit `SECRET_KEY` verschlüsselt gespeichert.
