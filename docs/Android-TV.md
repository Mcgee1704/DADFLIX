# DADFLIX on a television

## Can the computer be off?

The website needs a running server. A signed USB export and the Android app can play locally with the computer switched off. A browser-only TV needs a reachable server or its own file player. The household setup used Android 9 with a readable removable volume.

## Build a player for your household

Use Linux, Bash, a full JDK on PATH, OpenSSL, Python, FFmpeg and the Android SDK with platform 35, Build Tools 35.0.0 and Platform Tools. Set `ANDROID_HOME` to your SDK. This example uses the [locally rendered demo](Quickstart.md). If you downloaded the ready-made library, use its folder instead.

```bash
export PATH="$ANDROID_HOME/platform-tools:$PATH"
keys="$HOME/.local/share/dadflix-keys"
lib="$HOME/DADFLIX-Demo/DADFLIX"
bash android/build.sh "$keys"
bash android/seal.sh "$keys" "$lib"
adb devices -l
```

The [build script](../android/build.sh) creates separate app and catalog keys. The APK holds the public verification key. Back up your private key directory outside Git and keep the same keys for upgrades. The [sealing script](../android/seal.sh) verifies the export and adds `catalog.sig` next to the catalog. For each change, prepare and sign a fresh export.

Use the identifier reported by [ADB](https://developer.android.com/tools/adb) for your own authorized device. Confirm the pairing prompt on the TV.

```bash
TV="YOUR_DEVICE_ID"
adb -s "$TV" install -r "$keys/DADFLIX.apk"
```

## Copy and test

1. Choose a drive the TV can read with room to spare. Copy the complete `DADFLIX` folder to the top level of the drive as a new directory. Leave the keys and work files on the computer.
2. Run `python3 dadflix.py verify "/path/to/USB/DADFLIX"` on the computer. Eject the drive, connect it to the TV, open DADFLIX and grant read access.
3. Navigate to a season with the D-pad and OK. Play, pause, skip ten seconds, resume and return to the library. Repeat with the computer off. Include the busiest bitrate window of a 4K film.
4. Verify the new library from the storage device before retiring an older one. Retain the previous copy until the new one plays reliably.

The [Android app](../android/MainActivity.java) bundles the interface. Android's [MediaPlayer](https://developer.android.com/reference/android/media/MediaPlayer) uses a [signed archive index](../android/UsbArchive.java). The [player](../android/UsbPlayer.java) buffers reads and separates preparation, seeking and playback. The portable app needs no Internet permission. It expects a modern WebView and access to a volume under `/storage`. Newer devices may need an adaptation to the [Storage Access Framework](https://developer.android.com/training/data-storage/shared/documents-files).

The household installation also synchronizes with a paired TV. It checks free space, transfers missing files, verifies each transfer and replaces the signed catalog last. This requires an established device connection. The [measurements](Playback-study.md) cover household player 2.3. We compiled and signed the public build separately. Test it on your own hardware.

## Check for missing titles before replacing a library

A successful decode covers the files listed in the new catalog. An unavailable source drive can still leave an entire season out of that catalog. Compare the two title lists before updating the drive. The example below reads both exports without changing them.

```bash
python3 - "/path/to/previous/DADFLIX" "/path/to/new/DADFLIX" <<'PYTHON'
import json
import sys
from pathlib import Path

def titles(folder):
    rows = json.loads((Path(folder) / "catalog.json").read_text(encoding="utf-8"))["titles"]
    by_id = {row["id"]: row["sha256"] for row in rows}
    if len(rows) != len(by_id):
        raise SystemExit("Duplicate title ID")
    return by_id

old, new = map(titles, sys.argv[1:])
missing = old.keys() - new.keys()
print("Added", sorted(new.keys() - old.keys()))
print("Changed", sorted(k for k in old.keys() & new.keys() if old[k] != new[k]))
print("Missing", sorted(missing))
if missing:
    raise SystemExit("Review removals before replacing the library")
PYTHON
```

Check unexpected gaps against the original edit plan and the intended audience. A removal may reflect a privacy decision. Never restore a title from an older drive on the strength of its ID alone.

In a custom Linux sync service, identify the expected source volume by filesystem UUID. A device number can change after a reboot. Check the movie and poster hashes separately with the verification command above. Keep the last working catalog in place until the new files and permissions have been verified.
