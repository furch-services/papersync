# PaperSync

*Your invoices, filed automatically.*

PaperSync syncs sent invoices from [Papierkram](https://www.papierkram.de) to
[Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx). It runs as a single
self-hosted container: no separate workers, no message queues, no external database.

## What it does

- Polls the Papierkram API every few minutes for sent invoices (drafts are ignored)
- Downloads each invoice as PDF and uploads it to Paperless-ngx with your tags,
  document type and correspondent
- Remembers what it has uploaded, so nothing is uploaded twice
- Retries failed uploads and gives up after a configurable number of attempts
- Runs one sync at a time and deletes old log entries after a configurable number of days
- Offers a password-protected web UI with dashboard, statistics, a list of all synced
  documents, CSV export and logs

## Where to start

<div class="grid cards" markdown>

- :material-account-outline: **I use PaperSync**

    Log in, check the sync status, find documents and export them.

    [User guide](user/getting-started.md)

- :material-server-outline: **I run PaperSync**

    Install, configure, put it behind a reverse proxy, back it up.

    [Administrator guide](admin/installation.md)

- :material-code-braces: **I want to contribute**

    Architecture, local setup, tests, migrations and the release process.

    [Developer guide](developer/architecture.md)

</div>

## At a glance

| | |
| --- | --- |
| **Deployment** | One Docker container (`ghcr.io/furch-services/papersync`) |
| **Storage** | SQLite in a mounted volume |
| **Stack** | Python 3.13, FastAPI, SQLAlchemy, Alembic, APScheduler, Jinja2, HTMX |
| **License** | [AGPL-3.0](https://github.com/furch-services/papersync/blob/main/LICENSE) |
| **Maintainer** | [Furch Services](https://furch-services.de) |
