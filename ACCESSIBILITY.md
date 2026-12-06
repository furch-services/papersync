# Accessibility

PaperSync should be usable by everyone, including people who use a screen reader, keyboard-only
navigation, zoom or high-contrast settings. This document describes what we aim for, where the
project stands today and how to report barriers.

## Goal

We aim for conformance with the [Web Content Accessibility Guidelines (WCAG)
2.2](https://www.w3.org/TR/WCAG22/), level **AA**, for:

- the PaperSync web UI (login, dashboard, documents, logs, settings)
- the documentation at <https://docs.papersync.furch-services.de>

## Status

PaperSync is **partially conformant** with WCAG 2.2 AA: some parts don't fully meet the standard
yet (see [Known issues](#known-issues)). No external audit has been carried out; the status is
based on automated checks and manual review by the maintainer.

The web UI is in German. The documentation is available in English and German.

### What is in place

- Every page declares its language (`<html lang="de">`) and has a descriptive title
- All form fields on the login and settings pages have linked labels; the login form supports
  password managers (`autocomplete`) and doesn't move focus automatically
- Semantic structure: landmarks for header and navigation with `aria-label`, a `<search>` region,
  tables with header cells, alerts with `role="alert"`
- Logo and favicon carry a text alternative (`<title>`)
- All functions work without a mouse; focus indicators come from Bootstrap's defaults
- Rendered pages are valid HTML (Nu HTML Checker)

### How we check

Every pull request runs:

- **Biome** with its accessibility rules (labels, alternative text, semantic elements, no
  `autofocus`) on templates, static files and rendered pages
- the **Nu HTML Checker** on all rendered pages (`scripts/render_pages.py`)

Automated tools find only part of the possible barriers. Changes to the UI should also be tried
with the keyboard and a screen reader.

## Known issues

| Issue | Affected | WCAG |
| --- | --- | --- |
| The brand blue `#2f84ff` with white text (primary buttons, active navigation) and as link colour on white reaches a contrast ratio of about 3.6:1; normal text needs 4.5:1 | Web UI, documentation | 1.4.3 Contrast (Minimum) |
| The upload chart on the dashboard has no text alternative; the numbers are only shown graphically | Web UI dashboard | 1.1.1 Non-text Content |
| Areas updated automatically (recent log entries every 30 seconds, live search results) are not announced to screen readers (no `aria-live`) | Web UI dashboard, documents | 4.1.3 Status Messages |
| Decorative icons (Bootstrap Icons) are not explicitly hidden from assistive technology (`aria-hidden`) | Web UI | 1.1.1 Non-text Content |
| There is no "skip to content" link | Web UI | 2.4.1 Bypass Blocks |

We plan to fix these issues; progress is tracked in GitHub issues with the `accessibility` label.

## Reporting a barrier

If something in PaperSync or its documentation is hard or impossible to use for you, please tell
us. We treat accessibility barriers as bugs.

- Open an issue with the [accessibility template](../../issues/new?template=accessibility.yml)
- or write to **Maximilian Furch** at **<github@furch-services.de>** if you'd rather not report
  publicly

Helpful details: the page or function, what you tried to do, what happened, and the assistive
technology, browser and operating system you used.

We aim to respond within **5 working days** and to fix barriers in the web UI in one of the next
releases.

## Third-party components

The web UI uses Bootstrap, Bootstrap Icons, HTMX and Chart.js; the documentation uses MkDocs
Material and Read the Docs. Barriers caused by these components are reported upstream where
possible.
