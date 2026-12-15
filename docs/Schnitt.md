# Wie eine Folge und ein Short entstehen

## Vor dem ersten Schnitt

Zuerst einen Satz schreiben, der sich am Ende beantworten lässt. Was versucht jemand, welche Schwierigkeit entsteht und woran erkennt man den Ausgang? Für die Eröffnung reicht oft ein unverwechselbares Geräusch oder eine Handlung. Ein eingesprochenes Begrüßungsintro kann entfallen. Interviews bleiben mit der notwendigen Frage oder einem kurzen Kontext erhalten. Pausen nur kürzen, wenn Bedeutung und Rhythmus bleiben. Kein Satz darf durch Umstellen eine neue Aussage bekommen.

Die Familienproduktion nutzte die lokalen Quellen, die Schnittbibliothek und getrennte Arbeitskopien. Die KI hielt Quellenzeit, Tonspur, erzählerischen Zweck und offene Fragen fest. Die [Anleitung für Agenten](../AGENTS.md) macht die redaktionelle Arbeit unabhängig vom gewählten Modell. Der öffentliche Renderer erwartet einen geprüften [Schnittplan](Schnellstart.md).

## Beispiel mit zwei Quellen

| Filmzeit in Sekunden | Quelldatei | Gewähltes Intervall |
|---|---|---|
| 0 bis 6 | licht.mp4 | 0 bis 6 |
| 6 bis 11 | mond.mp4 | 0,5 bis 5,5 |
| 11 bis 15 | licht.mp4 | 2 bis 6 |

Drückt jemand bei Sekunde 5 auf **Highlight**, nimmt der Renderer drei Sekunden Vorlauf und fünf Sekunden Nachlauf. Es ergibt sich das halboffene Fenster [2, 10). Die erste Quelle liefert vier Sekunden ab Sekunde 2. Die zweite beginnt auf dem 25-Hz-Raster bei Bild 13, also 0,52 Sekunden. Sie endet vor Bild 113. Das Ergebnis hat 200 Bilder. Beim Export werden überlappende Fenster aus maximal zwölf Marken zusammengeführt. **Marken** zeigt die Zeiten zum Übernehmen in den Plan. Die öffentliche Oberfläche schreibt keine neuen Dateien in die Werkstatt.

![Highlight im abspielbaren Beispielfilm](images/player.png)

Shorts werden mit 1080 × 1920 Pixeln gerendert. `focus` verteilt den horizontalen Beschnitt von links (0) bis rechts (1). Wechselt das Motiv die Seite, den Ausschnitt kontrollieren und gegebenenfalls den Plan aufteilen. Untertitel auf die neue Zeitachse setzen, Namen und Zeilenumbrüche überprüfen. Die [Filterdokumentation](https://www.ffmpeg.org/ffmpeg-filters.html) beschreibt Skalierung, Zuschnitt, LUT und Untertitel.

## Bild und Ton

Der [Renderer](../dadflix.py) berechnet für jede Einstellung die Bildzahl bei 25 Bildern pro Sekunde. Bei 48 kHz sind das 1.920 Samples pro Kanal und Bild. Bild und Ton werden getrennt zusammengefügt. Eine Quelle ohne Ton erhält Stille. `loudnorm` zielt im Einpassbetrieb auf −16 LUFS, maximal −1,5 dBTP und 11 LU Dynamik. Das sind Projektziele. Für eine verbindliche Abnahme die fertige Datei erneut messen und anhören. [EBU R 128](https://tech.ebu.ch/publications/r128) erläutert das Messprinzip.

Mehr als die Hälfte der Bildzeit mit mindestens 3.800 Pixeln Quellbreite führt bei Breitbild zu UHD. Sonst ist Full HD die Obergrenze. Rein kleinere Quellen bleiben kleiner. PQ und HLG vorab separat für SDR aufbereiten. H.264 mit CRF 18, maximal 40 oder 12 Mbit/s, GOP bis 25, AAC-Stereo mit 192 kbit/s und MP4-Faststart erleichtern den TV-Test. Eine optionale CUBE-LUT wird einmal vor den Untertiteln angewendet. Das automatisch erzeugte Bild bei 33 Prozent ist ein Kandidat für ein Plakat.

## Was zusätzlich im Familienprojekt lief

- Bei gedämpfter Sprache die Originalspur erhalten. Vergleich bei gleicher Lautheit, Hochpass um 100 Hz gegen Wind und vorsichtige Betonung zwischen 1,6 und 3,4 kHz. Für den RNNoise-Versuch auf 48 kHz wandeln, in 480er-Blöcken arbeiten und die lokal gemessenen 960 Samples Versatz ausgleichen. Einen neuen Lauf per Korrelation und Lippenbewegung prüfen. Unverständliche Wörter als solche kennzeichnen.
- Den [Bewegungsschätzer](../tools/motion.cpp) mit verkleinerten Graubildern versorgen. Bewegungen nur innerhalb einer Einstellung glätten. Bewusste Schwenks erhalten. Der Familienversuch beschränkte den Zoom auf etwa 3,7 Prozent. Bei unsicherem Fluss die Korrektur auslassen. Der öffentliche Helfer liefert Messwerte. Für den Bildausgleich ist ein weiterer Schritt nötig.
- Vor der Abnahme Bildanfang, Anschlüsse, Lippen, Atmo, Hauttöne, Bildränder und letzten Satz kontrollieren. Vollständiges Dekodieren allein erkennt keine missverständliche Montage.
