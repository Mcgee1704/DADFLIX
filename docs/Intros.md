# Das E verschwindet

Der Vorspann beginnt mit DEADFLIX. Wenn das E verschwindet, steht DADFLIX auf dem Bildschirm. Der Satz **Totgesagte streamen länger.** schließt die Standardfassung ab. Kids bekommt eine kürzere Bewegung mit eigenem Klang ohne diesen Satz. Das Wortspiel ist eine Anspielung auf Netflix. Die Grafik und der Ton wurden für dieses Projekt entwickelt.

| Fassung | Bilder bei 25 Hz | Dauer | Dateien im Download |
|---|---:|---:|---|
| DADFLIX | 130 | 5,2 s | HD und 4K |
| DADFLIX Winter | 130 | 5,2 s | HD und 4K |
| DADFLIX Kids | 80 | 3,2 s | HD und 4K |
| DADFLIX Kids Winter | 80 | 3,2 s | HD und 4K |

[Alle acht MP4s und Prüfsummen herunterladen](https://github.com/Mcgee1704/DADFLIX/releases/tag/v0.1.0). Die Dateien mit unveränderten Namen in einen gemeinsamen Ordner `Intro` legen. Im öffentlichen Renderer bestimmt `--kids` den Satz von Vorspännen für den gesamten Export. Beide HD-Jahreszeiten dieser Auswahl müssen vorhanden sein.

```bash
python3 dadflix.py demo "$HOME/Kino-Winter" --intros "$HOME/DADFLIX-Marke/Intro" --kids
python3 dadflix.py serve "$HOME/Kino-Winter/DADFLIX"
```

Die [Kalenderlogik](../web/saison.js) prüft beim Start das lokale Datum. Vom 1. Dezember bis zum letzten Februartag gilt Winter. Beim Fortsetzen und vor Shorts entfällt der Vorspann. Über **Intro überspringen** kommt man direkt zum Film. Das Intro bleibt ein separater Titel. Filmpositionen und Kurzfassungen beziehen sich auf das Werk selbst.

## Aus dem Quellcode erzeugen

Die Grafik und das Sounddesign entstanden in einem eigenen Gestaltungsdurchlauf. Zum Nachbauen unter Linux g++ mit C++17 und OpenMP, Python mit NumPy und Pycairo, FFmpeg mit libx264 und AAC, ImageMagick 7, Fontconfig und Open Sans in SemiBold und ExtraBold installieren. Bei abweichender Schriftauswahl `SEMI_FONT` und `BOLD_FONT` auf die jeweiligen Schriftdateien setzen.

```bash
bash intro/render.sh "$HOME/DADFLIX-Marke"
```

Das [Skript](../intro/render.sh) erwartet ein neues Verzeichnis. [Konturen](../intro/marke.py), [Titelanimation](../intro/titel.cpp), [Tonsynthese](../intro/ton.py) und [Winterfassung](../intro/winter.py) lassen sich getrennt prüfen. Das 4K-Bild wird mit 3840 × 2160 Pixeln, BT.709, H.264 und 25 Bildern pro Sekunde erzeugt. Die HD-Ausgabe wird herunterskaliert. Der Klang ist synthetisches Stereo mit 48 kHz. Die Winterfassung ergänzt Glockentöne.

Beim Projektlauf stimmten alle acht neu gerenderten Dateien byteweise mit der Vorlage überein. Das ist ein Befund für diese konkrete Werkzeugkette. Andere Schrift-, Compiler- oder Codec-Versionen können andere Prüfsummen liefern.
