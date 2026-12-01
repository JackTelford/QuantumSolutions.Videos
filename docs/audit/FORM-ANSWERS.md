# YouTube API Services audit: form answers

The answers given on the [Audit and Quota Extension Form](https://support.google.com/youtube/contact/yt_api_form),
and the files uploaded from this folder. **[OWNER]** marks what only the owner gave or attested; those details aren't
kept here.

**Submitted on November 30, 2026** for project 108070661519, waiting for Google's review (a few weeks). Use this file
if Google asks for changes or a re-audit.

## Section 1: Request type

- **Reason:** Complete a compliance audit to request for additional quota. (The audit is what lifts the
  "private only" lock on API uploads; the quota itself stays at the default, see Section 5.)

## Section 2: Organization and contact information

| Field | Answer |
| --- | --- |
| Applying as | An organization |
| Your full legal name | **[OWNER]** |
| Organization's legal name | **[OWNER]** (for example "Quantum Core Solutions" or its registered LLC name) |
| Parent company | (leave empty unless there is one) |
| Primary website | https://quantumcoresolutions.net/ai/ |
| Country, street, city, state, postal code | **[OWNER]** |
| Category | Technology/Software Development |
| Organization size | Startup (fewer than 10 employees) |
| Primary contact | **[OWNER]** name and email |
| Technical and business contacts | Same as primary contact |

## Section 3: Business model and Google contacts

- **Organization's work as it relates to YouTube:** Quantum Core Solutions builds AI customer-service software
  (the AVA assistant for websites and Facebook Messenger). We publish our own product demos, walkthroughs and tutorial
  videos to our own YouTube channel, @quantumcoresolutions, and embed them on our website. The API client is an
  internal command-line tool and GitHub Actions workflow that uploads those videos to our channel and keeps their
  titles, descriptions, chapters, captions, thumbnails and playlists in step with our source repository. It does not
  access any other channel or any viewer's data.
- **Target audience:** Internal Users.
- **Monetization:** Free service (we do not charge users). The tool is internal and not sold.
- **Ads on or within YouTube content:** Not applicable.
- **Google / YouTube representative:** No, I do not have a Google representative.
- **How did you learn about the API:** Google Developer Documentation.
- **Content Owner IDs, Google Ads customer IDs:** None.

## Section 4: API client overview and access

| Field | Answer |
| --- | --- |
| API client name | Quantum Core Solutions Videos |
| Contains "YouTube" | No |
| Primary access URL | https://github.com/JackTelford/QuantumSolutions.Videos |
| Privacy policy URL | https://quantumcoresolutions.net/ai/privacy-policy-page |
| Terms of service URL | https://github.com/JackTelford/QuantumSolutions.Videos/blob/main/TERMS.md |
| Publicly accessible | No: an internal tool run by the channel owner from the command line and GitHub Actions |
| Demo account | None (no user-facing web app). Special instructions: the full source, setup and workflows are public in the repository above; `tools/youtube/youtube.py` is the client. **[OWNER]** ticks the demo-account acknowledgment, which the form requires either way. |

## Section 5: Use cases and quota

| Field | Answer |
| --- | --- |
| Number of projects | 1 |
| Google Cloud project number | 108070661519 (project id `quantum-core-solutions-videos`) |
| Use case categories | Video Uploading & Account Management; Internal Company Tool |
| Requires Google sign-in (OAuth 2.0) | Yes: the channel owner signs in once with a Desktop OAuth client |
| Derived metrics and data storage policies | Not asked (the form shows it only for analytics use cases) |
| Expected usage | A few uploads a week; well under 3,000 units a day |
| API methods used (endpoints) | `youtube.channels.list`, `youtube.videos.insert`, `youtube.videos.update`, `youtube.captions.insert`, `youtube.thumbnails.set`, `youtube.playlists.list`, `youtube.playlists.insert`, `youtube.playlistItems.list`, `youtube.playlistItems.insert` (the nine calls in `tools/youtube/youtube.py`) |
| Quota requested | No change / Default quota (10k quota points) |
| `youtube.videos.insert`: Total Per Day Quota | 100 (the default; uploads have their own daily limit of 100 calls, 1 quota each) |
| `youtube.videos.insert`: Detailed Justification | Default quota, no increase requested. The tool uploads only our own product demo and tutorial videos to our own channel (@quantumcoresolutions), one upload per published GitHub release: about 1-3 videos a week and never more than 5 in a day, well within the default 100 videos.insert calls per day. |

**Required evidence (Project #1):**

| Upload | File |
| --- | --- |
| Privacy policy screenshots | `privacy-policy-page.png` (whole page), `privacy-policy-youtube-section.png` (the YouTube API Services section) |
| Homepage screenshot with the privacy-policy link | `homepage-footer.png` (footer with the **Privacy** and **YouTube** links), `homepage.png` (whole page) |
| Terms of Service documentation | `terms.pdf` (or `terms.png`), from `TERMS.md` |
| Conditional evidence (OAuth = Yes; Video Uploading / Internal Company Tool) | `oauth-upload-evidence.pdf`: the OAuth flow (`oauth-1-choose-account.png`), scopes (`oauth-2-scopes.png`), consent screen (`oauth-3-audience.png`), revocation (`oauth-4-revocation.png`), the upload workflow run (`upload-1-workflow-run.png`), and the complete upload script and workflow. Built from `oauth-upload-evidence.html`. |

## Section 6: Additional evidence

| Upload | File |
| --- | --- |
| Architecture diagram | `architecture.png` |
| User flow diagrams | `userflow.png` |

## Section 7: Attestations

**[OWNER]** read and ticked every attestation (YouTube API Terms, Google Privacy Policy, Developer Policies,
termination, demo-account waiver, truthfulness, data-usage consent, support recording), solved the reCAPTCHA and
clicked **Submit**.

## Website changes made for the audit

Both shipped in [JackTelford/QuantumSolutions#134](https://github.com/JackTelford/QuantumSolutions/pull/134) and are
live (November 30, 2026):

1. **Home page (`/ai/`) footer**: **Privacy** links to `/ai/privacy-policy-page` and **YouTube** to the channel.
2. **Privacy policy**: a **YouTube API Services** section that says the tool uses YouTube API Services, links the
   YouTube Terms of Service and the Google Privacy Policy, says what YouTube data is accessed and kept, how to revoke
   access (https://myaccount.google.com/permissions), the 7-day token deletion, and the embeds' cookies.

The screenshots in this folder were taken after that deploy.
