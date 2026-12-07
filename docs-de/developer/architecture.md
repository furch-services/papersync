# Architektur

PaperSync ist eine einzelne FastAPI-Anwendung. Alles, einschließlich des Schedulers, läuft in
einem Container. Bewusst gibt es kein Redis, keine Message Queue, keinen separaten Worker und
keine externe Datenbank.

```text
                 ┌────────────── PaperSync-Container ──────────────┐
Browser ──HTTPS──▶ Proxy ──▶ FastAPI (Weboberfläche, /health, /api/*)│
                 │              │                                    │
                 │       APScheduler ──▶ SyncService ──▶ Papierkram-API
                 │              │              └─────▶ Paperless-ngx-API
                 │          SQLite (Einstellungen, Dedup, Logs)      │
                 └──────────────────────────────────────────────────┘
```

## Komponenten

| Komponente | Aufgabe |
| --- | --- |
| **FastAPI + Jinja2 + HTMX** | Serverseitig gerenderte Oberfläche mit Teil-Aktualisierungen; JSON-Endpunkte unter `/api/*` |
| **APScheduler** | Führt den Sync alle N Minuten im Anwendungsprozess aus |
| **SQLAlchemy + Alembic** | Datenzugriff und Schema-Migrationen (laufen beim Start) |
| **SQLite** | Einstellungen, verarbeitete Dokumente (Dedup), Sync-Status, Logs |
| **httpx + tenacity** | API-Clients mit Wiederholungen bei Netzwerkfehlern und Timeouts |
| **cryptography (Fernet)** | Verschlüsselung der gespeicherten API-Zugangsdaten |
| **itsdangerous / Argon2** | Signierte Sitzungs-Cookies und CSRF-Tokens / Passwort-Hashing |

## Projektstruktur

```text
app/
  api/            Routen (dashboard, documents, export, logs, settings, stats, sync, auth)
  core/           Konfiguration, Datenbank, Auth, CSRF, Krypto, Logging
  models/         SQLAlchemy-Modelle
  repositories/   Datenbankabfragen, ein Modul pro Modell
  scheduler/      APScheduler-Einrichtung
  services/       API-Clients für Papierkram und Paperless-ngx, SyncService
  templates/      Jinja2-Templates (Dateien mit _ am Anfang sind HTMX-Teilansichten)
  static/         Schriften und Bilder
migrations/       Alembic-Migrationen
tests/            Test-Suites unit/ und integration/ (pytest)
unraid/           Template für Unraid Community Applications
docs/, docs-de/   Diese Dokumentation (MkDocs), Englisch und Deutsch
```

## Ablauf eines Syncs

1. **Auslöser**: Scheduler, **Jetzt synchronisieren**, **Testlauf** oder der Webhook
2. **Abrufen**: versendete Rechnungen aus Papierkram holen (alle Seiten, Entwürfe übersprungen)
3. **Filtern**: bereits hochgeladene oder endgültig fehlgeschlagene Dokumente überspringen (`MAX_RETRIES`)
4. **Hochladen**: PDF herunterladen, mit den eingestellten Metadaten nach Paperless-ngx hochladen,
   als `PENDING` vermerken
5. **Auflösen**: Paperless-ngx nach dem Ergebnis offener Upload-Aufgaben fragen; die
   Paperless-Dokument-ID speichern und das Dokument als `UPLOADED` markieren
6. **Festhalten**: Sync-Status und einen Log-Eintrag `Sync finished: uploaded=… skipped=… errors=…`
   schreiben

Ein fehlgeschlagener Download oder Upload markiert das Dokument als `FAILED` und erhöht den
Versuchszähler; der nächste Sync versucht es erneut.

Es läuft immer nur ein Sync gleichzeitig. `SyncService.run_sync` nimmt eine prozessweite Sperre,
ohne zu warten; ist sie belegt, wird der Lauf übersprungen und liefert `already_running=True`.
Dashboard und Testlauf zeigen einen Hinweis, der Webhook antwortet mit `409`. Eine Thread-Sperre
genügt, weil die App als einzelner uvicorn-Worker läuft und der Scheduler im selben Prozess.

Paperless-ngx wird mit `Accept: application/json; version=9` angesprochen
(`PAPERLESS_API_VERSION` in `app/services/paperless.py`). Versionen außerhalb des unterstützten
Bereichs lehnt Paperless-ngx mit `406` ab.

## Geplante Jobs

| Job | Intervall | Aufgabe |
| --- | --- | --- |
| `papersync_sync` | Polling-Intervall aus den Einstellungen | Führt den Sync aus |
| `papersync_log_cleanup` | Täglich und einmal beim Start | Löscht Log-Einträge, die älter als `log_retention_days` sind |

## Verarbeitung von Anfragen

- `AuthMiddleware` prüft bei jeder Anfrage das Sitzungs-Cookie, außer bei `/login`,
  `/health`, `/sync/trigger` und `/static`. Seiten leiten auf `/login` um, `/api/*` antwortet mit `401`.
- `SecurityHeadersMiddleware` setzt Sicherheits-Header auf jede Antwort.
- Routen für HTMX prüfen den Header `HX-Request` und liefern dann ein Teil-Template.
