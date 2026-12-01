# The Quantum Core Solutions video specification

Every Quantum Core Solutions video follows these values. They are applied by `scripts/brand.py`, `scripts/narrate.py`,
`scripts/assemble.py` and `scripts/recorder/Scene.cs`; change them there, and here, never for a single video.

## Output

| Setting | Value | Why |
|---|---|---|
| Resolution | 1920x1080 | Full HD: sharp text on any screen. |
| Frame rate | 30 fps | Smooth cursor movement, small files. |
| Video codec | H.264 High, `yuv420p`, `-preset veryslow -crf 30 -tune stillimage`, `-x264-params ref=8:bframes=8:b-adapt=2:me=umh:subme=10:aq-mode=3`, keyframe every 30 s | Plays everywhere; screen content compresses well, and small text stays crisp at CRF 30. The slower search makes the file about 15% smaller than `-preset slow` at the same or better quality (SSIM against the master). |
| Audio codec | AAC, 48 kbps, 48 kHz, mono | Speech only: higher rates add about 2 MB per 10 minutes and nothing audible. |
| Container | MP4 with `-movflags +faststart` | Starts playing before it's fully downloaded. |
| Size | Under 25 MB for the encode. Videos are published on YouTube (upload `build/master.mp4` or the encode) and never committed to this repository or the QuantumSolutions repository | A 9-minute overview is about 9 MB. |
| Master | `build/master.mp4`, CRF 16, AAC 192 kbps stereo | Kept in the workspace to encode again without rebuilding. |
| Captions | WebVTT and SRT, at most about 13 words each, split at sentence ends | Accessibility, and viewing without sound. |

## Layout

- **Background**: deep navy `#0A0F1A`, with a blurred teal glow in the top right corner and a faint orange glow in
  the bottom left, the two colors of the AVA orb.
- **Header** (recordings and slides): the AVA icon, 58 px high, at x = 96, centered on y = 47; "Quantum Core
  Solutions" in Open Sans Bold 26 px; a thin divider; the chapter title in Open Sans SemiBold 34 px; on the right, a
  cyan pill with the chapter label ("CHAPTER 3") in Open Sans Bold 22 px, navy.
- **Recordings**: scaled to 1728x972 (90%), centered horizontally, 14 px from the bottom, with a soft shadow and a
  3 px `#00D4FF` rounded border.
- **Slides**: a heading in Open Sans Bold 52 px at y = 150, underlined by a 100x6 px cyan bar; content from y = 240,
  within 96 px margins.
- **Code panels**: `#080C15` with a window bar (red, yellow and green dots) and the file name; Consolas (or the
  closest monospace font), 22 to 28 px; the syntax colors of the Visual Studio Code dark theme; at most about 20
  lines per panel.
- **Cards**: the opening and closing cards show the full AVA logo (520 px high) over the video's title, a cyan bar,
  and the subtitle (`quantumcoresolutions.net` on the closing card). Chapter cards show the AVA icon (180 px high),
  "CHAPTER N" in cyan, the chapter's title and subtitle.

## Branding

- Logo: `branding/AVA-Logo.png`, the transparent AVA logo (the orb, "AVA" and "QUANTUM INTELLIGENCE"), drawn for dark
  backgrounds and used as it is, cropped to what it draws.
- Icon: `branding/AVA-Icon.png`, the bold AVA orb, transparent, legible down to the 58 px of the header.
- Fonts: Open Sans, from `branding/fonts` (Regular, SemiBold, Bold, ExtraBold, Light; Apache License 2.0 in
  `LICENSE.txt`).
- Colors (sampled from the AVA logo set):

| Name | Hex | Use |
|---|---|---|
| AVA cyan | `#00D4FF` | Accents, frame, pills, highlight rings, click ripples, captions in the page |
| AVA orange | `#FF8E00` | Second accent, the bottom-left glow |
| Deep teal | `#017D9D` | The top-right glow |
| Navy | `#080E1A` | Text on cyan (white on bright cyan is hard to read) |
| White | `#FFFFFF` | Titles |

## Recording

- Chromium, headless, through Playwright for .NET, captured with the DevTools screencast at the full device resolution (1920x1080, JPEG quality 95), scaled down to the frame by ffmpeg with Lanczos.
- Viewport 1536x864 CSS pixels, device scale factor 1.25, light color scheme, `en-US` locale.
- A drawn cursor (white arrow with a dark outline), a cyan ripple on each click, cyan highlight rings with an
  optional cyan caption in navy text, all injected in the page by `Scene.cs`.
- The cursor moves with ease-in-out over 25 steps; typing at 25 to 90 ms per character; each step holds until its
  narration ends, plus 0.45 s.
- The admin menu is collapsed in builder-like screens, so the subject has the whole width.
- A fresh local copy of the QuantumSolutions site with realistic but fake data and test keys only. Never record real
  customers, sales leads, Messenger conversations, accounts, credentials, or tokens: use an init script
  (`VIDEO_INIT_SCRIPT`) that replaces any leftover real names if a site was not made from scratch.

## Timing

| Element | Duration |
|---|---|
| Opening and closing cards | 1.0 s + narration + 1.4 s, fading in and out |
| Chapter cards | 2.6 s, no narration |
| Slides | 0.6 s lead on the first, 0.25 s on the others; 0.5 s between slides; 1.0 s tail on the last |
| Recordings | 0.7 s before the first step, 1.0 s after the last narration, 0.35 s fades |

## Voice

- `en-US-AvaMultilingualNeural` at `+2%` rate: a warm, clear voice that shares its name with the AVA brand, the same
  in every Quantum Core Solutions video. `scripts/narrate.py` gets it from Azure AI Speech with the company's Speech
  key, as 24 kHz mono MP3 at 48 kbps, and from `edge-tts` 7.3.1 or later (the same voice and format) when no key is
  found. Each step's stamp names the engine, so a video is never narrated with two engines.
- Pronunciation fixes in `SPOKEN` (`scripts/narrate.py`), such as "ASP.NET" spoken as "A.S.P. .NET" and "SaaS" as
  "sass". The captions keep the written form.
- Letters said one by one are written as an abbreviation with periods ("A.S.P.", "C.S.V."), so the voice says them
  at a natural pace, the way people say an initialism. Never separate the letters with commas ("A, S, P"): the voice
  pauses almost a second after each letter. Never with spaces only ("A S P"): the letters run together. A person
  confirms each new spelling with a sample from `scripts/pronounce.py` before it's used.
