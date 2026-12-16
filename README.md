# DADFLIX

**Turn your life into a movie.**

At noon I had a drive full of individual films. That evening my family was on the couch choosing episodes, films and shorts on our TV. We could turn the computer off. For years I had been saving things to edit someday. This was the first time we could sit down and watch them together.

![The Last Light on the DADFLIX home screen, with a lighthouse at sunset](docs/images/arrival.png)

[Try the demo](#your-first-movie-night) · [Read the wiki](https://github.com/Mcgee1704/DADFLIX/wiki) · [Give an AI agent the brief](AGENTS.md) · [Inspect the TV measurements](docs/Playback-study.md) · [Download the demo and intros](https://github.com/Mcgee1704/DADFLIX/releases/tag/v0.2.0)

## What is DADFLIX?

DADFLIX turns a list of cuts into a personal movie library. You can play the result in Chrome, take a signed copy to an Android TV and mark moments for vertical shorts. The edit plan keeps a path back to every original shot. A highlight that crosses a cut can use both original clips, even after you have exported the episode.

An AI assistant can review footage with you, explain its editorial choices and write the plan. FFmpeg renders it locally. For a family movie night, you can skip dragging clips around a timeline or signing up for a streaming host. You still decide what makes a good story and who gets to see it.

The name plays on **DAD**, **DEADFLIX** and **Netflix**. The E drops out of the opening title. *The undead stream longer.* DAD is the person looking after the library. This is an independent family project with no affiliation with Netflix.

## Your first movie night

On Linux, install Python 3.10 or later, FFmpeg and ffprobe. Use an FFmpeg build with libx264, AAC and libass. Pillow draws the demo. You can start without an account, API key or AI model.

```bash
git clone https://github.com/Mcgee1704/DADFLIX.git
cd DADFLIX
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python dadflix.py demo "$HOME/DADFLIX-Demo"
python dadflix.py serve "$HOME/DADFLIX-Demo/DADFLIX" --share signal
```

Open [DADFLIX on this computer](http://127.0.0.1:8791/). The demo draws six animated postcards and makes seven playable titles, including a vertical short. All the landscapes and sounds are synthetic. Use a fresh output directory for another run. To skip rendering, [start with the prebuilt library](docs/Quickstart.md).

1. Play **The Last Light**. Six seconds in, the view cuts from the lighthouse to a sailboat.
2. Press **S** or select **Highlight**. **Markers** shows the times you can copy into your next edit plan.
3. Choose **Shorts → The Signal**. This example uses a preselected mark at five seconds. Watch the change of shot carry through into the vertical version.
4. Choose **Series → On the Road** to browse the two seasons. Save a favorite to **My List**.

![The two seasons of On the Road in the public demo](docs/images/library.png)

## What you can build

| Feature | In this repository | In the original household installation |
|---|---|---|
| Editing | JSON edit plan, source checks, FFmpeg render, optional LUT and captions, UHD decision, poster and full decode | Local ingest, editorial review, dialogue restoration and shot-based stabilization |
| Series | Group episodes by series and season | Season artwork, episode views and motion previews |
| Shorts | 1–12 highlights, source mapping, 1080 × 1920 framing and adjustable crop | Scene and pause analysis, subject tracking and graphic templates |
| Television | Buildable Android USB player with a signed catalog | Tested on a Xiaomi Android 9 TV with an additional sync service |
| Privacy | Explicit family exports, standalone policy and PIN tests | PIN access, profiles, notes and permissions for each version |
| Sharing | Enable individual IDs for Web Share or MP4 download | A single owner action queues a review and scheduling job in YouTube Studio |

**One click can authorize the work.** In the household installation only the unlocked owner can queue a publication. Missing rights or failed quality checks block the job. The public player opens the system share sheet where supported. You choose the recipient and confirm the transfer. No channel credentials or unattended uploader are included. [Follow the publishing workflow](docs/Sharing.md).

![The player shows a highlight marker over a sailboat](docs/images/player.png)

## What we learned from stuttering on the TV

A file can decode perfectly and still stutter on screen. We sampled all **170 MP4 files** on the television and decoded the corresponding workstation files in full. Of 188 test positions, 24 covered six 4K films. At the last regular observation for each position the decoder reported **zero additional dropped frames after startup**. Startup gaps still reached 198.3 ms. This was one device and a mix of initial and follow-up observations.

[Method, results and limits](docs/Playback-study.md) · [242 anonymized measurements](docs/measurements.csv) · [Recalculate the results](tools/report.py)

## Build your own

- [From a folder to a movie night](docs/Story.md) and [how to edit an episode](docs/Editing.md)
- [Build the TV app and prepare a USB drive](docs/Android-TV.md)
- [Render the opening titles and original sound](docs/Intros.md)
- [Protect sources and manage access](docs/Privacy.md)
- [Explore the household setup proposal](https://github.com/Mcgee1704/DADFLIX/wiki/Household-setup)
- [Instructions for AI agents](AGENTS.md) and [sources and tools](docs/References.md)

**Public release 0.2.0.** The TV measurements cover household player 2.3. All published scenes were made for this demo. The [MIT license](LICENSE) covers the project code. Your recordings stay yours.
