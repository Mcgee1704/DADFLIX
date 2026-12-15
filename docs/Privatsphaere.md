# Wer sieht was?

## Drei getrennte Bereiche

| Bereich | Was hineingehört | Wer Zugang braucht |
|---|---|---|
| Werkstatt | Originale, ungekürzte Gespräche, Schnittpläne, Notizen und Zwischendateien | Verantwortliche Person und gezielt beauftragte Werkzeuge |
| Wohnzimmer | Für die Anwesenden freigegebene Filme, Poster, Vorspänne und Katalog | Personen mit Zugang zum Gerät oder USB-Speicher |
| Öffentlichkeit | Eigener Code, künstliche Testbilder, geprüfte Messwerte und einzeln zur Veröffentlichung erlaubte Werke | Jeder |

Die wichtigste Prüfung findet vor dem Kopieren statt. Wer einen unverschlüsselten USB-Speicher in die Hand bekommt, kann die Dateien mit anderen Programmen öffnen. Ein ausgeblendeter Menüpunkt und eine Katalogsignatur verhindern das nicht. Die Signatur erkennt Änderungen am Katalog. Die TV-App prüft Dateigrößen. Für den vollständigen Abgleich der Medieninhalte `dadflix.py verify` am Rechner ausführen.

## Was die öffentliche Referenz tatsächlich schützt

Der [Renderer](../dadflix.py) berücksichtigt ausschließlich Einträge mit `"audience":"family"`. Er arbeitet außerhalb des Repositorys und entfernt übernommene Kapitel und Metadaten beim Schnitt. Jeder Titel, jede Beschreibung, jeder Untertitel und jedes Bild kann weiterhin sensible Informationen enthalten. Vor einer Weitergabe alles ansehen und anhören.

Der [lokale HTTP-Server](../server.py) bindet an die Loopback-Adresse und liefert nur vorgesehene Dateien aus. Er hat keine Benutzeranmeldung. Andere Benutzer desselben Rechners können bei laufendem Dienst ebenfalls zugreifen. Den Dienst nicht ungeprüft über einen Tunnel, Router oder Proxy freigeben. Liste und Fortschritt leben im jeweiligen Browser. Das Teilen-Flag steuert die Oberfläche. Es ist kein Kopierschutz.

## Persönliche Profile als Erweiterung

Das [Rollenmodell](../policy/zugriff.py) und seine [Tests](../policy/test_zugriff.py) sind separat ausführbar. Der öffentliche Demo-Server verwendet diese Regeln nicht. Für ein Familiennetz muss die Berechtigung vor jeder Auslieferung serverseitig geprüft werden.

- Gerät koppeln, Profil erlauben, Verwaltung mit PIN schützen. Ein Gast darf sich keine zusätzliche Rolle über eine Formularangabe verschaffen.
- Vor Suche, Vorschau, Empfehlungen, Untertiteln, Fortschritt, vollständiger Datei und jedem Bytebereich dieselbe Entscheidung anwenden. Leere Staffeln und Serien verbergen.
- Bei einer Sperre ausstehende Aufträge prüfen, Sitzungen und Zwischenspeicher aktualisieren und Offline-Kopien zurückholen. Ein ausgeschaltetes Gerät empfängt keinen sofortigen Widerruf.
- Passwortdateien, Schlüssel, private APKs, Protokolle mit Titeln, echte Screenshots und Versionsgeschichte der Werkstatt bleiben lokal. Für öffentliche Abbildungen die generierte Demo verwenden.

[Zur Freigabe für soziale Netzwerke](Teilen.md) · [Zurück zur Dokumentation](../README.md)
