# PaperSync

*Ihre Rechnungen, automatisch abgelegt.*

PaperSync überträgt versendete Rechnungen aus [Papierkram](https://www.papierkram.de) nach
[Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx). Es läuft als einzelner,
selbst gehosteter Container: keine separaten Worker, keine Message Queues, keine externe Datenbank.

## Was PaperSync macht

- Fragt die Papierkram-API alle paar Minuten nach versendeten Rechnungen ab (Entwürfe werden ignoriert)
- Lädt jede Rechnung als PDF herunter und lädt sie mit Ihren Tags, Ihrem Dokumenttyp und
  Korrespondenten in Paperless-ngx hoch
- Merkt sich, was bereits hochgeladen wurde, damit nichts doppelt hochgeladen wird
- Wiederholt fehlgeschlagene Uploads und gibt nach einer einstellbaren Anzahl Versuchen auf
- Führt immer nur einen Sync gleichzeitig aus und löscht alte Log-Einträge nach einer
  einstellbaren Anzahl Tage
- Bietet eine passwortgeschützte Weboberfläche mit Dashboard, Statistiken, einer Liste aller
  synchronisierten Dokumente, CSV-Export und Logs

## Wo Sie anfangen

<div class="grid cards" markdown>

- :material-account-outline: **Ich nutze PaperSync**

    Anmelden, Sync-Status prüfen, Dokumente finden und exportieren.

    [Anwenderhandbuch](user/getting-started.md)

- :material-server-outline: **Ich betreibe PaperSync**

    Installieren, konfigurieren, hinter einen Reverse Proxy stellen, sichern.

    [Administratorhandbuch](admin/installation.md)

- :material-code-braces: **Ich möchte mitentwickeln**

    Architektur, lokale Einrichtung, Tests, Migrationen und Release-Prozess.

    [Entwicklerhandbuch](developer/architecture.md)

</div>

## Auf einen Blick

| | |
| --- | --- |
| **Bereitstellung** | Ein Docker-Container (`ghcr.io/furch-services/papersync`) |
| **Datenhaltung** | SQLite in einem eingebundenen Volume |
| **Technik** | Python 3.13, FastAPI, SQLAlchemy, Alembic, APScheduler, Jinja2, HTMX |
| **Lizenz** | [AGPL-3.0](https://github.com/furch-services/papersync/blob/main/LICENSE) |
| **Maintainer** | [Furch Services](https://furch-services.de) |
