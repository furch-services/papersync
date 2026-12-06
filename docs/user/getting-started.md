# Getting started

This guide is for people who use the PaperSync web UI. If you still need to install
PaperSync, see the [installation guide](../admin/installation.md) first.

## Log in

Open the PaperSync URL your administrator gave you and log in with the username and
password they set (`APP_USERNAME` / `APP_PASSWORD`).

!!! note "Sessions"
    A login stays valid for 8 hours. After that, or after the container restarts, you
    need to log in again. **Abmelden** in the top bar ends the session immediately.

## First-time setup

PaperSync needs access to both Papierkram and Paperless-ngx. Open **Einstellungen** in
the sidebar and fill in the three sections.

### Papierkram

- *API URL*: your Papierkram address, e.g. `https://meinunternehmen.papierkram.de`
- *API Key*: create one in Papierkram under **Einstellungen → API** (`/einstellungen/api`)

### Paperless-ngx

- *Base URL*: the address of your Paperless-ngx instance, e.g. `https://dms.example.com`
- *API Token*: create one in Paperless-ngx in your user profile

### Sync options

- *Polling-Intervall*: how often PaperSync checks for new invoices, in minutes
- *Standard-Tags*: Paperless tag IDs as a JSON array, e.g. `[5, 12]`
- *Standard-Dokumententyp* / *Standard-Korrespondent*: Paperless IDs applied to every upload

### Save

Click **Speichern**. API keys are stored encrypted. To keep an existing key, leave the
field empty when you save again.

!!! tip "Finding Paperless IDs"
    In Paperless-ngx, open a tag, document type or correspondent. The number in the
    address bar is its ID.

## Check the connection with a dry run

On the **Dashboard**, click **Testlauf**. PaperSync fetches your invoices and shows what
it *would* upload, without uploading anything. If that works, click **Jetzt
synchronisieren** or simply wait for the next scheduled run.
