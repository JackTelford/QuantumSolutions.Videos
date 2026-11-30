# Contributing a video

1. **Branch**: `git checkout -b video/<slug>`. A slug is lowercase words with hyphens, such as
   `ava-messenger-overview`.
2. **Start the folder** from the template:

   ```bash
   cp -r .agents/skills/qcs-video-producer/templates/video videos/<slug>
   ```

3. **Make the video** with the [qcs-video-producer skill](.agents/skills/qcs-video-producer/SKILL.md): write
   `storyboard.json` and `video.json`, narrate, record on a local copy of the site with fake data, assemble, write the
   chapters, and check the frames for private data.
4. **Check it**:

   ```bash
   python tools/youtube/youtube.py description <slug>   # the title, description and chapters YouTube accepts
   python tools/youtube/youtube.py index                # the table in README.md
   ```

5. **Open a pull request** with `videos/<slug>/` and `README.md` only. Never attach or commit the MP4: share it on the
   draft release, or a shared drive. The **Validate** workflow must pass.
6. **After the merge**, create the draft release and publish it to send the video to YouTube:

   ```bash
   python tools/youtube/youtube.py release <slug> --file videos/<slug>/build/master.mp4
   ```

## What a video folder keeps

| Kept in git | Never committed |
|---|---|
| `README.md`, `video.json`, `thumbnail.jpg`, `storyboard.json`, `slides.py`, `recorder/Scenes*.cs`, seed data files, `durations.json`, `<output>.srt`, `<output>.vtt` | MP4s, MP3s, `audio/`, `clips/`, `build/`, `shots/`, `state.json`, mask scripts, `App_Data` copies, `.env` files, keys, credentials |

## Writing rules

- Say what the software does, in the present tense. No "new", "now", "in this release", version numbers, or hype
  ("powerful", "seamless", "simply").
- Name UI elements exactly as they're labeled on screen.
- A title is at most 100 characters: `<Feature>: <benefit> | Quantum Core Solutions`.
- Videos stay `unlisted` until the owner asks for `public`.
