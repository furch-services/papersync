# Erste Schritte

Diese Anleitung richtet sich an alle, die die Weboberfläche von PaperSync nutzen. Falls
PaperSync noch nicht installiert ist, lesen Sie zuerst die [Installationsanleitung](../admin/installation.md).

## Anmelden

Öffnen Sie die PaperSync-Adresse, die Sie von Ihrer Administration bekommen haben, und melden
Sie sich mit dem dort festgelegten Benutzernamen und Passwort an (`APP_USERNAME` / `APP_PASSWORD`).

!!! note "Sitzungen"
    Eine Anmeldung gilt 8 Stunden. Danach, oder nach einem Neustart des Containers, müssen
    Sie sich erneut anmelden. **Abmelden** in der oberen Leiste beendet die Sitzung sofort.

## Ersteinrichtung

PaperSync braucht Zugriff auf Papierkram und auf Paperless-ngx. Öffnen Sie **Einstellungen**
in der Seitenleiste und füllen Sie die drei Bereiche aus.

### Papierkram

- *API URL*: Ihre Papierkram-Adresse, z. B. `https://meinunternehmen.papierkram.de`
- *API Key*: in Papierkram unter **Einstellungen → API** (`/einstellungen/api`) erstellen

### Paperless-ngx

- *Base URL*: die Adresse Ihrer Paperless-ngx-Instanz, z. B. `https://dms.example.com`
- *API Token*: in Paperless-ngx in Ihrem Benutzerprofil erstellen

### Sync-Optionen

- *Polling-Intervall*: wie oft PaperSync nach neuen Rechnungen sucht, in Minuten
- *Standard-Tags*: Paperless-Tag-IDs als JSON-Array, z. B. `[5, 12]`
- *Standard-Dokumententyp* / *Standard-Korrespondent*: Paperless-IDs, die jedem Upload
  zugewiesen werden

### Speichern

Klicken Sie auf **Speichern**. API-Schlüssel werden verschlüsselt gespeichert. Um einen
vorhandenen Schlüssel zu behalten, lassen Sie das Feld beim erneuten Speichern leer.

!!! tip "Paperless-IDs finden"
    Öffnen Sie in Paperless-ngx einen Tag, Dokumenttyp oder Korrespondenten. Die Zahl in der
    Adresszeile ist die ID.

## Verbindung mit einem Testlauf prüfen

Klicken Sie im **Dashboard** auf **Testlauf**. PaperSync ruft Ihre Rechnungen ab und zeigt,
was hochgeladen *würde*, ohne etwas hochzuladen. Wenn das klappt, klicken Sie auf **Jetzt
synchronisieren** oder warten einfach auf den nächsten geplanten Lauf.
