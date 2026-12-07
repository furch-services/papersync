# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.7] - 2026-12-07

### Added

- Setting "Logs aufbewahren (Tage)": log entries older than the configured number of days
  (default 30, `0` keeps everything) are deleted once a day and when the settings are saved

### Fixed

- Only one sync runs at a time. A scheduled run, the dashboard button, the test run or the
  webhook no longer start a second sync while one is running; the webhook answers
  `409 Conflict` in that case
- The log page shows a compact page navigation instead of one link per page, which overflowed
  the layout with many log entries

## [1.1.6] - 2026-12-07

### Fixed

- Paperless uploads failed with `406 Not Acceptable` on current Paperless-ngx servers, which only
  accept API versions 9 and 10. PaperSync now requests API version 9.
- Invoices with default tags were uploaded to Paperless twice; each invoice is now sent once.

## [1.1.5] - 2026-12-06

### Added

- `ACCESSIBILITY.md` with goals (WCAG 2.2 AA), status, known issues and how to report barriers;
  issue template for accessibility problems

### Fixed

- Accessibility: brand blue darkened to `#1765d1` for sufficient contrast (5.5:1 instead of 3.6:1),
  skip link to the main content, text alternative for the dashboard chart, status messages
  announced to screen readers (sync results, saved settings, search result count), decorative
  icons hidden from assistive technology

## [1.1.4] - 2026-12-06

### Changed

- Dependencies updated: FastAPI 0.165.1 (with Starlette 1.10), SQLAlchemy 2.1.9, Alembic 1.20.1,
  python-multipart 0.0.34
- `alembic.ini` uses the current `path_separator` option

## [1.1.3] - 2026-12-06

### Fixed

- Accessibility: every form field on the login and settings pages has a linked label; the login
  page no longer moves focus automatically and supports password managers (`autocomplete`)
- Logo and favicon carry a title for screen readers
- The documents search uses the semantic `<search>` element

### Changed

- Dashboard chart script moved from the template to `app/static/js/dashboard.js`; HTMX attributes
  use the valid `data-hx-*` form, so all rendered pages pass the Nu HTML Checker
- Inline styles replaced by CSS classes; no `!important`
- Docker base image pinned to Debian trixie (`python:3.13-slim-trixie`) and `gosu` to 1.17;
  healthcheck in exec form
- `.env.example` documents `LOG_FILE`
- CI lints YAML (yamllint), the Dockerfile (hadolint), Jinja templates (djlint), Markdown
  (pymarkdown), JavaScript/CSS/HTML/SVG (Biome) and validates the rendered pages
- Release pipeline triggers the Read the Docs build of the release docs itself (version sync,
  activation, `stable` rebuild), so docs no longer depend on Read the Docs receiving the tag webhook
- Changelog in English and German in the documentation

## [1.1.2] - 2026-12-06

### Changed

- All Markdown files (README, docs, changelog, contributing and security guides) pass markdownlint;
  CI checks Markdown on every change

No changes to the application itself.

## [1.1.1] - 2026-12-06

### Changed

- Documentation: brand colours with a light header so the logo is readable, larger logo, links point
  to the docs of the newest release (`/stable/`)

No changes to the application itself.

## [1.1.0] - 2026-12-06

### Added

- Dashboard statistics: totals for uploaded, skipped, failed and permanently failed documents and a
  14-day upload chart (#5)
- Documents page (`/documents`): paginated list of all processed documents with status, live search
  by invoice number and a direct link to each document in Paperless-ngx (#6)
- CSV export of the full sync history (`/api/export/sync-history.csv`, "Export CSV" button on the
  documents page), formatted for German spreadsheet apps (#7)
- Documentation for users, administrators and developers in English and German at
  <https://docs.papersync.furch-services.de> (#46)

### Changed

- Docker image tag `latest` now points to the newest release only; the `main` branch is published as
  `edge`. Users on `latest` (including the Unraid template) get changes and database migrations with
  the next release.
- Unauthenticated requests to `/api/*` return `401` instead of redirecting to `/login`; pages still
  redirect
- Dependencies updated: uvicorn 0.55.0, httpx 0.29.0, pydantic-settings 2.16.4, argon2-cffi 25.1.0,
  tenacity 9.2.1, pytest 9.2.0
- CI checks code style with Ruff; the release tag must match the app version

### Fixed

- `/health` and the API docs reported version 1.0.0 instead of the installed version
- Logs page: searches containing `&` or `#` broke when changing pages
- Build validation in CI checked the `latest` image instead of the image built in the run

### Security

- Updated `cryptography` 49.0.0 → 51.0.0: fixes CVE-2026-69247 (Bleichenbacher oracle in PKCS#7
  decryption). PaperSync doesn't use the affected function, but the vulnerable version is no longer
  shipped
- Subresource Integrity hashes for all CDN assets (Bootstrap, Bootstrap Icons, HTMX, Chart.js)

## [1.0.2] - 2026-07-08

### Tests

- Added integration tests for login/logout endpoints and core auth functions (`check_credentials`,
  `verify_session_token`, `revoke_session_token`)
- Added unit tests for scheduler running paths (`start`, `stop`, `reschedule`, `get_status`) and
  `_sync_job` (success and exception handling)
- Added `anon_client` fixture for unauthenticated route testing
- Increased test coverage from 86% to 92%

## [1.0.1] - 2026-07-08

### Added

- Dependabot configuration for automated dependency updates (pip, Docker, GitHub Actions), running
  weekly on Mondays

### Security

- Updated `python-multipart` 0.0.20 → 0.0.32: resolves 6 CVEs including denial-of-service via
  unbounded multipart part headers, quadratic querystring parsing, large preamble/epilogue data,
  arbitrary file write, negative Content-Length memory buffering, and parameter smuggling via RFC
  2231/5987
- Updated `cryptography` 45.0.3 → 49.0.0: resolves 3 CVEs including vulnerable OpenSSL included in
  wheels, buffer overflow with non-contiguous buffers, and subgroup attack due to missing validation
  for SECT curves
- Updated `pytest` 8.3.5 → 9.1.1: resolves vulnerable tmpdir handling
- Replaced SHA-256 password hashing with Argon2 to prevent brute-force attacks on stored credentials
  (CWE-327, CWE-328, CWE-916)
- Added explicit least-privilege `permissions` block to GitHub Actions workflow to enforce principle
  of least privilege regardless of repository defaults

## [1.0.0] - 2026-05-30

### Added

- Initial release: synchronizes sent invoices from Papierkram to Paperless-ngx
- Password-protected web dashboard with status monitoring, manual sync, dry-run mode, and log viewer
- Retry mechanism for failed document uploads with configurable `MAX_RETRIES`
- Sync statistics on the dashboard
- Webhook endpoint for external trigger via `POST /sync/trigger`
- Single-container deployment with SQLite, APScheduler, and no external dependencies
- Docker image published to GitHub Container Registry
- Unraid community template
