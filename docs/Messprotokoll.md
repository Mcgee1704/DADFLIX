# Ruckeln auf dem Fernseher untersuchen

**Versuchsdatum 15.12.2026 · Ein Haushalt · Android 9 · USB · privater Player bis Version 2.3**

## Fragestellung

Staut sich die Bildausgabe nach dem Start oder Springen auch bei fehlerfrei dekodierbaren Dateien? Wir untersuchten einen Xiaomi MiTV-MSSP3 mit einem 128-GB-USB-Speicher im exFAT-Format. Die grundsätzliche Erwartung war, dass gepufferte Lesezugriffe und ein vorbereiteter Sprung zum Schlüsselbild die größten Abstände im laufenden Bild reduzieren.

## Stichprobe und Messweg

1. **Bestand.** 717 Dateien einschließlich Grafiken belegten rund 98,52 GB. Die 170 MP4s umfassten 130 Fassungen von 110 Titeln, zehn Fassungen von fünf Shorts, 20 Vorschauen und zwei damalige Vorspänne. Diese Zählung beschreibt den Testzeitpunkt.
2. **Dateitest.** Am Rechner wurden die zugehörigen Exportdateien anhand des Katalogs zugeordnet und vollständig mit FFmpeg und `-xerror` dekodiert. Zum Einsatz kamen je nach Format NVIDIA CUDA auf einer GTX 1060, Intel VAAPI oder Softwaredekodierung. Die Laufzeit betrug insgesamt 14 h 21 min 12 s bei 1.407.760 Bildern. Größen und Versionsmerkmale ersetzen keinen vollständigen Bytevergleich der USB-Kopie.
3. **Gerätetest.** Pro 4K-Film wurden Anfang, Mitte, sieben Sekunden vor Ende und die höchste über vier Sekunden summierte Videobitrate untersucht. Zwei Filme hatten 3840 × 2160, vier hatten 3840 × 1608 Pixel. Die höchste Spitze betrug rund 49,47 Mbit/s. Sonstige Dateien wurden ungefähr bei 37 Prozent, kurze Dateien unter 25 Sekunden ab Beginn geprüft. So ergeben sich 164 + 6 × 4 = 188 Prüfstellen. Fenster dauerten typischerweise drei bis 25 Sekunden.
4. **Instrumente.** [MediaPlayer-Metriken](https://developer.android.com/reference/android/media/MediaPlayer.MetricsConstants) wurden ungefähr alle 420 ms gelesen. Für die Videofläche wurde `dumpsys SurfaceFlinger --latency` ausgewertet. Zeitbasis war die monotone Gerätezeit. Decoderzähler und beobachtete Präsentationsintervalle messen verschiedene Vorgänge. Beim Sprung verworfene Vorlaufbilder wurden getrennt gezählt. Die erste Abfrage ab 1,25 Sekunden trennt den Anlauf vom weiteren Verlauf.
5. **Kriterien.** Auffällig waren unter anderem laufende Bildabstände über dem größeren Wert aus 85 ms und 2,4 Sollbildperioden, Ratenabweichungen über 10,5 Prozent oder Zeitabweichungen über dem größeren Wert aus 115 ms und acht Prozent der Messdauer. Hinzu kamen Prüfung von Bildformat, Fortschritt, Decoderverlusten und Sprungposition. Beim Fortsetzen durfte ein früheres Schlüsselbild bis sechs Sekunden zurückliegen. Dies sind lokale Prüfschwellen.

## Beobachtungen

| Auswertung | Stellen | Dateien | Bewertete Sekunden | Decoderbilder | Verworfene Bilder im Lauf | Größter Abstand im Lauf |
|---|---:|---:|---:|---:|---:|---:|
| Ausgangsmessung | 188 | 170 | 489,841 | 13.353 | 19 | 134,5 ms |
| Gezielte Nachmessung | 34 | 16 | 253,133 | 6.556 | 0 | 61,6 ms |
| Letzter regulärer Wert je Stelle | 188 | 170 | 612,334 | 16.638 | 0 | 74,8 ms |
| Darin enthaltene 4K-Filme | 24 | 6 | 182,966 | 4.599 | 0 | 61,6 ms |

Die drei anfangs auffälligen Stellen 3, 38 und 40 wechselten von 134,5 auf 60,6 ms, von 100,1 auf 36,0 ms und von 100,7 auf 44,3 ms. In der Nachmessung sprang die gemeldete Position am Dateiende zurück. Nach separater Endkontrolle und einer Korrektur der Anzeige stimmten 97,792 Sekunden Position und Dauer überein.

Die letzte Zusammenstellung umfasst 852,222 Sekunden einschließlich Anlauf, 9.091 erfasste Präsentationsintervalle und einen Median der maximalen laufenden Abstände je Fenster von 54,2 ms. Am Start blieben bis zu 198,3 ms, in der 4K-Teilmenge 134,0 ms. Der [Player](../android/UsbPlayer.java) kombiniert drei ausgerichtete 512-KiB-Blöcke mit vorbereitetem Start und abgestuften Sprungmodi.

## Reproduzieren und einordnen

```bash
python3 -B tools/report.py
```

Die [242 anonymisierten Zeilen](measurements.csv) enthalten 188 Ausgangswerte, 17 Variantenversuche, 34 Nachmessungen, zwei Endkontrollen und eine Prüfung der korrigierten Anzeige. Das [Auswertungsprogramm](../tools/report.py) nimmt den letzten Eintrag mit `mode=normal` je Prüfpunkt in Dateireihenfolge. Das sind 154 ursprüngliche Werte, 33 Nachmessungen und eine Anzeigekontrolle. IDs bezeichnen Messstellen und Dateien, keine Personen.

**Grenzen.** Es gab keinen vollständigen zweiten Durchlauf. Die Reihenfolge wurde nicht randomisiert. Cachezustand, Material und mehrere gleichzeitige Änderungen beeinflussen das Ergebnis. Der TV-Test lief stumm. Weder Sprachqualität noch Lippensynchronität noch ein unterbrechungsfreier Gesamtfilm lassen sich damit belegen. Die Tabelle gilt für den getesteten Aufbau. Jede weitere App-Version und jedes andere Gerät brauchen eine eigene Abnahme.
