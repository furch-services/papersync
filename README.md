<div align="center">
  <img src="app/static/img/logo.svg" alt="PaperSync" width="300">
  <p><em>Your invoices, filed automatically.</em></p>

  [![Quality Gate Status](https://sonarqube.furch-services.de/api/project_badges/measure?project=PaperSync&metric=alert_status&token=sqb_13d28642f6f40efc5e6c534261cc5da4b243dce7)](https://sonarqube.furch-services.de/dashboard?id=PaperSync)
  [![Coverage](https://sonarqube.furch-services.de/api/project_badges/measure?project=PaperSync&metric=coverage&token=sqb_13d28642f6f40efc5e6c534261cc5da4b243dce7)](https://sonarqube.furch-services.de/dashboard?id=PaperSync)
  [![Security Rating](https://sonarqube.furch-services.de/api/project_badges/measure?project=PaperSync&metric=software_quality_security_rating&token=sqb_13d28642f6f40efc5e6c534261cc5da4b243dce7)](https://sonarqube.furch-services.de/dashboard?id=PaperSync)
  [![Maintainability Rating](https://sonarqube.furch-services.de/api/project_badges/measure?project=PaperSync&metric=software_quality_maintainability_rating&token=sqb_13d28642f6f40efc5e6c534261cc5da4b243dce7)](https://sonarqube.furch-services.de/dashboard?id=PaperSync)
</div>

---

Automatically syncs sent invoices from [Papierkram](https://www.papierkram.de) to
[Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx). Runs as a single self-hosted
container behind a reverse proxy — no separate workers, no message queues.

## Documentation

**Full documentation: [docs.papersync.furch-services.de](https://docs.papersync.furch-services.de/)**

Auch auf Deutsch: [Deutsche Dokumentation](https://docs.papersync.furch-services.de/de/stable/)

- [User guide](https://docs.papersync.furch-services.de/en/stable/user/getting-started/): dashboard,
  documents, CSV export, logs
- [Administrator guide](https://docs.papersync.furch-services.de/en/stable/admin/installation/):
  installation, configuration, reverse proxy, security, backup
- [Developer guide](https://docs.papersync.furch-services.de/en/stable/developer/architecture/):
  architecture, local setup, tests, releases

## What it does

- Polls the Papierkram API every N minutes for sent invoices (drafts are skipped)
- Downloads each invoice as PDF and uploads it to Paperless-ngx with configurable tags, document
  type and correspondent
- Prevents duplicate uploads and retries failed ones
- Password-protected web UI: dashboard with statistics, documents list, CSV export, logs, manual
  sync and dry run

## Quick start

```bash
docker network create internal
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"  # -> SECRET_KEY
```

`.env`:

```env
SECRET_KEY=<generated-key>
APP_USERNAME=admin
APP_PASSWORD=<your-password>
```

`docker-compose.yml`:

```yaml
services:
  papersync:
    image: ghcr.io/furch-services/papersync:latest
    restart: unless-stopped
    env_file: .env
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    networks:
      - internal

networks:
  internal:
    external: true
```

```bash
docker compose up -d
```

PaperSync listens on port `8000` inside the network. Put it behind your reverse proxy
([guide](https://docs.papersync.furch-services.de/en/stable/admin/reverse-proxy/)), log in and enter
your Papierkram and Paperless-ngx credentials under **Einstellungen**.

On **Unraid**, install PaperSync from Community Applications
([details](https://docs.papersync.furch-services.de/en/stable/admin/installation/#unraid)).

## Contributing

Contributions are welcome. See the [developer
guide](https://docs.papersync.furch-services.de/en/stable/developer/architecture/) and read these
before opening a PR:

- [CONTRIBUTING.md](CONTRIBUTING.md) — dev setup, architecture constraints, PR process
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — community standards
- [SECURITY.md](SECURITY.md) — how to report vulnerabilities
- [ACCESSIBILITY.md](ACCESSIBILITY.md) — accessibility goals, known issues, reporting barriers

## Maintainer

PaperSync is developed and maintained by **[Furch Services](https://furch-services.de)** —
IT-Dienstleister aus Norderstedt.

| | |
| --- | --- |
| **Name** | Maximilian Furch |
| **Company** | Furch Services |
| **Website** | [furch-services.de](https://furch-services.de) |
| **Contact** | [kontakt@furch-services.de](mailto:kontakt@furch-services.de) |
| **Location** | Norderstedt, Germany |

## License

[AGPL-3.0](LICENSE)
