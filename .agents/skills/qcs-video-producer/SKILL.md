---
name: qcs-video-producer
description: Produces narrated Quantum Core Solutions videos (product walkthroughs, feature overviews, AVA demos, release demos) with one unified look and specification - 1080p, the AVA logo, cyan and orange brand colors and the Open Sans font, the same neural voice (Ava), captions, chapters, and a small H.264 encode - and publishes them to the Quantum Core Solutions YouTube channel. Use when asked to record, narrate, produce, update or publish a video or screencast of Quantum Core Solutions software, or of the QuantumSolutions site.
license: BSD-3-Clause
metadata:
  author: Quantum Core Solutions (adapted from the Orchard Core Team's orchardcore-video-producer)
  version: "1.0"
---

# Quantum Core Solutions Video Producer

Every Quantum Core Solutions video looks and sounds the same: the same resolution, branding, layout, voice, captions,
and encoding. This skill holds that specification and the scripts that apply it. **Don't change the specification for
a single video.** If it must change, change it here, in `scripts/brand.py`, `scripts/narrate.py`,
`scripts/assemble.py` and `scripts/recorder/Scene.cs`, and in `references/specs.md`, so every later video follows.

This skill lives in the `JackTelford/QuantumSolutions.Videos` repository. Each video is a folder in `videos/<slug>/`
that keeps everything needed to make it again (storyboard, slides, recorder scenes, narration timings, captions,
YouTube metadata) and nothing that can be made again or is too large: **the MP4 is never committed**. It is published
to the Quantum Core Solutions YouTube channel (https://www.youtube.com/@quantumcoresolutions), and pages of
https://quantumcoresolutions.net embed it from there.

`examples/secrets-module/` is a worked example of the format, kept from the Orchard Core video producer this skill is
adapted from: the storyboard and slides of a module overview. Read it before writing a new one, and copy
`templates/video/` (a `video.json` and a `README.md`) to start a video's folder.

## The specification, in short

| | |
|---|---|
| Output | 1920x1080, 30 fps, H.264 (`-preset veryslow -crf 30 -tune stillimage`, more reference frames), AAC 48 kbps mono, `+faststart` |
| Recording | Chromium at 1536x864 CSS pixels, device scale 1.25, light color scheme, en-US, shown at 1728x972 in a cyan frame |
| Branding | Deep navy background with teal and orange glows, the AVA logo (`branding/AVA-Logo.png`) on the opening and closing cards, the AVA icon (`branding/AVA-Icon.png`) and "Quantum Core Solutions" in the header, Open Sans from `branding/fonts` |
| Colors | AVA cyan `#00D4FF` (accents, frame, pills, highlights, clicks), AVA orange `#FF8E00`, deep teal `#017D9D` (glows), navy `#080E1A` (text on cyan) |
| Voice | `en-US-AvaMultilingualNeural`, rate `+2%`, through Azure AI Speech with the company's Speech key (`edge-tts` 7.3.1 or later without one): the same voice in every video |
| Structure | Opening card, numbered chapters (chapter card + slides or recordings), closing card |
| Captions | WebVTT and SRT, from the narration, at most about 13 words each |

The full specification, with every value and the reasons behind them, is in `references/specs.md`.

## Prerequisites

- Python 3.11+ with `pip install pillow pygments imageio-ffmpeg "edge-tts>=7.3.1"` (ffmpeg comes with `imageio-ffmpeg`).
  Older `edge-tts` releases are refused by the speech service with HTTP 403.
- .NET 10 SDK, for the recorder (Playwright for .NET; run `pwsh <bin>/playwright.ps1 install chromium` once).
- A throwaway local copy of the site to record (`src/QuantumSolutions.Web` of `JackTelford/QuantumSolutions`) with
  realistic, fake data: see `references/recording.md`. **Never record the production site.**
- The Azure AI Speech key, for the voice. `narrate.py` reads it when it runs, from `AZURE_SPEECH_KEY` and
  `AZURE_SPEECH_REGION`, or else from `OrchardCore:QuantumCoreSolutions_AzureSpeech` in the site's `appsettings.json`
  (`QCS_APPSETTINGS`, or `../QuantumSolutions/src/QuantumSolutions.Web/App_Data/appsettings.json` next to this
  repository). It never prints or stores the key. Without a key it uses `edge-tts` (the same voice through the free
  Microsoft Edge speech service), and `scripts/pronounce.py` always does. Narration runs on your computer only: no
  GitHub secret is needed. It's billed per character on the same Speech resource as the site.
- For publishing: `pip install -r tools/youtube/requirements.txt`, and the one-time setup in `SETUP.md`.

## Workflow

### 1. Create the video's folder

`videos/<slug>/` is the workspace: the scripts read and write it, and `.gitignore` keeps what they generate (audio,
recordings, frames, builds, MP4s) out of git. Commit only what is listed under "What a video folder keeps" below.

```
videos/<slug>/
  README.md         what the video covers, and how to record it again (the site, the seed data)
  video.json        the YouTube title, description, tags, chapters, links, playlists, and the YouTube id once published
  thumbnail.jpg     the YouTube thumbnail: the opening card (build/00-intro.png) saved as JPEG
  storyboard.json   the chapters, clips and narration (see references/storyboard.md)
  slides.py         the slides, if the storyboard has "slide" clips
  recorder/         your clips: Scenes.cs (and Scenes.*.cs), one method per "clip" of the storyboard
  durations.json    generated by narrate.py: kept, so the recorder can run without generating the voice again
  <output>.srt/.vtt generated by assemble.py: kept, for YouTube captions
  audio/ clips/ build/ shots/ <output>.mp4      generated, never committed
```

Start from a copy of `templates/video/` (it holds a `video.json` and a `README.md` to fill in), the storyboard and slides of
`examples/secrets-module/`, and `scripts/recorder/Scenes.cs` for the scene skeleton.

### 2. Write the storyboard and video.json

Read `references/storyboard.md` first. In short:

- Write for the long term: say "the X feature", never "the new X", "now", "in this release", or version numbers, so
  the video stays accurate for years.
- One idea per step, one to three sentences, spoken in the present tense. A step is what the viewer sees while it plays.
- Chapters: the problem it solves, how it is organized, each task in the order a customer does them, what to do next.
- Name UI elements exactly as they're labeled on screen. Check the labels in the code or on the page first.
- A video for customers shows the feature and how to use it. Leave code, JSON and `appsettings.json` snippets to
  developer videos.
- No hype: say what the software does, never "powerful", "seamless", "revolutionary" or "simply".

`video.json` holds what YouTube shows. Write the title (at most 100 characters, "<Feature>: <benefit> | Quantum Core
Solutions"), a description that says the problem, the solution and what the video covers, tags, hashtags, and links
to the pages of quantumcoresolutions.net. The chapters are filled in by `youtube.py chapters` after assembling.

### 3. Generate the narration

```bash
python .agents/skills/qcs-video-producer/scripts/narrate.py videos/<slug>
```

It writes `audio/` and `durations.json`. Run it again after any change to the text: only the changed steps are
generated again. **Record after narrating**, since the recorder holds each step for the length of its narration.

If the voice mispronounces a word, add it to `SPOKEN` in `scripts/narrate.py` (for every video) or to `"spoken"` in
the storyboard (for this one). The captions keep the written form. "ASP.NET" is already spoken as "A.S.P. .NET".
Spell an initialism with dots and no spaces ("C.S.V."), never with commas. **Have a person confirm a new spelling
before using it**: check it with `scripts/pronounce.py`, which shows the words the voice speaks and the gaps between
them, and can save a few seconds of audio per candidate spelling. Rebuilding a whole video to try a spelling wastes
minutes per attempt.

### 4. Record the clips

Write one method per "clip" in `videos/<slug>/recorder/Scenes.cs`, with one `scene.StepAsync("<step id>", ...)` per
step, in the storyboard's order. A video can also define `public static Task PrepareAsync(IBrowser browser)` to seed
the site (enable features, save settings, create records) outside the capture. See `references/recording.md` for the
site to record, the scene API, and the pitfalls. Build the shared recorder with the video's scenes, then run it:

```bash
cd .agents/skills/qcs-video-producer/scripts/recorder
dotnet build -c Release -p:VideoScenes=C:/Code/QuantumSolutions.Videos/videos/<slug>/recorder   # forward slashes in Git Bash
export VIDEO_ROOT=<repo>/videos/<slug> VIDEO_BASE_URL=http://localhost:5010
export VIDEO_INIT_SCRIPT=<path>/mask.js   # optional, kept outside the repository: replaces leftover real names
<bin>/Recorder setup          # logs in, once (VIDEO_USER_NAME / VIDEO_PASSWORD), and saves state.json (git-ignored)
<bin>/Recorder prepare        # runs the video's PrepareAsync, if it has one
<bin>/Recorder record all     # or the names of some clips
python .agents/skills/qcs-video-producer/scripts/review.py videos/<slug> <clip>
```

`<bin>` is `%TEMP%/qcsvideo/bin/Release/net10.0`. Look at every contact sheet (`shots/<clip>.jpg`) before
assembling: the frame at the end of each step must show what its narration describes, with no error message, empty
list, or real person's data.

A step that waits on something slow, such as a model's answer, can cut the wait out of the video with
`scene.OffCameraAsync(() => <wait>)`: frames are dropped and the time is taken out of the clip, so the video jumps
from the moment before the wait to the moment after it. Make the wait's condition specific to the new state: one
that the page already meets returns at once, and the wait then happens on camera.

### 5. Assemble

```bash
python .agents/skills/qcs-video-producer/scripts/assemble.py videos/<slug>
python tools/youtube/youtube.py chapters <slug> --build videos/<slug>/build
```

`assemble.py` writes `<output>.mp4`, `.vtt` and `.srt`, and a short video for every chapter with a `"short"` name. It
prints the length and size. Don't raise the CRF to make a file smaller: it blurs small text. Extract a few frames with
ffmpeg and look at them: a recording, a slide, and a card. `chapters` writes the chapter times into `video.json`.

### Reels: screencasts without narration

Silent screencasts that already exist (quick captures of a feature, demos recorded for a customer) aren't narrated
again: they are joined into a **reel**, one video per area with one chapter per screencast, in the same look (cards,
frame, encode). `reel.json` lists the screencasts by their path in a source repository at a fixed commit, so the reel
can be built again after the files are gone from that repository:

```bash
python .agents/skills/qcs-video-producer/scripts/reel.py videos/<slug> [--source <local clone>]
```

It writes `<slug>.mp4`, `thumbnail.jpg`, the chapters and length into `video.json`, and each screencast's `start` and
`end` (whole seconds: every screencast starts and ends on one) into `reel.json`, for `youtube.py embed <slug> --start
<s> --end <s>`, which plays one screencast on a page of the website. Reels are `unlisted`, in the "Walkthroughs"
playlist: they back pages of the website rather than stand on the channel.

YouTube shows chapters only when there are at least three, the first at `0:00`, and each is at least 10 seconds long;
otherwise it shows none. `reel.py` folds the opening and closing cards into the first and last chapters for that reason.

### 6. Check for private data

Before publishing, OCR the video at one frame per second **and at every scene change** (ffmpeg
`select='gt(scene,0.02)'`), then at 5 frames per second, and search the text for real names, email addresses, phone
numbers and tokens. One frame per second misses a flash: a page that shows real names for a moment before its mask
applies. Fix the site or the mask, and record again; never publish a video that shows real data.

Extract the scene-change frames with `-fps_mode vfr` (recent ffmpeg builds refuse `-vsync`), and run
`scripts/ocr-words.ps1` with Windows PowerShell (`powershell.exe -NoProfile -ExecutionPolicy Bypass -File ...`):
PowerShell 7 lacks the Windows OCR types and prints nothing. Delete the frames once the scan passes: they take a few
hundred megabytes per video.

When recording again isn't possible (the screencasts a reel reuses), `scripts/redact.py` hides the words instead. It
OCRs every frame (Windows OCR), pixelates what matches `--pixelate`, and paints a fake name over a real one with
`--replace "Jordan Rivera=John Smith"`, in the original's size, color and weight. Use `--ocr-scale 2` for small
text. In a reel, give the chapter a `"redact"` spec so every rebuild applies it, then scan the result again: OCR can
miss a word on some frames, so redaction usually takes two or three passes.

### 7. Publish

- **YouTube**: merge the video's folder to `main`, then create the draft release of its next version with the MP4:

  ```bash
  python tools/youtube/youtube.py release <slug> --file videos/<slug>/build/master.mp4
  ```

  Watch the video on the draft release, then publish the release. The **Publish video** workflow checks that the
  credentials belong to the Quantum Core Solutions channel, uploads it, unlisted unless `video.json` says otherwise
  (keep `"privacyStatus": "unlisted"` until the owner asks for `public`), with the title, description (with chapters
  and links), tags, captions, `thumbnail.jpg` and playlists of `video.json`, and records the YouTube id back in
  `video.json` and the README index. A re-recording is the next version (`<slug>/v2`): it is a new YouTube video, and
  the previous one becomes unlisted. To change the title or description later, edit `video.json` and merge (the
  **YouTube metadata** workflow pushes it), or run `python tools/youtube/youtube.py update <slug>`.
- **The website**: quantumcoresolutions.net never stores videos. A page embeds one with the privacy-enhanced iframe
  that `python tools/youtube/youtube.py embed <slug>` prints (add `--start` and `--end`, whole seconds from the chapter
  times, to play one chapter). Paste it in the page's HTML or Liquid body, and record the page in `video.json`'s
  `embeddedIn`.
- **This repository**: commit the video folder, and the README index (`python tools/youtube/youtube.py index`).

### 8. Clean up

Stop the site you recorded (by its process ID, never by image name). Keep `build/master.mp4` somewhere outside git
(it is the best copy to upload again) until the video is published.

## What a video folder keeps

| Kept in git | Not kept |
|---|---|
| `README.md`, `video.json`, `thumbnail.jpg`, `storyboard.json`, `slides.py`, `recorder/Scenes*.cs`, seed data files, `durations.json`, `<output>.srt`, `<output>.vtt` | MP4s, MP3s, `audio/`, `clips/`, `build/`, `shots/`, `state.json`, mask scripts with real names, `App_Data` copies, credentials |

## References

- `references/specs.md`: the full specification.
- `references/storyboard.md`: the storyboard format, and how to write the narration and the slides.
- `references/recording.md`: the site to record, the recorder, the scene API, and pitfalls.
- `scripts/brand.py`: the branding, the layout, and the slide building blocks.
- `tools/youtube/README.md`: signing in to YouTube, quotas, and what the API allows.
- `SETUP.md`: the one-time Google Cloud, YouTube and GitHub setup.
