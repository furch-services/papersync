# CI/CD & Releases

Die gesamte Automatisierung läuft über GitHub Actions in `.github/workflows/build.yml`.

## Pipeline

| Job | Wann | Was |
| --- | --- | --- |
| **SonarQube Scan** | jeder Push auf `main` / `feat/**`, Tags `v*`, Pull Requests | Führt die Tests mit Abdeckung aus, dann die Analyse in SonarQube Cloud (nur `main` und Pull Requests auf `main`, nicht aus Forks). Das Quality Gate muss bestanden werden |
| **Build and Publish Container** | nach dem Scan | Baut das Image; bei Pushes wird es nach `ghcr.io/furch-services/papersync` hochgeladen und das in diesem Lauf gebaute Image per Smoke-Test geprüft |
| **Create GitHub Release** | Tags `v*` | Erstellt das GitHub-Release |
| **Publish Release Docs** | Tags `v*` | Lässt Read the Docs die Versionen neu einlesen, die Tag-Version aktivieren und `stable` neu bauen (braucht das Secret `RTD_TOKEN`) |

Pull Requests bauen das Image, laden es aber nicht hoch. Der Workflow `docs.yml` baut beide
Sprachfassungen der Dokumentation mit `--strict`.

### Image-Tags

| Tag | Gesetzt für |
| --- | --- |
| `latest` | Release-Tags `vX.Y.Z` |
| `X.Y.Z`, `X.Y` | Release-Tags `vX.Y.Z` |
| `edge` | Pushes auf `main` |
| `sha-<kurzer sha>` | jeden hochgeladenen Build |

Ein Merge auf `main` erreicht keine Nutzer von `latest` (z. B. das Unraid-Template); sie
bekommen Änderungen, einschließlich Datenbank-Migrationen, erst mit dem nächsten Release.

## Quality Gate

SonarQube Cloud (`sonar-project.properties`, Projektschlüssel `furch-services_PaperSync`) verlangt
für neuen Code:
keine neuen Befunde, Abdeckung ≥ 80 %, Duplikate ≤ 3 %. Zusätzlich läuft CodeQL.

## Dependabot

Wöchentliche Updates für pip, Docker und GitHub Actions (`.github/dependabot.yml`). Das
Python-Basis-Image ist auf 3.13 festgelegt; es werden nur Patch-Updates vorgeschlagen.

## Anzahl der Unterstützer

`.github/workflows/supporters.yml` läuft jeden Montag (oder manuell), zählt die Unterstützer auf
Buy Me a Coffee über deren API (`scripts/update_supporters.py`, Secret `BMC_TOKEN`) und öffnet
einen Pull Request, wenn sich die Zahl in der README geändert hat. Veröffentlicht wird nur die
Anzahl, keine Namen.

## Release erstellen

1. Version in `app/__init__.py` und `pyproject.toml` anheben.
2. Release in `CHANGELOG.md`, in die deutsche Übersetzung `docs-de/changelog.md` (ein Test
   prüft beide) und in die `<Changes>` von `unraid/papersync.xml` eintragen.
3. Auf `main` mergen, dann taggen und pushen:

    ```bash
    git tag v1.1.0
    git push origin v1.1.0
    ```

Das Image bekommt die Versions-Tags, und das GitHub-Release wird erstellt. Ein Release-Tag,
das nicht zur Version in `app/__init__.py` passt, lässt die CI abbrechen.
