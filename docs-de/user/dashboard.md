# Dashboard

Das Dashboard ist die Startseite nach der Anmeldung.

## Aktionen

| Schaltfläche | Funktion |
| --- | --- |
| **Testlauf** | Probelauf: zeigt die Rechnungen, die hochgeladen würden, lädt aber nichts hoch |
| **Jetzt synchronisieren** | Startet sofort einen Sync, unabhängig vom Zeitplan |

## Statuskarten

| Karte | Bedeutung |
| --- | --- |
| **Scheduler** | Ob die automatische Synchronisierung läuft und wann der nächste Lauf ansteht |
| **Letzter Sync** | Zeitpunkt des letzten erfolgreichen Syncs |
| **Hochgeladen (gesamt)** | Bisher nach Paperless-ngx hochgeladene Dokumente |
| **Letzter Fehler** | Der letzte Fehler, falls vorhanden, mit Zeitpunkt |

## Statistiken

- **Hochgeladen / Übersprungen / Fehler (gesamt)**: Summen über alle Syncs. *Übersprungen*
  heißt: Ein Dokument war schon hochgeladen oder ist endgültig fehlgeschlagen.
- **Uploads — letzte 14 Tage**: Uploads pro Tag als Balkendiagramm. Die Tage werden in UTC gezählt.

## Immer nur ein Sync gleichzeitig

Klicken Sie auf **Jetzt synchronisieren** oder **Testlauf**, während schon ein Sync läuft
(z. B. ein geplanter), startet PaperSync keinen zweiten und zeigt
„Es läuft bereits eine Synchronisation“. Warten Sie, bis er fertig ist, und versuchen Sie es
erneut.

## Letzte Log-Einträge

Die zehn neuesten Log-Einträge, automatisch alle 30 Sekunden aktualisiert. **Alle anzeigen**
öffnet die vollständige [Log-Seite](logs.md).
