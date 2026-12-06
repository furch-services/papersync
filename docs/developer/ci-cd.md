# CI/CD & releases

All automation runs on GitHub Actions in `.github/workflows/build.yml`.

## Pipeline

| Job | When | What |
| --- | --- | --- |
| **SonarQube Scan** | every push to `main` / `feat/**`, tags `v*`, pull requests | Runs the tests with coverage, then the SonarQube Cloud analysis (only `main` and pull requests to `main`, not from forks). The quality gate must pass |
| **Build and Publish Container** | after the scan | Builds the image; on pushes it pushes to `ghcr.io/furch-services/papersync` and smoke-tests the image built in this run |
| **Create GitHub Release** | tags `v*` | Creates the GitHub release |
| **Publish Release Docs** | tags `v*` | Makes Read the Docs sync versions, activate the tag version and rebuild `stable` (needs the `RTD_TOKEN` secret) |

Pull requests build the image but don't push it. The `docs.yml` workflow builds both
language versions of the documentation with `--strict`.

### Image tags

| Tag | Set for |
| --- | --- |
| `latest` | release tags `vX.Y.Z` |
| `X.Y.Z`, `X.Y` | release tags `vX.Y.Z` |
| `edge` | pushes to `main` |
| `sha-<short sha>` | every pushed build |

Merging to `main` doesn't reach users on `latest` (e.g. the Unraid template); they get
changes, including database migrations, only with the next release.

## Quality gate

SonarQube Cloud (`sonar-project.properties`, project key `furch-services_PaperSync`) requires for
new code:
no new issues, coverage ≥ 80%, duplication ≤ 3%. CodeQL runs in addition.

## Dependabot

Weekly updates for pip, Docker and GitHub Actions (`.github/dependabot.yml`). The Python
base image is pinned to 3.13; only patch updates are proposed.

## Supporter count

`.github/workflows/supporters.yml` runs every Monday (or manually), counts the Buy Me a Coffee
supporters via their API (`scripts/update_supporters.py`, secret `BMC_TOKEN`) and opens a pull
request when the number in the README changed. Only the count is published, no names.

## Releasing

1. Update the version in `app/__init__.py` and `pyproject.toml`.
2. Add the release to `CHANGELOG.md`, its German translation `docs-de/changelog.md` (a test
   checks both) and the `<Changes>` in `unraid/papersync.xml`.
3. Merge to `main`, then tag and push:

    ```bash
    git tag v1.1.0
    git push origin v1.1.0
    ```

The image gets the version tags, and the GitHub release is created. A release tag that
doesn't match the version in `app/__init__.py` makes CI fail.
