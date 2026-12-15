# Quellen und verwendete Werkzeuge

## Eigene Primärquellen

Der [Entstehungsbericht](Entstehung.md) beruht auf dem Arbeitsprotokoll vom 15. Dezember 2026 und Rückmeldungen aus einem Haushalt. Die [TV-Messdaten](measurements.csv), das [Auswertungsskript](../tools/report.py) und die [Methodenbeschreibung](Messprotokoll.md) ermöglichen die Nachrechnung der Kennzahlen. Personenbezogene Produktionsprotokolle und Filme bleiben privat. Eine unabhängige Wiederholung auf dem Originalmaterial ist damit nicht möglich.

Die Bilder stammen aus dem eigenen [Szenengenerator](../demo.py) und [Browserdurchlauf](../tests/gallery.py). Code und Anleitungen entstanden im Dialog mit Codex. Im Familienprojekt übernahm Astra 6.3 redaktionelle und technische Arbeit. Für die portable Fassung genügen ein geprüfter Schnittplan und die dokumentierten lokalen Werkzeuge. Die öffentlichen Laufzeiten besitzen keinen eingebauten Zugang zu einem KI-Dienst.

## Technische Referenzen nach Arbeitsschritt

| Arbeitsschritt | Quellen und Einsatz |
|---|---|
| Inventar und Schnitt | [ffprobe](https://ffmpeg.org/ffprobe.html) für Spuren, Dauer und Geometrie, [FFmpeg](https://ffmpeg.org/ffmpeg.html) für Dekodierung und Export, [Filter](https://www.ffmpeg.org/ffmpeg-filters.html) für Zeitbasis, Skalierung, Farbtabellen, Untertitel und Lautheit |
| Dialogbearbeitung | [EBU R 128](https://tech.ebu.ch/publications/r128) für Lautheit und Spitzen, [RNNoise](https://github.com/xiph/rnnoise) für den privaten Versuch zur Sprachverbesserung |
| Kamerabewegung | [OpenCV Optical Flow](https://docs.opencv.org/4.x/dc/d6b/group__video__track.html) für die Verfolgung von Bildmerkmalen im [Messwerkzeug](../tools/motion.cpp) |
| Künstliche Bilder und Ton | [Pillow ImageDraw](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html), [NumPy](https://numpy.org/doc/stable/), [Pycairo](https://pycairo.readthedocs.io/), [ImageMagick](https://imagemagick.org/), [Open Sans](https://github.com/google/fonts/tree/main/ofl/opensans) für die Illustrationen, Schriftkonturen, Titel und numerische Synthese |
| Browser | [HTTP-Teilabrufe](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Range_requests) für Sprünge, [Web Share](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/share) für die Übergabe, [ChromeDriver](https://developer.chrome.com/docs/chromedriver) für die Prüfung |
| Fernseher | [Fernbedienungsnavigation](https://developer.android.com/training/tv/start/navigation), [MediaPlayer](https://developer.android.com/reference/android/media/MediaPlayer), [MediaDataSource](https://developer.android.com/reference/android/media/MediaDataSource), [SurfaceView](https://developer.android.com/reference/android/view/SurfaceView) und [Metriken](https://developer.android.com/reference/android/media/MediaPlayer.MetricsConstants) für Wiedergabe und Diagnose |
| Installation | [ADB](https://developer.android.com/tools/adb), [apksigner](https://developer.android.com/tools/apksigner) und [Dateizugriff](https://developer.android.com/training/data-storage/shared/documents-files) für die Android-App |
| Redaktion | [YouTube-Planung](https://support.google.com/youtube/answer/1270709?hl=de) und [Untertitel](https://support.google.com/youtube/answer/2734796?hl=de) für den privaten Ablauf |

## Weitere Anregungen

Für die Überlegungen zu kurzen Filmen und Bedienung wurden unter anderem [OpenShorts](https://github.com/mutonby/openshorts), [Clips Studio](https://github.com/ColinGPT9/clips-studio), [video-agent-skills](https://github.com/Melvynx/video-agent-skills), [shorts-kit](https://github.com/howznguyen/shorts-kit) und [Video.js Skills](https://github.com/videojs/skills) als Vergleichsprojekte betrachtet. Diese Projekte sind keine Laufzeitabhängigkeiten der Referenz.

Der eigene Quellcode steht unter der [MIT-Lizenz](../LICENSE). Die verlinkten Programme, Schriftarten und Bibliotheken haben eigene Lizenzbedingungen. Weder die Lizenz noch die Verfügbarkeit einer Software räumt Rechte an Aufnahmen anderer Menschen ein.
