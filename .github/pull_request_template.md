<!-- A video's folder, videos/<slug>/. See CONTRIBUTING.md. Never attach or commit the MP4 itself. -->

**Video:** `videos/<slug>/`
**Watch it:** <!-- a link to the MP4: a shared drive, or a draft release -->
**Website pages that embed it:** <!-- pages of quantumcoresolutions.net, also listed in video.json's embeddedIn -->

- [ ] `videos/<slug>/` (and `README.md`) only, with no MP4 or audio file
- [ ] Recorded on a local copy with fake data and test keys, and checked for private data
- [ ] `video.json`: title of 100 characters or fewer, description, chapters (each 10 seconds or more), links
- [ ] `thumbnail.jpg`, and captions for a narrated video
- [ ] `python tools/youtube/youtube.py description <slug>` runs without an error
- [ ] `python tools/youtube/youtube.py index` updated the table in `README.md`
