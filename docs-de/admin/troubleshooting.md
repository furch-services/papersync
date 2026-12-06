# Fehlerbehebung

**Es werden keine Rechnungen synchronisiert.**
Starten Sie im Dashboard einen **Testlauf** und prüfen Sie die **Logs**. Häufige Ursachen:
falsche Papierkram-API-URL oder falscher Schlüssel, oder die Rechnungen sind noch Entwürfe
(nur `unpaid`, `open`, `paid`, `overdue` werden übertragen).

**„Settings not configured — aborting sync“ in den Logs.**
Papierkram API URL und Paperless Base URL müssen beide unter **Einstellungen** gesetzt sein.

**„Failed to decrypt credentials“.**
`SECRET_KEY` hat sich geändert, seit die Zugangsdaten gespeichert wurden. Geben Sie API-Key
und Token neu ein oder stellen Sie den alten Schlüssel wieder her.

**Die Anmeldung klappt, aber ich lande wieder auf der Anmeldeseite.**
Das Sitzungs-Cookie ist in Produktion nur über HTTPS gültig. Rufen Sie PaperSync über Ihren
HTTPS-Proxy auf, siehe [Reverse Proxy](reverse-proxy.md#https-und-cookies).

**Nach einem Neustart müssen sich alle neu anmelden.**
Das ist so gewollt: Sitzungen überstehen keinen Neustart des Containers.

**Der Container startet nicht, Berechtigungsfehler bei `/app/logs` oder `/app/data`.**
Das Entrypoint-Skript korrigiert beim Start die Besitzrechte der eingebundenen Verzeichnisse.
Bleibt der Fehler, prüfen Sie, ob die Host-Verzeichnisse existieren und der Docker-Host
`chown` darauf erlaubt.

**`Too Many Requests` von Papierkram.**
Erhöhen Sie das Polling-Intervall.

**Dokumente bleiben auf „Wartet auf Paperless“.**
PaperSync fragt Paperless-ngx bei jedem Sync nach dem Ergebnis. Ändert sich nichts, prüfen Sie
die Aufgabenliste in Paperless-ngx auf eine fehlgeschlagene Verarbeitung, z. B. ein Duplikat.

**Weiterhin ratlos?**
Eröffnen Sie ein [Issue](https://github.com/furch-services/papersync/issues) mit der
PaperSync-Version (`/health`), den Schritten zum Nachstellen und den relevanten Log-Zeilen,
ohne API-Schlüssel.
