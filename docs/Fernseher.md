# DADFLIX auf dem Fernseher

## Brauche ich den Rechner?

Für die lokale Website muss der Rechner laufen. Ein signierter USB-Export mit der Android-App spielt auch bei ausgeschaltetem Rechner. Ein Fernseher mit reinem Webbrowser benötigt einen erreichbaren Server oder seinen eigenen Dateiplayer. Für die USB-Variante hier wurde Android 9 mit lesbarem Wechseldatenträger verwendet.

## App für den eigenen Haushalt bauen

Linux, Bash, ein vollständiges JDK im Suchpfad, OpenSSL, Python, FFmpeg sowie Android SDK mit Plattform 35, Build Tools 35.0.0 und Platform Tools vorbereiten. `ANDROID_HOME` auf die lokale SDK-Installation setzen. Die [Schnellstart-Demo](Schnellstart.md) muss schon vorhanden sein. Das Beispiel nimmt die selbst gerenderte Fassung.

```bash
export PATH="$ANDROID_HOME/platform-tools:$PATH"
keys="$HOME/.local/share/dadflix-keys"
lib="$HOME/DADFLIX-Demo/DADFLIX"
bash android/build.sh "$keys"
bash android/seal.sh "$keys" "$lib"
adb devices -l
```

Der [Build](../android/build.sh) erzeugt getrennte Schlüssel für App und Katalog. Das APK enthält den öffentlichen Prüfschlüssel. Den Schlüsselordner außerhalb von Git sichern. Zum Aktualisieren dieselben Schlüssel weiterverwenden. [Signieren](../android/seal.sh) prüft den Export und legt `catalog.sig` neben den Katalog. Bei jeder Änderung einen frischen Export prüfen und signieren.

Nur am eigenen freigegebenen Entwicklungsgerät die von [ADB](https://developer.android.com/tools/adb) angezeigte Kennung einsetzen. Den Dialog am Fernseher bestätigen.

```bash
TV="GERAETEKENNUNG"
adb -s "$TV" install -r "$keys/DADFLIX.apk"
```

## Erste Kopie und Abnahme

1. Einen vom TV lesbaren USB-Speicher mit ausreichend Reserve benutzen. Den gesamten Ordner `DADFLIX` in die oberste Ebene kopieren. Der Zielordner soll neu sein. Keine Schlüssel oder Werkstattdateien kopieren.
2. Am Rechner `python3 dadflix.py verify "/pfad/zum/USB/DADFLIX"` ausführen. Speicher auswerfen, am TV einstecken, DADFLIX starten und Leserecht erteilen.
3. Mit Richtungstasten und OK in eine Staffel wechseln. Einen Film starten, pausieren, zehn Sekunden springen, fortsetzen und mit Zurück zur Auswahl gehen. Den Versuch bei ausgeschaltetem Rechner wiederholen. Einen 4K-Titel auch an der höchsten Bitratenspitze prüfen.
4. Eine neue Ausgabe erst nach Rücklesetest übernehmen. Die alte Bibliothek bis dahin als Rückfallmöglichkeit behalten. Ein erster Kopiervorgang und ein späterer Datenaustausch sind getrennte Arbeitsschritte.

Die [TV-App](../android/MainActivity.java) bringt die Oberfläche mit. Androids [MediaPlayer](https://developer.android.com/reference/android/media/MediaPlayer) liest über einen [gepufferten Dateizugriff](../android/UsbArchive.java). Der [Player](../android/UsbPlayer.java) trennt Vorbereiten, Sprung und Wiedergabe. Die öffentliche Variante benötigt keine Internetberechtigung. Sie erwartet ein aktuelles WebView sowie USB-Zugriff über `/storage`. Neuere Geräte erfordern häufig eine Anpassung an die [Android-Dateiauswahl](https://developer.android.com/training/data-storage/shared/documents-files).

Die persönliche Installation hat zusätzlich einen Abgleich mit einem zuvor gekoppelten TV. Sie prüft freien Platz, ergänzt fehlende Dateien, verifiziert Übertragungen und tauscht den signierten Katalog zuletzt. Diese Funktion setzt eine eingerichtete Geräteverbindung voraus. Die [Messwerte](Messprotokoll.md) stammen vom privaten Player 2.3. Für das öffentliche APK ist ein eigener Test auf dem jeweiligen Gerät erforderlich.
