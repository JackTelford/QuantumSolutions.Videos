# Publishing to YouTube

`youtube.py` publishes the videos of this repository to the Quantum Core Solutions YouTube channel
(https://www.youtube.com/@quantumcoresolutions) through the YouTube Data API v3, and keeps each video's YouTube
metadata in its `video.json`.

```bash
pip install -r tools/youtube/requirements.txt
python tools/youtube/youtube.py auth                                   # once per machine
python tools/youtube/youtube.py channel                                # which channel the credentials act for
python tools/youtube/youtube.py release <slug> --file <mp4>             # draft release; publishing it uploads
python tools/youtube/youtube.py publish <slug> --file <mp4>             # or upload from this machine
python tools/youtube/youtube.py update <slug>                          # after editing video.json
python tools/youtube/youtube.py chapters <slug> --build videos/<slug>/build
python tools/youtube/youtube.py description <slug>                     # preview what YouTube gets
python tools/youtube/youtube.py embed <slug> [--start s] [--end s]     # the iframe for a page of the website
python tools/youtube/youtube.py index                                  # rewrite the table in README.md
```

## Publishing a video

A video goes to YouTube when its **release is published**:

1. Merge the video's folder to `main` (storyboard, scenes, captions, `thumbnail.jpg`, `video.json`).
2. Create the draft release of its next version, with the MP4 attached:

   ```bash
   python tools/youtube/youtube.py release <slug> --file videos/<slug>/build/master.mp4
   ```

   This tags `<slug>/v1` (then `v2`, ...) on `main`. A draft is visible only to the repository's collaborators: watch
   the video on the release page.
3. **Publish the release** on GitHub. The **Publish video** workflow then:
   - checks that the credentials act for the Quantum Core Solutions channel, and stops otherwise;
   - uploads the MP4, **unlisted** unless `video.json`'s `privacyStatus` says otherwise, with the title, description,
     chapters, links, tags, captions, thumbnail and playlists of `video.json` (scheduled with `publishAt` when it is
     set);
   - makes the previous version unlisted when this is `v2` or later, since YouTube can't replace a video's file;
   - commits the YouTube id to `video.json` and the README index, and adds the link to the release notes.

To run it again for a release (after adding a missing secret, say), use **Actions > Publish video > Run workflow**
with the tag. Once the id is recorded, a rerun refuses to upload the same version twice.

Changing a published video's title, description or chapters needs no release: edit `video.json` and merge, and the
**YouTube metadata** workflow updates YouTube.

> A published release is public in a public repository, and so is its MP4. Keep `"privacyStatus": "private"` or
> `"unlisted"` in mind: the release asset can be downloaded by anyone even when the YouTube video is unlisted. Delete
> the asset from the release after publishing if the video must stay private.

### Repository secrets and variables

| Name | Kind | What it is |
| --- | --- | --- |
| `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET` | secrets | The OAuth client (SETUP.md, step 4) |
| `YOUTUBE_REFRESH_TOKEN` | secret | The `refresh_token` in the token file `auth` writes (SETUP.md, step 5) |
| `YOUTUBE_CHANNEL_ID` | variable (optional) | Overrides `CHANNEL_ID` in `youtube.py` (`UCMbF2spAFDaG0VGWbN69naQ`) |

**[SETUP.md](../../SETUP.md) walks through every step, with the exact commands.**

## Signing in

The API only acts for a Google account that signed in and granted access. `auth` runs the OAuth flow with the client
in `tools/youtube/client_secret.json` (git-ignored; or `YOUTUBE_CLIENT_SECRETS`), and saves the token in
`~/.quantumsolutions-videos/youtube-token.json` (or `YOUTUBE_TOKEN`), outside the repository. Pick the
**Quantum-Core-Solutions** channel in Google's account picker: `auth` refuses any other channel and deletes the token.
In GitHub Actions, the three secrets above are used instead.

## Privacy

Videos are uploaded **unlisted** by default: the template has `"privacyStatus": "unlisted"`, `publish` falls back to
`unlisted` when it's missing, and the playlists it creates are unlisted. Anyone with the link (or a page that embeds
it) can watch an unlisted video, but it doesn't show on the channel or in search. To make one public, set
`"privacyStatus": "public"` before its release, or change it in YouTube Studio afterwards.

## What the API allows, and what it doesn't

- **Uploads from an unaudited API project are locked to private.** YouTube restricts every video uploaded through
  `videos.insert` by a project that hasn't passed its
  [API compliance audit](https://support.google.com/youtube/contact/yt_api_form) to private viewing. Either request the
  audit once (free, a few weeks), or upload in YouTube Studio and use this tool for everything else (captions,
  thumbnail, metadata updates and the index), which isn't restricted. Record a Studio upload's id in `video.json` as
  `"youtube": { "id": "...", "url": "https://youtu.be/...", "version": "v1" }`.
- **Quota**: a project gets 10,000 units a day by default, reset at midnight Pacific time. Check the cost of each call
  in Google's [quota calculator](https://developers.google.com/youtube/v3/determine_quota_cost) and your project's
  **APIs & Services > YouTube Data API v3 > Quotas** page: captions (400 units) are the largest part of a publish, so
  a full publish (upload, captions, thumbnail, playlists) allows on the order of a dozen or more videos a day. The
  audit form can ask for more.
- **Brief errors**: YouTube sometimes answers 409 or 5xx for a moment, for example when a video is added to a playlist
  that was just created. The tool tries such a call again a few times. If a publish fails after the upload, the
  workflow still records the id, and `update` adds the playlists and thumbnail that are missing.
- **Custom thumbnails** need a channel verified by phone. When YouTube refuses one, the video keeps
  `"thumbnailPending": true`, and the next `update` of that video tries again. Remove the flag once its log says the
  thumbnail is set.
- **Not in the API**: end screens, cards, monetization and pinning a comment are set in YouTube Studio.
- **AI disclosure**: uploads declare synthetic media (`containsSyntheticMedia`), because the narration is a neural
  voice.
- **Chapters** come from the timestamps in the description; the first must be `0:00`, there must be at least three,
  and each must be at least 10 seconds long.
