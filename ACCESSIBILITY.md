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

PaperSync aims to conform with WCAG 2.2 AA. As no external audit has been carried out yet, we
state it as **partially conformant**: the status is based on automated checks and manual review
by the maintainer (see [Known issues](#known-issues)).

The web UI is in German. The documentation is available in English and German.

### What is in place

- Every page declares its language (`<html lang="de">`) and has a descriptive title
- A "Zum Inhalt springen" (skip to content) link is the first focusable element on every page
- All form fields on the login and settings pages have linked labels; the login form supports
  password managers (`autocomplete`) and doesn't move focus automatically
- Semantic structure: landmarks for header and navigation with `aria-label`, a `<search>` region,
  tables with header cells, alerts with `role="alert"`
- Text, buttons and links in the brand blue `#1765d1` reach at least 4.5:1 contrast (5.5:1 on
  white); the documentation uses a lighter blue in dark mode
- The upload chart on the dashboard has a text alternative (a data table for screen readers)
- Status messages are announced: sync and dry-run results, saved settings and the number of
  search results on the documents page (`role="status"`)
- Decorative icons are hidden from assistive technology; logo and favicon carry a text alternative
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
| The list of recent log entries on the dashboard refreshes every 30 seconds without being announced. This is intentional: announcing the whole list every 30 seconds would interrupt screen reader users; the full log is available on the Logs page | Web UI dashboard | 4.1.3 Status Messages |
| No external accessibility audit or test with assistive technology users has been carried out yet | Web UI, documentation | — |

Fixes are tracked in GitHub issues with the `accessibility` label.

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
