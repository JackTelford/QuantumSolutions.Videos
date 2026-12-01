# One-time setup

Everything to configure, once, so that publishing a GitHub release of this repository uploads a video to the
[Quantum Core Solutions YouTube channel](https://www.youtube.com/@quantumcoresolutions).

Nothing here is stored in the repository. You end up with **3 secrets** in this repository's GitHub settings, plus
one token file on your machine.

| # | What | Where it ends up |
| --- | --- | --- |
| 1 | The GitHub repository | `JackTelford/QuantumSolutions.Videos` |
| 2 | Google Cloud project with the YouTube Data API | Google Cloud console |
| 3 | OAuth consent screen, published to production | Google Cloud console |
| 4 | OAuth client of type **Desktop app** | `tools/youtube/client_secret.json` (git-ignored) |
| 5 | Sign in as the channel | `~/.quantumsolutions-videos/youtube-token.json` (outside the repository) |
| 6 | Store the YouTube secrets | `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN` |
| 7 | Repository settings | Actions permissions; no branch rule that blocks the bot |
| 8 | Request the YouTube API audit | Needed before API uploads can be unlisted or public |
| 9 | Check it all works | |

You need: owner or manager access to the Quantum Core Solutions channel (it is a Brand Account managed by the
owner's Google account), admin access to this GitHub repository, Python 3.11+, and the
[GitHub CLI](https://cli.github.com/) (`gh auth login` once).

| Channel | Value |
| --- | --- |
| Name | Quantum-Core-Solutions |
| Handle | [@quantumcoresolutions](https://www.youtube.com/@quantumcoresolutions) |
| Channel id | `UCMbF2spAFDaG0VGWbN69naQ` (`CHANNEL_ID` in `tools/youtube/youtube.py`) |
| Studio | https://studio.youtube.com/channel/UCMbF2spAFDaG0VGWbN69naQ |
| Google Cloud project | `quantum-core-solutions-videos` ([console](https://console.cloud.google.com/auth/overview?project=quantum-core-solutions-videos)) |

> **Status (November 30, 2026):** steps 1 to 7 are done. The project exists, the YouTube Data API v3 is enabled, the
> consent screen is **In production**, the Desktop OAuth client exists, the channel is signed in, and the three
> secrets are stored, and the channel is verified by phone (custom thumbnails work). Step 8, the API audit, was
> submitted on November 30, 2026 and is waiting for Google's review ([docs/audit](docs/audit/FORM-ANSWERS.md)). Until
> it's approved, API uploads stay private: publish videos people can watch through YouTube Studio (step 8).

---

## 1. The GitHub repository

The repository is [`JackTelford/QuantumSolutions.Videos`](https://github.com/JackTelford/QuantumSolutions.Videos).
To work in it:

```bash
git clone https://github.com/JackTelford/QuantumSolutions.Videos.git
cd QuantumSolutions.Videos
pip install -r tools/youtube/requirements.txt
```

## 2. Create the Google Cloud project and enable the API

1. Open the [Google Cloud console](https://console.cloud.google.com/), signed in as the Google account that owns the
   Quantum Core Solutions channel.
2. Project picker (top bar) > **New project**. Name: `Quantum Core Solutions Videos`. **Create**, then select the
   project. No billing account is needed: the YouTube Data API is free within its quota.
3. **APIs & Services > Library**, search for **YouTube Data API v3**, open it, and click **Enable**.

## 3. Configure the OAuth consent screen, and publish it

The API only acts for a Google account that signed in and allowed access, which is what the consent screen is for.

1. Open **Google Auth Platform** (APIs & Services > OAuth consent screen). If it says it isn't configured, click
   **Get started**.
2. **App information**: app name `Quantum Core Solutions Videos`, user support email = the owner's email. **Next.**
3. **Audience**: choose **External**. **Next.**
4. **Contact information**: the owner's email. **Next**, accept the Google API Services User Data Policy, **Create**.
5. **Data Access** (left menu) > **Add or remove scopes**. In *Manually add scopes*, paste these two, **Add to
   table**, **Update**, then **Save**:

   ```
   https://www.googleapis.com/auth/youtube.upload
   https://www.googleapis.com/auth/youtube.force-ssl
   ```

6. **Branding** (left menu): Google keeps **Publish app** disabled until the app has a home page and a privacy policy
   on authorized domains. Set **Application home page** to `https://quantumcoresolutions.net/ai/` and **Application
   privacy policy link** to `https://quantumcoresolutions.net/ai/privacy-policy-page` (the site's `ai` tenant), add
   `quantumcoresolutions.net` under **Authorized domains**, and **Save**. Don't upload a logo: a logo makes Google
   require full app verification.
7. **Audience > Publishing status > Publish app** > **Confirm**, so it reads **In production**.

   > **Do not skip this.** While the app is in *Testing*, Google expires its refresh tokens after **7 days**, and the
   > `YOUTUBE_REFRESH_TOKEN` secret would stop working a week after you stored it. An unverified app in production
   > keeps working for the accounts that sign in to it; Google only shows them a warning screen first.

## 4. Create the OAuth client and save its JSON

1. **Google Auth Platform > Clients > Create client**.
2. Application type: **Desktop app**. Name: `Quantum Core Solutions Videos`. **Create.**
3. In the dialog, **Download JSON**.
4. Save it as `tools/youtube/client_secret.json` in this repository. `.gitignore` already excludes
   `client_secret*.json`; check with `git status` that it doesn't appear.

## 5. Sign in as the channel

```bash
python tools/youtube/youtube.py auth
```

A browser opens (with `--no-browser`, the command prints the URL to open instead).

1. Choose the Google account that owns the channel.
2. Google asks which channel or Brand Account to use: pick **Quantum-Core-Solutions** (`@quantumcoresolutions`), not
   the personal channel. The token is tied to that choice.
3. On *"Google hasn't verified this app"*, click **Advanced > Go to Quantum Core Solutions Videos (unsafe)**. That is
   expected for your own unverified app.
4. Tick both permissions (*Manage your YouTube videos* and *See, edit, and permanently delete your YouTube videos...*)
   and **Continue**.

The terminal prints `Signed in. Uploads go to the channel: Quantum-Core-Solutions (UCMbF2spAFDaG0VGWbN69naQ)`. If
you picked another channel, `auth` says so, deletes the token, and stops: run it again and pick the right one.

The token is saved in `~/.quantumsolutions-videos/youtube-token.json` (on Windows,
`C:\Users\<you>\.quantumsolutions-videos\youtube-token.json`), outside the repository. Its `refresh_token` is the
third secret below.

## 6. Store the YouTube secrets in GitHub

Run these from the repository folder. Each command reads the value from a pipe, so it never appears on screen or in
your shell history.

```bash
python -c "import json;print(json.load(open('tools/youtube/client_secret.json'))['installed']['client_id'],end='')" \
  | gh secret set YOUTUBE_CLIENT_ID --repo JackTelford/QuantumSolutions.Videos

python -c "import json;print(json.load(open('tools/youtube/client_secret.json'))['installed']['client_secret'],end='')" \
  | gh secret set YOUTUBE_CLIENT_SECRET --repo JackTelford/QuantumSolutions.Videos

python -c "import json,pathlib;print(json.loads((pathlib.Path.home()/'.quantumsolutions-videos'/'youtube-token.json').read_text())['refresh_token'],end='')" \
  | gh secret set YOUTUBE_REFRESH_TOKEN --repo JackTelford/QuantumSolutions.Videos
```

Or in the browser: repository **Settings > Secrets and variables > Actions > New repository secret**, one for each of
the three names, pasting the `client_id`, `client_secret` and `refresh_token` values from the two files.

## 7. Check the repository settings

1. **Settings > Actions > General > Actions permissions**: allow actions (the workflows use `actions/checkout` and
   `actions/setup-python`).
2. **Branch protection on `main`**: the **Record the YouTube id** step pushes to `main` as `github-actions[bot]`. If
   you add a rule that requires pull requests or status checks, add **GitHub Actions** to its bypass list
   (Settings > Rules > Rulesets > *Bypass list*), or the YouTube id is never recorded.
3. The workflows declare the permissions they need (`contents: write` for publishing), so the default workflow
   permissions can stay read-only.

## 8. Request the YouTube API audit (needed for unlisted and public uploads)

YouTube locks **every video uploaded through the API by an unaudited project to private**, even though the videos are
uploaded unlisted by default, and such a video **can't be made unlisted or public afterwards**, not even in YouTube
Studio. Until the project passes the audit, the workflow's uploads are only good for private tests. To publish a
video people can watch before then:

1. Upload the MP4 in [YouTube Studio](https://studio.youtube.com/channel/UCMbF2spAFDaG0VGWbN69naQ/videos) by hand.
2. Put its id in `video.json`: `"youtube": {"id": "...", "url": "https://youtu.be/...", "version": "v1"}`.
3. Merge it: the **YouTube metadata** workflow (or `python tools/youtube/youtube.py update <slug>`) then sets the
   title, description, chapters, tags, playlists and thumbnail from `video.json`. Those calls aren't restricted.

To unlock unlisted and public uploads, the free
[YouTube API Services audit and quota extension form](https://support.google.com/youtube/contact/yt_api_form) is
submitted once for the Google Cloud project of step 2. **It was submitted on November 30, 2026**; the review takes a
few weeks, and Google replies to the primary contact's email. Every answer, the diagrams, the Terms of Service document
and the evidence that were sent are in [docs/audit](docs/audit/FORM-ANSWERS.md). If Google asks for changes or a
re-audit, start from that file.

Once it's approved, nothing changes in this repository: the next release uploads with the `privacyStatus` of its
`video.json` (unlisted by default). Videos the API uploaded before the approval stay private.

Also verify the channel by phone (https://www.youtube.com/verify, or YouTube Studio > Settings > Channel > Feature
eligibility): custom thumbnails and videos longer than 15 minutes need it. Until then, a publish leaves
`"thumbnailPending": true` in `video.json`, and the next metadata update tries the thumbnail again.

## 9. Check that it all works

1. **Credentials**: `python tools/youtube/youtube.py channel` prints
   `Quantum-Core-Solutions (UCMbF2spAFDaG0VGWbN69naQ): expected`.
2. **Description**: copy `.agents/skills/qcs-video-producer/templates/video/` to `videos/test/`, then
   `python tools/youtube/youtube.py description test` prints the description as YouTube gets it. Delete
   `videos/test/` afterwards.
3. **Secrets exist**: `gh secret list --repo JackTelford/QuantumSolutions.Videos` lists `YOUTUBE_CLIENT_ID`,
   `YOUTUBE_CLIENT_SECRET` and `YOUTUBE_REFRESH_TOKEN`.
4. **First real video**: before the first one, try the whole chain with a short throwaway video whose `video.json`
   says `"privacyStatus": "private"`: a draft release, publishing it, the upload, and the commit that records the id.
   Then delete the test video in YouTube Studio, delete its release and tag, and remove its folder.

## Keeping it working

- **`invalid_grant` / "Token has been expired or revoked"** in a workflow log: the refresh token no longer works (the
  app was left in *Testing*, the password changed, or access was removed at
  https://myaccount.google.com/permissions). Run `auth` again and redo the `YOUTUBE_REFRESH_TOKEN` command of step 6.
- **"These credentials act for the channel ..."**: the token belongs to another channel. Run `auth` again, pick
  Quantum-Core-Solutions, and redo step 6.
- **`quotaExceeded`**: the day's quota is used (see [tools/youtube/README.md](tools/youtube/README.md)). Run the
  workflow again after midnight Pacific time (**Actions > Publish video > Run workflow**, with the release tag).
- **Never** commit `client_secret.json` or the token file, or paste them in an issue. If one leaks, delete the OAuth
  client in the Google Cloud console and revoke the app at https://myaccount.google.com/permissions, then redo steps 4
  to 6.
