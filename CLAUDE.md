## Producing videos

Use the `qcs-video-producer` skill in `.agents/skills/qcs-video-producer`. Each video is a folder in `videos/<slug>/`;
never commit an MP4, an audio file, a sign-in (`state.json`), a mask script with real names, a YouTube client secret
or token, a `.env` file, or a copy of a site's `App_Data`.

Record a local copy of the QuantumSolutions site with fake data and test keys only, never the production site, and
never real customers, sales leads, Messenger conversations, emails, phone numbers or keys.

## Publishing videos

Videos go to YouTube **unlisted** by default: `privacyStatus` is `unlisted` in every `video.json` and in the template,
and `youtube.py` uses `unlisted` when it's missing. The playlists it creates are unlisted too. Make a video `public`
only when the owner asks for it, by changing its `video.json` (a published video's privacy is then changed in YouTube
Studio). Publish through a release `<slug>/v<N>` of JackTelford/QuantumSolutions.Videos, after the video's folder is
merged to `main`. Never publish to YouTube, create a release, or publish a release without the owner's go-ahead.

Every command that writes to YouTube checks that the credentials act for the Quantum Core Solutions channel
(`UCMbF2spAFDaG0VGWbN69naQ`, @quantumcoresolutions). Don't weaken that check.

## Before a commit

```bash
python -m compileall -q tools .agents/skills/qcs-video-producer/scripts
python tools/youtube/youtube.py description <slug>
python tools/youtube/youtube.py index
```
