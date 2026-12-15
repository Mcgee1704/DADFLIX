# The disappearing E

The opening starts with DEADFLIX. As the E falls away, DADFLIX takes its place. The closing line is **The undead stream longer.** The shorter Kids opening gets a separate sound and skips the joke. The name alludes to Netflix. The graphics and audio were created for this project.

| Edition | Frames at 25 fps | Duration | Files |
|---|---:|---:|---|
| DADFLIX | 130 | 5.2 s | HD and 4K |
| DADFLIX Winter | 130 | 5.2 s | HD and 4K |
| DADFLIX Kids | 80 | 3.2 s | HD and 4K |
| DADFLIX Kids Winter | 80 | 3.2 s | HD and 4K |

[Download all eight MP4 files and checksums](https://github.com/Mcgee1704/DADFLIX/releases/tag/v0.2.0). Keep the original filenames in a common `Intro` directory. The public renderer uses `--kids` to select the Kids pair for the entire export. Both seasonal HD files for the selected edition must be present.

```bash
python3 dadflix.py demo "$HOME/Winter-Night" --intros "$HOME/DADFLIX-Brand/Intro" --kids
python3 dadflix.py serve "$HOME/Winter-Night/DADFLIX"
```

The [calendar check](../web/season.js) uses the local date at playback time. Winter runs from December 1 through the last day of February. Resume and shorts skip the opening. Use **Skip intro** to go straight to the film. Keeping openings separate preserves edit times and highlight positions.

## Render from source

The visuals and sound were developed in a separate design session. On Linux, install g++ with C++17 and OpenMP, Python with NumPy and Pycairo, FFmpeg with libx264 and AAC, ImageMagick 7, Fontconfig and Open Sans SemiBold and ExtraBold. To select fonts explicitly, point `SEMI_FONT` and `BOLD_FONT` at the two font files.

```bash
bash intro/render.sh "$HOME/DADFLIX-Brand"
```

The [script](../intro/render.sh) expects a new output directory. Inspect the [outlines](../intro/wordmark.py), [animation](../intro/title.cpp), [sound synthesis](../intro/sound.py) and [winter treatment](../intro/winter.py) separately. The master uses 3840 × 2160, BT.709, H.264 and 25 fps. The HD version is downscaled. Sound is synthetic stereo at 48 kHz. Winter adds bells.

The initial eight renders matched the original design masters byte for byte on our toolchain. We rendered the English edition again with the translated closing line and verified all eight video and audio streams. Fonts, compilers and encoder versions can change checksums. Compare downloads against the checksum file from the same release.
