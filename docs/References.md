# Sources and tools

## Primary material

The [project narrative](Story.md) draws on our work log from December 15, 2026 and feedback from one household. The [anonymized measurements](measurements.csv), [analysis script](../tools/report.py) and [study design](Playback-study.md) let readers reproduce the summary statistics. The recordings and personal production logs remain private. Independent playback of the original material is therefore outside the scope of this dataset.

The images come from our [scene generator](../demo.py) and [browser test](../tests/gallery.py). Code and documentation were developed with Codex. The original household project used Astra 6.3 for editorial and technical work. The portable edition takes a reviewed edit plan and the local tools below. It has no built-in credentials for an AI service.

## Technical references by production step

| Step | Sources and use |
|---|---|
| Inventory and editing | [ffprobe](https://ffmpeg.org/ffprobe.html) for streams, duration and geometry, [FFmpeg](https://ffmpeg.org/ffmpeg.html) for decoding and encoding, [filters](https://www.ffmpeg.org/ffmpeg-filters.html) for timing, scaling, grading, subtitles and loudness |
| Dialogue | [EBU R 128](https://tech.ebu.ch/publications/r128) for loudness and peak measurement, [RNNoise](https://github.com/xiph/rnnoise) for the household dialogue experiment |
| Camera movement | [OpenCV optical flow](https://docs.opencv.org/4.x/dc/d6b/group__video__track.html) for feature tracking in the [motion estimator](../tools/motion.cpp) |
| Synthetic visuals and sound | [Pillow ImageDraw](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html), [NumPy](https://numpy.org/doc/stable/), [Pycairo](https://pycairo.readthedocs.io/), [ImageMagick](https://imagemagick.org/), [Open Sans](https://github.com/google/fonts/tree/main/ofl/opensans) for illustrations, outlines, titles and audio synthesis |
| Browser | [HTTP ranges](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Range_requests) for seeking, [Web Share](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/share) for sharing, [ChromeDriver](https://developer.chrome.com/docs/chromedriver) for testing |
| TV | [D-pad navigation](https://developer.android.com/training/tv/start/navigation), [MediaPlayer](https://developer.android.com/reference/android/media/MediaPlayer), [MediaDataSource](https://developer.android.com/reference/android/media/MediaDataSource), [SurfaceView](https://developer.android.com/reference/android/view/SurfaceView) and [metrics](https://developer.android.com/reference/android/media/MediaPlayer.MetricsConstants) for playback and diagnosis |
| Installation | [ADB](https://developer.android.com/tools/adb), [apksigner](https://developer.android.com/tools/apksigner) and [shared storage](https://developer.android.com/training/data-storage/shared/documents-files) for deployment |
| Publishing | [YouTube scheduling](https://support.google.com/youtube/answer/1270709?hl=en) and [captions](https://support.google.com/youtube/answer/2734796?hl=en) for the household workflow |

## Design references

We considered [OpenShorts](https://github.com/mutonby/openshorts), [Clips Studio](https://github.com/ColinGPT9/clips-studio), [video-agent-skills](https://github.com/Melvynx/video-agent-skills), [shorts-kit](https://github.com/howznguyen/shorts-kit) and [Video.js Skills](https://github.com/videojs/skills) while exploring short-form editing and player design. The reference implementation has no runtime dependency on these projects.

The original code uses the [MIT license](../LICENSE). Linked programs, libraries and fonts carry their own terms. A software license grants no permission to distribute someone else's recordings.
