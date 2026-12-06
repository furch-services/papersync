# Contributing

Contributions are welcome. Before you start, read:

- [CONTRIBUTING.md](https://github.com/furch-services/papersync/blob/main/CONTRIBUTING.md): setup,
  constraints, PR process
- [CODE_OF_CONDUCT.md](https://github.com/furch-services/papersync/blob/main/CODE_OF_CONDUCT.md)
- [SECURITY.md](https://github.com/furch-services/papersync/blob/main/SECURITY.md): report
  vulnerabilities privately
- [ACCESSIBILITY.md](https://github.com/furch-services/papersync/blob/main/ACCESSIBILITY.md):
  accessibility goals, known issues, reporting barriers

## Architecture constraints

- No new infrastructure: no Redis, RabbitMQ, Celery, PostgreSQL, React, Vue or Node.js
- The scheduler stays in-process (APScheduler)
- SQLite by default
- The Docker image must always build

## Pull requests

- Open an issue first for larger changes
- One topic per PR, with tests; CI and the SonarQube quality gate must pass
- [Conventional commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `chore:`,
  …
- Sign off your commits (`git commit -s`, [Developer Certificate of Origin](https://developercertificate.org/))
- Update the documentation in English (`docs/`) and German (`docs-de/`)
- Contributions are licensed under AGPL-3.0
