# From a highlight to publication

## In the public player

```bash
python3 dadflix.py serve "$HOME/DADFLIX-Demo/DADFLIX" --share signal
```

This enables sharing for **The Signal**. Repeat `--share` for each additional ID. Without the option, sharing controls stay hidden. The server binds to the local computer.

The [player](../web/app.js) checks whether the browser can hand files to the operating system. For supported MP4 files up to 64 MiB it offers the [system share sheet](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/share). The player also offers a file download. You choose the account and confirm sending. A successful handoff does not establish that a post went live. Marking a highlight grants no distribution rights.

Use `"localOnly": true` in the edit plan for child-centered family footage or any film that must stay home. Rebuild the export. Every Short derived through `from` inherits that restriction, even when its own setting is false. The server rejects `--share` for these titles. The TV has no sharing controls. Protect copies of the files separately, including older exports.

## One-click approval in the original household installation

The household has a separate publishing workflow. A click in the unlocked owner profile authorizes a job. A series request becomes an ordered list of eligible episodes. The following table describes how to build a similar integration.

| State | Evidence required | Recovery |
|---|---|---|
| Queued | Title ID, version, digest, timestamp and approving profile | Merge duplicate requests |
| Under review | Visibility, consent, music rights, picture, audio, subtitles and ending | Pause and show the reason |
| Package ready | Original thumbnail, title, description, chapters, audience, language, captions and appropriate overlays or quiz | Complete missing fields |
| Scheduled | Intended channel, platform ID, time zone and confirmed slot | Check existing uploads before retrying |
| Published | Visibility, link, playback quality and sound on the platform | Record status and notify the owner |

Choose a daily review time when the channel owner is available. The example uses the next available Wednesday or Sunday at 6 p.m. in `Europe/Berlin`, one title per slot. The original owner approval is sufficient after quality checks pass. Calendar reminders can flag items for inspection. Confirm the schedule in [YouTube Studio](https://support.google.com/youtube/answer/1270709?hl=en). Check [captions](https://support.google.com/youtube/answer/2734796?hl=en) and play each short on a small screen.

Recheck rights when a version changes. After revocation, block local jobs and inspect any items already scheduled or visible on the platform. Review comments after one and seven days, group questions and flag issues. Prepare replies as drafts. Accounts, browser sessions, calendar data and the household automation service are outside the public download.
