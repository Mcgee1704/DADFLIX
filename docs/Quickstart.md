# Your first movie night

## Start with the ready-made library

On Linux install Python 3.10 or later, FFmpeg with libx264, AAC and libass, and ffprobe. Download **Source code** and **DADFLIX-Demo.zip** from the [English release](https://github.com/Mcgee1704/DADFLIX/releases/tag/v0.2.0). Extract the source code separately. Run these commands from the source directory. Use a fresh destination.

```bash
mkdir "$HOME/DADFLIX-Night"
unzip "$HOME/Downloads/DADFLIX-Demo.zip" -d "$HOME/DADFLIX-Night"
python3 dadflix.py verify "$HOME/DADFLIX-Night/DADFLIX"
python3 dadflix.py serve "$HOME/DADFLIX-Night/DADFLIX" --share signal
```

Open [the player](http://127.0.0.1:8791/) in Chrome. The first film begins at a lighthouse. Choose **Series** to see two seasons of **On the Road**. Add a film to **My List** to save it in this browser. Press Ctrl+C in the terminal to stop the server.

![The synthetic landscapes of On the Road](images/library.png)

## Render an edit yourself

The [repository walkthrough](../README.md) generates the same illustrated scenes locally with Pillow. Add `--intros "$HOME/DADFLIX-Brand/Intro"` to the demo command to include the [opening titles](Intros.md). For a real project, place two SDR clips in a private folder such as `$HOME/Workshop` outside the checkout. Save this example there as `cuts.json` and substitute your filenames and times.

```json
{
  "version": 1,
  "titles": [
    {
      "id": "light", "title": "The Last Light", "kind": "Film",
      "audience": "family", "year": 2026,
      "cuts": [["light.mp4",0,6],["moon.mp4",0.5,5.5],["light.mp4",2,6]]
    },
    {
      "id": "signal", "title": "The Signal", "kind": "Short",
      "audience": "family", "from": "light", "marks": [5], "focus": 0.88
    }
  ]
}
```

```bash
python3 dadflix.py build "$HOME/Workshop/cuts.json" "$HOME/Night-01/DADFLIX"
python3 dadflix.py serve "$HOME/Night-01/DADFLIX"
```

- A cut contains the filename, start and end in seconds. Include the first frame and exclude the end frame. Use 1 to 64 shots per title. MP4, M4V, MOV and MKV sources can live in the plan directory or its subdirectories.
- IDs are unique, up to 48 characters long. Use lowercase letters and digits, with hyphens and underscores allowed after the first character. An `"Episode"` needs `"series":"On the Road","season":1`. Optional fields include `description`, `year`, `lut` for a CUBE file and `captions` for an SRT on the final timeline.
- Only entries explicitly approved for `family` are rendered. A short refers to a preceding film or episode. Review the short separately before sharing.
- The builder verifies the catalog before moving it into a new destination. Allow extra space for originals, intermediates and backups.

[How highlights work](Editing.md) · [Set up a TV](Android-TV.md) · [Privacy boundaries](Privacy.md)
