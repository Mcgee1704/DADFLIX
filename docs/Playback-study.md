# Investigating stutter on an Android TV

**December 15, 2026 · Single household · Android 9 · USB · Household player through version 2.3**

## Research question

Can presentation stall after startup or a seek when the same files decode cleanly on a workstation? We studied a Xiaomi MiTV-MSSP3 with a 128 GB exFAT USB volume. Our working hypothesis was that buffered reads and a prepared seek to a sync frame would reduce the largest presentation gaps during steady playback.

## Sample and instruments

1. **Inventory.** The 717 files, including artwork, used about 98.52 GB. The 170 MP4s comprised 130 versions of 110 titles, ten versions of five shorts, 20 previews and the two intros in use at the time. This inventory is a snapshot of the experiment.
2. **File test.** We matched workstation exports to the catalog and decoded the full files with FFmpeg using `-xerror`. Depending on the format, the test used NVIDIA CUDA on a GTX 1060, Intel VAAPI or software decoding. These files represented 14 h 21 min 12 s and 1,407,760 frames. File sizes and version fingerprints alone cannot establish byte-for-byte equality with every USB copy.
3. **Device test.** We sampled each UHD film at the beginning, halfway through, seven seconds before the end and at the largest sum of video packet sizes in a four-second window. Two films measured 3840 × 2160 and four measured 3840 × 1608. The highest peak was about 49.47 Mbit/s. Other files were sampled at about 37 percent, or from the beginning for files shorter than 25 seconds. This gives 164 + 6 × 4 = 188 positions. Windows typically lasted three to 25 seconds.
4. **Instruments.** We sampled [MediaPlayer metrics](https://developer.android.com/reference/android/media/MediaPlayer.MetricsConstants) roughly every 420 ms. We extracted presentation intervals for the video surface using `dumpsys SurfaceFlinger --latency` and the device monotonic clock. Decoder counters and observed display intervals describe different events. We counted discarded preroll frames separately. The first poll at or after 1.25 seconds separated startup from steady playback.
5. **Thresholds.** The checks included steady gaps above the greater of 85 ms and 2.4 nominal frame periods, rate deviations over 10.5 percent, or timing drift above the greater of 115 ms and eight percent of the window. We also checked aspect ratio, playback progress, decoder drops and seek position. Resume could land on a sync frame up to six seconds earlier. These are local acceptance criteria.

## Results

| Selection | Positions | Files | Rated seconds | Decoder frames | Steady drops | Largest steady gap |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 188 | 170 | 489.841 | 13,353 | 19 | 134.5 ms |
| Targeted retest | 34 | 16 | 253.133 | 6,556 | 0 | 61.6 ms |
| Latest regular result per position | 188 | 170 | 612.334 | 16,638 | 0 | 74.8 ms |
| UHD film subset of latest results | 24 | 6 | 182.966 | 4,599 | 0 | 61.6 ms |

At the three initially flagged positions, maximum gaps changed from 134.5 to 60.6 ms at point 3, 100.1 to 36.0 ms at point 38 and 100.7 to 44.3 ms at point 40. A later timing flag came from a position reset at the end of a file. After checking the ending separately and correcting the displayed position, the reported position and duration both read 97.792 seconds.

The combined latest results include 852.222 seconds with startup and 9,091 observed presentation intervals. The median of per-window maximum steady gaps was 54.2 ms. Startup gaps still reached 198.3 ms overall and 134.0 ms for the UHD subset. The [player](../android/UsbPlayer.java) combines three aligned 512 KiB cache blocks with startup preparation and separate seek modes.

## Reproduce the analysis

```bash
python3 -B tools/report.py
```

The [242 anonymized rows](measurements.csv) include 188 baseline observations, 17 variant probes, 34 retests, two end checks and a check of the corrected display. The [analysis](../tools/report.py) takes the last `mode=normal` observation for each position in file order. The result combines 154 baseline values, 33 retests and one display check. Identifiers represent positions and files.

**Limitations.** We did not perform a full second run or randomize order. Caching, content and simultaneous changes confound any attribution of improvement. The TV was muted. These observations cannot establish dialogue quality, lip sync, or uninterrupted playback of every film. Retest on each target device and player version.
