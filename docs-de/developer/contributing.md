# Mitwirken

Beiträge sind willkommen. Bevor Sie anfangen, lesen Sie:

- [CONTRIBUTING.md](https://github.com/furch-services/papersync/blob/main/CONTRIBUTING.md):
  Einrichtung, Vorgaben, PR-Ablauf
- [CODE_OF_CONDUCT.md](https://github.com/furch-services/papersync/blob/main/CODE_OF_CONDUCT.md)
- [SECURITY.md](https://github.com/furch-services/papersync/blob/main/SECURITY.md):
  Sicherheitslücken vertraulich melden
- [ACCESSIBILITY.md](https://github.com/furch-services/papersync/blob/main/ACCESSIBILITY.md):
  Ziele zur Barrierefreiheit, bekannte Mängel, Barrieren melden (auf Englisch)

## Architekturvorgaben

- Keine neue Infrastruktur: kein Redis, RabbitMQ, Celery, PostgreSQL, React, Vue oder Node.js
- Der Scheduler bleibt im Prozess (APScheduler)
- Standardmäßig SQLite
- Das Docker-Image muss immer baubar sein

## Pull Requests

- Bei größeren Änderungen zuerst ein Issue eröffnen
- Ein Thema pro PR, mit Tests; CI und SonarQube-Quality-Gate müssen bestehen
- [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `chore:`,
  …
- Commits abzeichnen (`git commit -s`, [Developer Certificate of Origin](https://developercertificate.org/))
- Dokumentationsänderungen immer auf Englisch (`docs/`) und Deutsch (`docs-de/`)
- Beiträge stehen unter der AGPL-3.0
