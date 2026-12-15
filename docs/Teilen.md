# Vom Highlight zur Freigabe

## Im öffentlichen Player

```bash
python3 dadflix.py serve "$HOME/DADFLIX-Demo/DADFLIX" --share signal
```

Damit bietet **Ein Signal** eine Übergabe an. Weitere Titel lassen sich einzeln mit einem weiteren `--share` auswählen. Ohne diese Option bleibt der Teilen-Knopf aus. Der Server bleibt an die lokale Adresse gebunden.

Der [Player](../web/app.js) prüft beim Klick, ob der Browser Dateien an das System weiterreichen kann. Bei unterstützten MP4-Dateien bis 64 MiB öffnet sich die [Teilen-Auswahl](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/share). Ansonsten kann die Datei gespeichert werden. Die Auswahl des Zielkontos und das tatsächliche Absenden liegen beim Benutzer. Ein erfolgreicher Dialog ist kein Veröffentlichungsnachweis. Ein Highlight ist eine Schnittmarke und verleiht keine Rechte.

## Ein Klick im persönlichen Familienbetrieb

Die lokale Redaktion ist separat eingerichtet. Ein Klick im entsperrten Verwaltungsprofil erteilt den Auftrag. Ein Serienauftrag wird in eine geordnete Liste der erlaubten Folgen aufgelöst. Die folgende Folge von Prüfungen beschreibt die Anforderungen für einen eigenen Anschluss.

| Zustand | Erforderlicher Nachweis | Bei einem Problem |
|---|---|---|
| Vorgemerkt | Titel-ID, Fassung, Prüfsumme, Zeitpunkt und freigebendes Profil | Dubletten zusammenführen |
| In Prüfung | Sichtbarkeit, Zustimmung, Musikrechte, Bild und Ton, korrekte Untertitel und Enden | Anhalten und Grund zeigen |
| Paket fertig | Eigenes Vorschaubild, Titel, Beschreibung, Kapitel, Zielgruppe, Sprache, Untertitel, gegebenenfalls Einblendung oder Quiz | Fehlende Bestandteile ergänzen |
| Geplant | Richtiger Kanal, Plattform-ID, Zeitzone, bestätigter Termin | Vor Wiederholung vorhandene Uploads prüfen |
| Erschienen | Sichtbarkeit, Link, Bildqualität und Ton auf der Plattform | Status protokollieren und verantwortliche Person informieren |

Der lokale Tageslauf sieht um 10 Uhr in Chrome nach offenen Aufträgen. Der nächste freie Termin ist Mittwoch oder Sonntag um 18 Uhr in `Europe/Berlin`. Pro Termin ist ein Titel vorgesehen. Bei bestandener Prüfung gilt die erste Freigabe. Ein Kalenderhinweis kann zur Sichtung dienen. Der Zeitplan wird in [YouTube Studio](https://support.google.com/youtube/answer/1270709?hl=de) kontrolliert. Für Shorts die [Untertitel](https://support.google.com/youtube/answer/2734796?hl=de) prüfen und zusätzlich auf einem kleinen Bildschirm abspielen.

Eine geänderte Fassung benötigt eine erneute Rechteprüfung. Bei Widerruf lokale Aufträge sperren und bereits extern geplante oder sichtbare Beiträge separat kontrollieren. Nach einem und sieben Tagen Kommentare ordnen, Fragen und Auffälligkeiten markieren und Antworten entwerfen. Antworten bleiben Entwürfe. Konten, Sitzungscookies, Kalenderdaten und der persönliche Automationsdienst gehören nicht zum öffentlichen Download.
