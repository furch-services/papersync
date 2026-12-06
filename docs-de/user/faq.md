# Häufige Fragen

**Eine Rechnung fehlt in Paperless-ngx. Warum?**
PaperSync überträgt nur *versendete* Rechnungen (Papierkram-Status `unpaid`, `open`, `paid`,
`overdue`). Entwürfe werden übersprungen. Prüfen Sie den Status der Rechnung in Papierkram
und suchen Sie sie dann unter **Dokumente** und in den **Logs**.

**Kann ich eine Rechnung erneut hochladen?**
Nicht über die Oberfläche. PaperSync lädt ein Dokument bewusst nie zweimal hoch. Wenden Sie
sich an Ihre Administration, falls ein erneuter Upload wirklich nötig ist.

**Ein Dokument ist „Endgültig fehlgeschlagen“. Was nun?**
Die Logs zeigen, warum jeder Versuch fehlgeschlagen ist. Sobald die Ursache behoben ist
(z. B. ein falscher API-Token), kann Ihre Administration das Dokument zurücksetzen, damit es
erneut versucht wird.

**Warum muss ich mich erneut anmelden?**
Sitzungen gelten 8 Stunden und enden, wenn der Container neu startet.

**Ändert der Testlauf etwas?**
Nein. Er liest nur aus Papierkram und zeigt, was hochgeladen würde.
