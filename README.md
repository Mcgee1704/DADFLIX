# DADFLIX

**Macht dein Leben zu deinem Film.**

Mittags hatte ich einen Ordner voller einzelner Filme. Am Abend saß meine Familie vor dem Fernseher und konnte zwischen Folgen, Filmen und Shorts wählen. Der Rechner durfte aus bleiben. Für mich war das der entscheidende Moment. Aus Dateien, die ich irgendwann einmal schneiden wollte, wurde ein gemeinsamer Filmabend.

![Die Startseite der echten DADFLIX-Demo mit einem animierten Leuchtturm am Abend](docs/images/arrival.png)

[Demo ausprobieren](#in-wenigen-schritten-zum-ersten-filmabend) · [Wiki](https://github.com/Mcgee1704/DADFLIX/wiki) · [Anleitung für KI-Agenten](AGENTS.md) · [TV-Messung](docs/Messprotokoll.md) · [Intros und Demo herunterladen](https://github.com/Mcgee1704/DADFLIX/releases/tag/v0.1.0)

## Was ist DADFLIX?

DADFLIX ist eine persönliche Mediathek für eigene Aufnahmen. Das Wortspiel verbindet **DAD**, **DEADFLIX** und **Netflix**. Im Vorspann verschwindet das E. Der Spruch dazu lautet *Totgesagte streamen länger.* Ein unabhängiges Familienprojekt, ohne Verbindung zu Netflix. Wer das Familienkino betreut, übernimmt die Rolle DAD.

Die Idee ist einfach. Eine KI kann Material sichten, ein Gespräch in seinem Zusammenhang belassen, Schnitte begründen und eine maschinenlesbare Liste schreiben. DADFLIX führt diese Liste lokal aus. Die gleiche Zeitachse führt vom fertigen Film wieder zu jedem Original. So wird aus einer Markierung im Player ein Hochkantfilm, ohne die bereits komprimierte Folge noch einmal zuzuschneiden.

Für den Filmabend können der manuelle Schnitt am Zeitstrahl und das Hosting bei einem Streamingdienst entfallen. Jemand muss weiterhin entscheiden, was eine gute Geschichte ergibt und wer sie sehen darf.

## In wenigen Schritten zum ersten Filmabend

Unter Linux mit Python ab 3.10, FFmpeg und ffprobe im Suchpfad. FFmpeg braucht libx264, AAC und für die Demo den Untertitelfilter libass. Pillow zeichnet die Demo. Kein Konto, API-Schlüssel oder KI-Modell zum Starten erforderlich.

```bash
git clone https://github.com/Mcgee1704/DADFLIX.git
cd DADFLIX
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python dadflix.py demo "$HOME/DADFLIX-Demo"
python dadflix.py serve "$HOME/DADFLIX-Demo/DADFLIX" --share signal
```

Öffne [DADFLIX auf dem eigenen Rechner](http://127.0.0.1:8791/). Für einen zweiten Durchlauf einen neuen Zielordner verwenden. Die Demo erzeugt sechs animierte Postkarten, einen Schnitt über drei Einstellungen und einen siebten Titel als Short. Alle sichtbaren Landschaften und Töne sind künstlich erzeugt. [Vorgerenderte Demo und eigene Aufnahmen](docs/Schnellstart.md).

1. Spiele **Das letzte Licht** ab. Bei Sekunde sechs wechselt der Film vom Leuchtturm zum Segelboot.
2. Drücke **S** oder **Highlight**. **Marken** zeigt die Zeiten für den nächsten Schnittplan.
3. Öffne **Shorts → Ein Signal**. Der vorbereitete Short überquert denselben Schnitt bei einer Marke auf Sekunde fünf.
4. Über **Serien** findest du die zwei Staffeln von *Unterwegs*. Die Liste und der Wiedergabestand bleiben auf dem Gerät.

![DADFLIX zeigt die erste Staffel von Unterwegs](docs/images/library.png)

## Was ist tatsächlich enthalten?

| Funktion | Öffentliches Projekt | Familienbetrieb vom 15. Dezember 2026 |
|---|---|---|
| Schnitt | JSON-Schnittplan, lokale Wiedergabe, automatische Poster, optionale LUT und SRT, Prüfung jeder Ausgabe | KI-gestützte Sichtung, eigenständige Folgen, O-Ton, Schnittbilder und mehrere Tonfassungen |
| Serien | Gruppierung nach Serie und Staffel | Eigene Staffelkarten, Episoden, bewegte Empfehlungen |
| Shorts | 1–12 Marken, Rückrechnung auf Originale, 1080 × 1920, wählbarer Bildausschnitt | Zusätzlich Szenen- und Pausensuche, Motivverfolgung, typografische Vorlagen |
| Fernseher | Baubare Android-App für den beschriebenen USB-Fall, signierter Katalog, nativer Player | Auf einem Xiaomi mit Android 9 getestet, zusätzlich laufender Abgleich |
| Privatsphäre | Nur explizit für die Familie exportierte Titel. Separat getestetes Rollenmodell | Entsperrung der Verwaltung, Sichtbarkeit, Anmerkungen und Freigabe je Fassung |
| Teilen | Explizit erlaubte IDs erhalten eine lokale Dateiübergabe per Web Share oder MP4-Download | Ein Klick beauftragt die lokale YouTube-Redaktion mit Prüfung und Planung in Chrome |

**Ein Klick ist eine Entscheidung.** Im Familienbetrieb darf nur das entsperrte Hauptprofil den Veröffentlichungsauftrag erteilen. Der Auftrag bleibt bei fehlenden Rechten oder Qualitätsproblemen gesperrt. Der öffentliche Player kann auf unterstützten Systemen den Teilen-Dialog öffnen. Dort wählst du Empfänger und Ziel. Er besitzt weder Plattformzugänge noch einen unbeaufsichtigten Uploader. [Was genau nach dem Klick passiert](docs/Teilen.md).

![Der Player zeigt eine gespeicherte Highlight-Marke vor einem Segelboot](docs/images/player.png)

## Warum der Fernseher geruckelt hat

Ein erfolgreicher Dateiexport garantiert noch keine ruhige Bildausgabe. Wir prüften alle **170 MP4-Dateien** am Gerät in Ausschnitten und die zugehörigen Quellen am Rechner vollständig. Unter den 188 Prüfstellen waren 24 für sechs 4K-Filme. Beim letzten regulären Messwert je Stelle gab es nach der Anlaufphase **0 weitere verworfene Bilder**. Während des Anlaufs blieben Bildabstände bis 198,3 ms. Das ist eine Messung auf einem Gerät und keine Garantie für andere Fernseher.

[Versuch, Grenzen und Ergebnisse](docs/Messprotokoll.md) · [242 anonymisierte Messzeilen](docs/measurements.csv) · [Auswertung mit Python](tools/report.py)

## Nachbauen und verstehen

- [Wie der Tag verlief](docs/Entstehung.md) und [wie aus Rohmaterial eine Geschichte entsteht](docs/Schnitt.md)
- [TV-App bauen, USB vorbereiten und prüfen](docs/Fernseher.md)
- [Vorspann mit eigener Animation und eigenem Klang](docs/Intros.md)
- [Sichtbarkeit, Schutz der Originale und Freigaben](docs/Privatsphaere.md)
- [Anweisungen für KI-Systeme](AGENTS.md) und [Quellen mit Verwendungszweck](docs/Quellen.md)

**Projektstand 0.1.0.** Die öffentliche Implementierung ist eine portable Fassung. Die Messergebnisse gehören zum Familienaufbau mit Player 2.3. Kein privater Film, kein echter Titelkatalog und kein privater Geräteschlüssel gehören zum Repository. Der Code steht unter der [MIT-Lizenz](LICENSE).
