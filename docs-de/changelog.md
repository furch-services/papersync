# Änderungsprotokoll

Alle wichtigen Änderungen an PaperSync. Die englische Fassung in `CHANGELOG.md` im Repository
ist maßgeblich.

Das Format folgt [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), die Versionsnummern
folgen [Semantic Versioning](https://semver.org/lang/de/).

## [1.1.7] - 2026-12-07

### Hinzugefügt

- Einstellung „Logs aufbewahren (Tage)“: Log-Einträge, die älter als die eingestellte Anzahl Tage
  sind (Standard 30, `0` behält alle), werden einmal täglich und beim Speichern der Einstellungen
  gelöscht

### Behoben

- Es läuft immer nur ein Sync gleichzeitig. Ein geplanter Lauf, der Button im Dashboard, der
  Testlauf oder der Webhook starten keinen zweiten Sync mehr, solange einer läuft; der Webhook
  antwortet in dem Fall mit `409 Conflict`
- Die Logs-Seite zeigt eine kompakte Seitennavigation statt eines Links pro Seite, die bei vielen
  Log-Einträgen das Layout gesprengt hat

## [1.1.6] - 2026-12-07

### Behoben

- Uploads nach Paperless schlugen auf aktuellen Paperless-ngx-Servern mit `406 Not Acceptable`
  fehl, weil diese nur noch die API-Versionen 9 und 10 annehmen. PaperSync fragt jetzt
  API-Version 9 an.
- Rechnungen mit Standard-Tags wurden zweimal an Paperless geschickt; jetzt geht jede Rechnung
  genau einmal raus.

## [1.1.5] - 2026-12-06

### Hinzugefügt

- `ACCESSIBILITY.md` mit Zielen (WCAG 2.2 AA), Stand, bekannten Einschränkungen und dem Weg,
  Barrieren zu melden; Issue-Vorlage für Barrierefreiheitsprobleme

### Behoben

- Barrierefreiheit: Marken-Blau auf `#1765d1` abgedunkelt für ausreichenden Kontrast (5,5:1 statt
  3,6:1), Sprunglink zum Hauptinhalt, Textalternative für das Dashboard-Diagramm,
  Statusmeldungen werden Screenreadern angesagt (Sync-Ergebnisse, gespeicherte Einstellungen,
  Anzahl der Suchtreffer), dekorative Icons sind für Hilfstechnik ausgeblendet

## [1.1.4] - 2026-12-06

### Geändert

- Abhängigkeiten aktualisiert: FastAPI 0.165.1 (mit Starlette 1.10), SQLAlchemy 2.1.9,
  Alembic 1.20.1, python-multipart 0.0.34
- `alembic.ini` verwendet die aktuelle Option `path_separator`

## [1.1.3] - 2026-12-06

### Behoben

- Barrierefreiheit: Jedes Formularfeld auf der Anmelde- und der Einstellungsseite hat ein
  verknüpftes Label; die Anmeldeseite setzt den Fokus nicht mehr automatisch und unterstützt
  Passwortmanager (`autocomplete`)
- Logo und Favicon haben einen Titel für Screenreader
- Die Dokumentensuche nutzt das semantische Element `<search>`

### Geändert

- Das Diagramm-Skript des Dashboards liegt jetzt in `app/static/js/dashboard.js` statt im
  Template; HTMX-Attribute verwenden die gültige Form `data-hx-*`, sodass alle gerenderten Seiten
  den Nu HTML Checker bestehen
- Inline-Styles durch CSS-Klassen ersetzt; kein `!important` mehr
- Docker-Basis-Image auf Debian trixie festgelegt (`python:3.13-slim-trixie`), `gosu` auf 1.17;
  Healthcheck in Exec-Form
- `.env.example` dokumentiert `LOG_FILE`
- Die CI prüft YAML (yamllint), das Dockerfile (hadolint), Jinja-Templates (djlint), Markdown
  (pymarkdown), JavaScript/CSS/HTML/SVG (Biome) und validiert die gerenderten Seiten
- Die Release-Pipeline stößt den Read-the-Docs-Build der Release-Doku selbst an (Versionen neu
  einlesen, aktivieren, `stable` neu bauen), damit die Doku nicht mehr davon abhängt, dass Read the
  Docs den Tag-Webhook empfängt
- Änderungsprotokoll auf Englisch und Deutsch in der Dokumentation

## [1.1.2] - 2026-12-06

### Geändert

- Alle Markdown-Dateien (README, Doku, Änderungsprotokoll, Richtlinien zu Mitwirkung und
  Sicherheit) bestehen markdownlint; die CI prüft Markdown bei jeder Änderung

Keine Änderungen an der Anwendung selbst.

## [1.1.1] - 2026-12-06

### Geändert

- Dokumentation: Markenfarben mit heller Kopfleiste, damit das Logo lesbar ist, größeres Logo;
  Links zeigen auf die Doku des neuesten Releases (`/stable/`)

Keine Änderungen an der Anwendung selbst.

## [1.1.0] - 2026-12-06

### Hinzugefügt

- Dashboard-Statistiken: Summen für hochgeladene, übersprungene, fehlgeschlagene und endgültig
  fehlgeschlagene Dokumente sowie ein Upload-Diagramm über 14 Tage (#5)
- Dokumentenseite (`/documents`): Liste aller verarbeiteten Dokumente mit Seitenaufteilung,
  Status, Live-Suche nach Rechnungsnummer und direktem Link zum Dokument in Paperless-ngx (#6)
- CSV-Export der vollständigen Sync-Historie (`/api/export/sync-history.csv`, Schaltfläche
  „Export CSV“ auf der Dokumentenseite), formatiert für deutsche Tabellenprogramme (#7)
- Dokumentation für Anwender, Administratoren und Entwickler auf Englisch und Deutsch unter
  <https://docs.papersync.furch-services.de> (#46)

### Geändert

- Das Docker-Image-Tag `latest` zeigt jetzt nur noch auf das neueste Release; der Branch `main`
  wird als `edge` veröffentlicht. Nutzer von `latest` (auch das Unraid-Template) bekommen
  Änderungen und Datenbank-Migrationen erst mit dem nächsten Release.
- Nicht angemeldete Anfragen an `/api/*` erhalten `401` statt einer Weiterleitung auf `/login`;
  Seiten leiten weiterhin um
- Abhängigkeiten aktualisiert: uvicorn 0.55.0, httpx 0.29.0, pydantic-settings 2.16.4,
  argon2-cffi 25.1.0, tenacity 9.2.1, pytest 9.2.0
- Die CI prüft den Code-Stil mit Ruff; das Release-Tag muss zur App-Version passen

### Behoben

- `/health` und die API-Doku meldeten Version 1.0.0 statt der installierten Version
- Log-Seite: Suchen mit `&` oder `#` gingen beim Blättern verloren
- Die Build-Validierung in der CI prüfte das Image `latest` statt des im Lauf gebauten Images

### Sicherheit

- `cryptography` 49.0.0 → 51.0.0: behebt CVE-2026-69247 (Bleichenbacher-Orakel bei der
  PKCS#7-Entschlüsselung). PaperSync nutzt die betroffene Funktion nicht, die verwundbare Version
  wird aber nicht mehr ausgeliefert
- Subresource-Integrity-Hashes für alle CDN-Dateien (Bootstrap, Bootstrap Icons, HTMX, Chart.js)

## [1.0.2] - 2026-07-08

### Tests

- Integrationstests für Login/Logout und die zentralen Auth-Funktionen (`check_credentials`,
  `verify_session_token`, `revoke_session_token`)
- Unit-Tests für den Scheduler (`start`, `stop`, `reschedule`, `get_status`) und `_sync_job`
  (Erfolg und Fehlerbehandlung)
- Fixture `anon_client` für Tests ohne Anmeldung
- Testabdeckung von 86 % auf 92 % erhöht

## [1.0.1] - 2026-07-08

### Hinzugefügt

- Dependabot-Konfiguration für automatische Updates von Abhängigkeiten (pip, Docker, GitHub
  Actions), wöchentlich montags

### Sicherheit

- `python-multipart` 0.0.20 → 0.0.32: behebt 6 CVEs, u. a. Denial-of-Service über unbegrenzte
  Multipart-Header, quadratisches Parsen von Query-Strings, große Preamble/Epilogue-Daten,
  beliebiges Schreiben von Dateien, Speicherpufferung bei negativer Content-Length und
  Parameter-Smuggling über RFC 2231/5987
- `cryptography` 45.0.3 → 49.0.0: behebt 3 CVEs, u. a. verwundbares OpenSSL in den Wheels,
  Pufferüberlauf bei nicht zusammenhängenden Puffern und einen Subgroup-Angriff wegen fehlender
  Prüfung bei SECT-Kurven
- `pytest` 8.3.5 → 9.1.1: behebt unsichere tmpdir-Behandlung
- Passwort-Hashing von SHA-256 auf Argon2 umgestellt, um Brute-Force-Angriffe auf gespeicherte
  Zugangsdaten zu verhindern (CWE-327, CWE-328, CWE-916)
- Expliziter `permissions`-Block mit minimalen Rechten im GitHub-Actions-Workflow, unabhängig von
  den Repository-Voreinstellungen

## [1.0.0] - 2026-05-30

### Hinzugefügt

- Erstes Release: überträgt versendete Rechnungen aus Papierkram nach Paperless-ngx
- Passwortgeschützte Weboberfläche mit Statusanzeige, manuellem Sync, Testlauf und Log-Ansicht
- Wiederholung fehlgeschlagener Uploads, einstellbar über `MAX_RETRIES`
- Sync-Statistiken im Dashboard
- Webhook zum Auslösen von außen über `POST /sync/trigger`
- Betrieb als einzelner Container mit SQLite, APScheduler und ohne externe Abhängigkeiten
- Docker-Image in der GitHub Container Registry
- Template für Unraid Community Applications
