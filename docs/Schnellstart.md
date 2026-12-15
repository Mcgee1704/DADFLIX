# Dein erster Filmabend

## Ohne eigene Filme ausprobieren

Unter Linux Python ab 3.10, FFmpeg mit libx264, AAC und libass sowie ffprobe installieren. Lade den [Quellcode und die DADFLIX-Demo.zip](https://github.com/Mcgee1704/DADFLIX/releases/tag/v0.1.0) herunter. Entpacke den Code separat. Starte die Befehle im Codeordner. Der Zielordner muss neu sein.

```bash
mkdir "$HOME/DADFLIX-Abend"
unzip "$HOME/Downloads/DADFLIX-Demo.zip" -d "$HOME/DADFLIX-Abend"
python3 dadflix.py verify "$HOME/DADFLIX-Abend/DADFLIX"
python3 dadflix.py serve "$HOME/DADFLIX-Abend/DADFLIX" --share signal
```

Öffne [den Player](http://127.0.0.1:8791/) in Chrome. Auf der Startseite beginnt die Reise am Leuchtturm. Wähle **Serien → Unterwegs** und öffne eine Staffel. Unter **Meine Liste** findest du gemerkte Titel dieses Browsers. Mit Strg+C im Terminal beendest du den Server.

![Staffelauswahl mit den fiktiven Landschaften](images/library.png)

## Den Schnitt selbst rechnen

Die [Anleitung im Repository](../README.md) erzeugt dieselben Motive lokal mit Pillow. Die Demo lässt sich mit `--intros "$HOME/DADFLIX-Marke/Intro"` ergänzen. Für eine eigene Fassung außerhalb des Projektordners zwei SDR-Clips und optional Untertitel ablegen. Diese Datei daneben als `cuts.json` speichern.

```json
{
  "version": 1,
  "titles": [
    {
      "id": "licht", "title": "Das letzte Licht", "kind": "Film",
      "audience": "family", "year": 2026,
      "cuts": [["licht.mp4",0,6],["mond.mp4",0.5,5.5],["licht.mp4",2,6]]
    },
    {
      "id": "signal", "title": "Ein Signal", "kind": "Short",
      "audience": "family", "from": "licht", "marks": [5], "focus": 0.88
    }
  ]
}
```

```bash
python3 dadflix.py build "$HOME/Filmwerkstatt/cuts.json" "$HOME/Abend-01/DADFLIX"
python3 dadflix.py serve "$HOME/Abend-01/DADFLIX"
```

- Ein Schnitt enthält Dateiname, Anfang und Ende in Sekunden. Das Anfangsbild zählt mit, das Endbild beginnt die nächste Einstellung. Unterstützt sind MP4, M4V, MOV und MKV im selben Ordner. Pro Titel sind 1 bis 64 Einstellungen möglich.
- IDs sind einmalig und höchstens 48 Zeichen lang. Kleinbuchstaben, Ziffern, ab der zweiten Stelle auch Bindestrich und Unterstrich verwenden. Für `"kind":"Folge"` zusätzlich `"series":"Unterwegs","season":1` eintragen. Optionale Felder sind `description`, `year`, `lut` für eine CUBE-Datei und `captions` für eine SRT-Datei auf der fertigen Zeitachse.
- Nur explizit für `family` ausgewählte Einträge werden verarbeitet. Ein Short braucht einen früheren Film oder eine frühere Folge im Plan. Bei einer eigenen Freigabe den kompletten Export einschließlich Kurzfassung prüfen.
- Der Builder legt den Katalog erst nach Prüfung im neuen Ziel ab. Bei Platzmangel einen anderen Datenträger wählen. Für die eigenen Originale und Sicherungen zusätzlichen Platz einrechnen.

[Wie die Zeitmarken funktionieren](Schnitt.md) · [Fernseher einrichten](Fernseher.md) · [Zugriffsgrenzen](Privatsphaere.md)
