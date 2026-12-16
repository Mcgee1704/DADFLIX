# Editing an episode and a short

## Find the story

Write one question the viewer can answer by the end. What is someone trying to do, what gets in the way and how will the viewer recognize the outcome? A distinctive sound or gesture can open an episode. A recorded greeting is optional. Keep the question or surrounding context when using an interview. Trim pauses only where the meaning and rhythm survive. Listen to the surrounding exchange before moving a sentence.

In the household project we kept the originals, editing notes and work files separate. The assistant recorded source time, audio track, editorial purpose and unresolved questions. The [agent brief](../AGENTS.md) explains the editorial work. The portable renderer takes a reviewed [edit plan](Quickstart.md).

## Recover a family story from an archive

An inbox scan can miss recordings inside a compressed archive. List the archive first. Copy only the selected video members into a private work folder and verify their sizes and checksums. Keep the archive intact. Log the archive, member, original time range and reason for each cut in the private shot log. Give the renderer the extracted video paths.

Listen for a question that comes back later. A child might describe a first rehearsal at breakfast and ask a parent the same question backstage. Keep the pause before the reply. A short shot of the walk between rooms can carry the change in sound. End on a reaction from that day. If another recording tells a different story, give it its own entry.

Review names spoken in the background, signs, addresses and other people in the frame. Decide who may watch the finished film before exporting it. Keep the source log, recordings and real catalog out of the public repository.

## Review for a child profile

Review the complete picture and sound of each edit. Consider frightening scenes, sudden noise, language and actions a young viewer might imitate. Record a suggested age band and a short reason in the private log. When the evidence is incomplete, leave the title out of the child profile until a caregiver reviews it.

Check separately who appears in the footage. For a children's event, a personal portrait or a special cut for the children, keep the export at home with `"localOnly": true`. Review incidental appearances and consent case by case. An age recommendation can never authorize sharing.

## A highlight crossing a cut

| Program seconds | Original | Source seconds |
|---|---|---|
| 0 to 6 | light.mp4 | 0 to 6 |
| 6 to 11 | moon.mp4 | 0.5 to 5.5 |
| 11 to 15 | light.mp4 | 2 to 6 |

Press **Highlight** at five seconds. The renderer takes three seconds before the mark and five after it. The half-open interval [2, 10) includes four seconds from the first shot starting at second two. At 25 fps the second source starts at frame 13, or 0.52 seconds, and ends before frame 113. That gives 200 frames in total. Overlapping windows from up to twelve marks are merged. **Markers** displays the times to copy into the plan. The public browser has no write access to the workshop.

![Highlight saved over the sailboat in the demo](images/player.png)

Shorts render at 1080 × 1920. `focus` controls the horizontal crop between left (0) and right (1). Check framing when a subject changes sides. Split the shot or adjust the plan as needed. Retime subtitles for the new sequence. Check spelling and line breaks at phone size. See the [FFmpeg filter reference](https://www.ffmpeg.org/ffmpeg-filters.html) for scaling, cropping, grading and caption rendering.

## Picture and sound

The [renderer](../dadflix.py) rounds each edit point to the nearest frame at 25 fps. At 48 kHz that gives 1,920 samples per channel per frame. Picture and audio are concatenated separately. Missing audio becomes silence. Single-pass `loudnorm` targets −16 LUFS, −1.5 dBTP and 11 LU of loudness range. These are project targets. Measure the final mix and listen to it before delivery. [EBU R 128](https://tech.ebu.ch/publications/r128) provides loudness measurement context.

For landscape output, more than half of the timeline must come from sources at least 3,800 pixels wide to trigger UHD. Otherwise the ceiling is Full HD. Smaller sources stay smaller if every input is below that width. Convert PQ and HLG to SDR with a reviewed transform first. The export uses H.264 at CRF 18 with a 40 or 12 Mbit/s cap, a GOP of up to 25 frames, 192 kbit/s stereo AAC and MP4 fast start. The optional CUBE LUT is applied once before subtitles. The image taken one third of the way through is a poster candidate.

## Additional work in the household project

- Keep the original dialogue track. Compare at matched loudness. For muffled speech we tried a high-pass around 100 Hz and a gentle lift at 1.6–3.4 kHz. We fed RNNoise 480-sample blocks at 48 kHz and compensated for a measured 960-sample offset in that setup. Measure each new chain by correlation and lip movement. Label inaudible speech honestly.
- Feed small grayscale frames to the [motion estimator](../tools/motion.cpp). Smooth within shots, preserve deliberate pans and skip unreliable flow. Our trial limited zoom to about 3.7 percent. The tool estimates movement. Applying the correction is a separate step.
- Check the opening, every transition, lips, room tone, skin tones, frame edges and final line. A complete decode cannot detect misleading edits.
