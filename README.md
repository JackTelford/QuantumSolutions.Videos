<p align="center">
  <img src="branding/AVA-Icon.png" alt="AVA" width="120">
</p>

<h1 align="center">Quantum Core Solutions Videos</h1>

<p align="center">
  The source of every narrated Quantum Core Solutions video, and the pipeline that publishes it to YouTube.<br>
  <a href="https://www.youtube.com/@quantumcoresolutions"><b>YouTube: @quantumcoresolutions</b></a> ·
  <a href="https://quantumcoresolutions.net"><b>quantumcoresolutions.net</b></a>
</p>

<p align="center">
  <a href="https://github.com/JackTelford/QuantumSolutions.Videos/actions/workflows/validate.yml"><img alt="Validate" src="https://github.com/JackTelford/QuantumSolutions.Videos/actions/workflows/validate.yml/badge.svg"></a>
  <a href="https://github.com/JackTelford/QuantumSolutions.Videos/actions/workflows/publish-video.yml"><img alt="Publish video" src="https://github.com/JackTelford/QuantumSolutions.Videos/actions/workflows/publish-video.yml/badge.svg"></a>
</p>

---

Each video is a folder in [`videos/`](videos) holding everything needed to make it again: the storyboard and
narration, the slides, the browser recording scenes, the captions, the thumbnail and the YouTube metadata. A
[skill](.agents/skills/qcs-video-producer/SKILL.md) turns a folder into a finished 1080p video with one look (the AVA
logo and colors) and one voice. A GitHub release sends it to the channel.

**No video file is ever committed.** The MP4 is attached to a GitHub release, and the workflow uploads it from there,
so cloning this repository never downloads videos.

> **First time here?** Follow [SETUP.md](SETUP.md) once: the Google Cloud project, the OAuth client, the channel
> sign-in and the GitHub secrets that let the workflows publish to the channel.

## How a video gets to YouTube

```mermaid
flowchart LR
    A["videos/&lt;slug&gt;/<br/>storyboard, scenes,<br/>video.json"] -->|narrate, record,<br/>assemble| B["build/master.mp4<br/>(never committed)"]
    A -->|pull request,<br/>Validate workflow| C[main]
    B -->|youtube.py release| D["Draft release<br/>&lt;slug&gt;/v1 + MP4"]
    C --> D
    D -->|publish the release| E["Publish video<br/>workflow"]
    E -->|upload, captions,<br/>thumbnail, playlists| F["YouTube<br/>@quantumcoresolutions"]
    E -->|commit the YouTube id| C
```

1. **Make the video** with the skill: write `storyboard.json` and `video.json`, narrate, record, assemble
   ([SKILL.md](.agents/skills/qcs-video-producer/SKILL.md)).
2. **Open a pull request** with the video's folder only. The **Validate** workflow checks it.
3. **Merge**, then create the draft release with the MP4 attached:

   ```bash
   python tools/youtube/youtube.py release <slug> --file videos/<slug>/build/master.mp4
   ```

4. **Watch it on the draft release, then publish the release.** The **Publish video** workflow checks that the
   credentials belong to the Quantum Core Solutions channel, uploads the video (unlisted by default) with its title,
   description, chapters, captions, thumbnail and playlists, and commits the YouTube id to `video.json` and the table
   below.
5. **Edit `video.json` later** to change the title, description or tags: the **YouTube metadata** workflow pushes the
   change to YouTube when it reaches `main`.
6. **Embed it on the website**: `python tools/youtube/youtube.py embed <slug>` prints the iframe for a page of
   quantumcoresolutions.net.

## Videos

<!-- videos:start -->
| Video | Length | YouTube | Source |
| --- | --- | --- | --- |
<!-- videos:end -->

## Quick start

```bash
git clone https://github.com/JackTelford/QuantumSolutions.Videos.git
cd QuantumSolutions.Videos

# The YouTube tools, and the video tools of the skill.
pip install -r tools/youtube/requirements.txt
pip install pillow pygments imageio-ffmpeg "edge-tts>=7.3.1"

# Start a video from the template.
cp -r .agents/skills/qcs-video-producer/templates/video videos/<slug>
python tools/youtube/youtube.py description <slug>     # preview what YouTube will show
```

The narration uses the company's Azure AI Speech key, read from the
[QuantumSolutions](https://github.com/JackTelford/QuantumSolutions) checkout next to this one (or `AZURE_SPEECH_KEY`
and `AZURE_SPEECH_REGION`); without it, `edge-tts` speaks the same voice
([SKILL.md](.agents/skills/qcs-video-producer/SKILL.md#prerequisites)).

You also need the .NET 10 SDK for the recorder, and a local copy of the
[QuantumSolutions](https://github.com/JackTelford/QuantumSolutions) site with fake data to record
([recording.md](.agents/skills/qcs-video-producer/references/recording.md)).

## Commands

| Command | What it does |
| --- | --- |
| `youtube.py auth [--no-browser]` | Signs in once and keeps the token outside the repository. Refuses any channel but Quantum Core Solutions. |
| `youtube.py channel` | Prints the channel the current credentials act for. |
| `youtube.py release <slug> --file <mp4>` | Creates the draft GitHub release `<slug>/vN` with the MP4 attached. |
| `youtube.py publish <slug> --file <mp4>` | Uploads from this machine instead of the workflow. |
| `youtube.py update <slug>... \| --all` | Pushes `video.json` to YouTube, adds missing playlists and a pending thumbnail. |
| `youtube.py chapters <slug> --build <dir>` | Computes the chapter times from an assembled build. |
| `youtube.py description <slug>` | Prints the description exactly as YouTube gets it, and checks it. |
| `youtube.py embed <slug> [--start s] [--end s]` | Prints the iframe for a page of the website. |
| `youtube.py index` | Rewrites the table of videos above. |

All of them are `python tools/youtube/youtube.py ...`. See [tools/youtube/README.md](tools/youtube/README.md).

## Workflows

| Workflow | Runs on | Does |
| --- | --- | --- |
| [Validate](.github/workflows/validate.yml) | Pull requests and pushes to `main` | Compiles the tools, checks every `video.json`, refuses video, audio and credential files, checks the README index. |
| [Publish video](.github/workflows/publish-video.yml) | A published release `<slug>/vN` (or by hand, with the tag) | Uploads the release's MP4 to the channel, records the YouTube id on `main`, links it in the release. |
| [YouTube metadata](.github/workflows/youtube-metadata.yml) | A change to `videos/*/video.json` on `main` (or by hand) | Pushes the title, description, tags and chapters to YouTube. |

The workflows need three repository secrets, `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET` and
`YOUTUBE_REFRESH_TOKEN` ([SETUP.md](SETUP.md), step 6), and the repository variable `YOUTUBE_CHANNEL_ID` is optional.

## Repository layout

```
.agents/skills/qcs-video-producer/   the skill: specification, scripts, recorder, template, references
.github/workflows/                   Validate, Publish video, YouTube metadata
branding/                            the AVA logo and icon, and the Open Sans fonts
tools/youtube/                       youtube.py: sign-in, releases, uploads, metadata, embeds, the index
videos/<slug>/                       one folder per video (never an MP4)
SETUP.md                             the one-time Google Cloud, YouTube and GitHub setup
PRIVACY.md                           the privacy policy of the OAuth app
```

## Privacy and safety

- Videos are uploaded **unlisted** unless their `video.json` says `"privacyStatus": "public"`.
- Every upload checks that the credentials act for the Quantum Core Solutions channel
  (`UCMbF2spAFDaG0VGWbN69naQ`), so a token for a personal channel never publishes.
- Videos are recorded on a local copy of the site with fake data and test keys only, then OCR-checked for real
  names, emails, phone numbers and tokens before publishing.
- `client_secret.json` and the YouTube token are git-ignored and never leave the machine except as GitHub secrets.

## Credits

The pipeline is adapted from [OrchardCMS/OrchardCore.Videos](https://github.com/OrchardCMS/OrchardCore.Videos) by the
Orchard Core team (BSD-3-Clause). Open Sans is under the Apache License 2.0. See [NOTICE](NOTICE).
