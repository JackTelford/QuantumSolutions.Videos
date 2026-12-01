"""Generates the narration of a video: one mp3 per step of storyboard.json, with the Quantum Core Solutions voice, and
durations.json, which the recorder and the assembly read.

Usage: python narrate.py <workspace> [--force]

Only the steps whose text (or speech engine) changed are generated again.

The voice comes from Azure AI Speech, with the company's Speech key. The key is read when the script runs and is never
printed or written anywhere:
1. AZURE_SPEECH_KEY and AZURE_SPEECH_REGION, when both are set;
2. otherwise OrchardCore:QuantumCoreSolutions_AzureSpeech in the site's appsettings.json: the file QCS_APPSETTINGS
   names, or ../QuantumSolutions/src/QuantumSolutions.Web/App_Data/appsettings.json next to this repository.
Without a key, it falls back to edge-tts (the same Ava voice through the free Microsoft Edge speech service).
"""
import asyncio
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

import imageio_ffmpeg

# The voice of every Quantum Core Solutions video: Ava, a warm, clear voice that matches the AVA brand. See
# references/specs.md.
VOICE = "en-US-AvaMultilingualNeural"
RATE = "+2%"
# The same format edge-tts produces, so the assembly gets the same audio whichever engine made it.
AZURE_FORMAT = "audio-24khz-48kbitrate-mono-mp3"
REPOSITORY = Path(__file__).resolve().parents[4]
APPSETTINGS = REPOSITORY.parent / "QuantumSolutions/src/QuantumSolutions.Web/App_Data/appsettings.json"

# How the voice must say words it misreads. The subtitles keep the written form. A storyboard can add its own in
# "spoken"; add the ones that apply to every video here.
SPOKEN = {
    "ASP.NET": "A.S.P. .NET",
    "SaaS": "sass",
}


def spoken(text, overrides):
    for written, said in {**SPOKEN, **overrides}.items():
        text = text.replace(written, said)
    return text


def duration(path):
    result = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", result.stderr).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def azure_credentials():
    """The Azure Speech key and region, or None. Never print what this returns."""
    key, region = os.environ.get("AZURE_SPEECH_KEY"), os.environ.get("AZURE_SPEECH_REGION")
    if key and region:
        return key, region, "AZURE_SPEECH_KEY"
    settings = Path(os.environ.get("QCS_APPSETTINGS", APPSETTINGS))
    if not settings.is_file():
        return None
    speech = json.loads(settings.read_text(encoding="utf-8-sig")).get("OrchardCore", {}).get(
        "QuantumCoreSolutions_AzureSpeech", {})
    if speech.get("SubscriptionKey") and speech.get("Region"):
        return speech["SubscriptionKey"], speech["Region"], settings.name
    return None


class AzureSpeech:
    """Azure AI Speech text to speech through its REST API: one request a step, no SDK."""

    def __init__(self, key, region):
        self.key, self.region = key, region
        self.name = f"azure:{region}"

    def _save(self, text, path):
        ssml = (f"<speak version='1.0' xml:lang='en-US'><voice name={quoteattr(VOICE)}>"
                f"<prosody rate={quoteattr(RATE)}>{escape(text)}</prosody></voice></speak>")
        request = urllib.request.Request(
            f"https://{self.region}.tts.speech.microsoft.com/cognitiveservices/v1", data=ssml.encode("utf-8"),
            headers={"Ocp-Apim-Subscription-Key": self.key, "Content-Type": "application/ssml+xml",
                     "X-Microsoft-OutputFormat": AZURE_FORMAT, "User-Agent": "QuantumSolutions.Videos"})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                path.write_bytes(response.read())
        except urllib.error.HTTPError as error:
            if error.code in (401, 403):
                # Not worth retrying: the key or the region is wrong. Don't show the key.
                raise SystemExit(f"Azure Speech refused the key (HTTP {error.code}): check the key and the region "
                                 f"({self.region}).")
            raise RuntimeError(f"Azure Speech HTTP {error.code}") from None

    async def save(self, text, path):
        await asyncio.to_thread(self._save, text, path)


class EdgeSpeech:
    """The fallback: the same voice through the free Microsoft Edge speech service."""
    name = "edge-tts"

    async def save(self, text, path):
        import edge_tts
        await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(path))


def speech_engine():
    credentials = azure_credentials()
    if credentials:
        key, region, source = credentials
        print(f"voice: {VOICE} through Azure AI Speech ({region}, key from {source})", flush=True)
        return AzureSpeech(key, region)
    print(f"voice: {VOICE} through edge-tts (no Azure Speech key found; see the top of narrate.py)", flush=True)
    return EdgeSpeech()


async def synthesize(engine, text, path):
    """Synthesizes one step. The speech service can hang or refuse requests when it throttles, or drop the stream and
    leave a cut-off file, so each try has a timeout and a result much shorter than the words need (about 0.4 s a word)
    is retried."""
    words = len(text.split())
    for attempt in range(6):
        try:
            await asyncio.wait_for(engine.save(text, path), timeout=90)
            if words < 6 or duration(path) / words >= 0.27:
                return
            print(f"  {path.name} looks cut off ({duration(path):.1f} s for {words} words), retrying", flush=True)
        except Exception as error:
            if attempt == 5:
                raise
            print(f"  {path.name}: {type(error).__name__}, retrying", flush=True)
        if attempt == 5:
            raise RuntimeError(f"{path.name} is still cut off after 6 tries")
        await asyncio.sleep(5 * (attempt + 1))


async def main():
    workspace = Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else ".").resolve()
    force = "--force" in sys.argv
    storyboard = json.loads((workspace / "storyboard.json").read_text(encoding="utf-8"))
    overrides = storyboard.get("spoken", {})
    audio = workspace / "audio"
    audio.mkdir(exist_ok=True)
    durations = {}
    engine = speech_engine()

    for chapter in storyboard["chapters"]:
        for clip in chapter["clips"]:
            for step in clip["steps"]:
                text = spoken(step["text"], overrides)
                path = audio / f"{step['id']}.mp3"
                stamp = audio / f"{step['id']}.txt"
                # The stamp names the engine too, so switching engines narrates every step again: a video never mixes
                # two engines.
                signature = f"{engine.name}\n{text}"
                if force or not path.exists() or not stamp.exists() or stamp.read_text(encoding="utf-8") != signature:
                    print("narrating", step["id"], flush=True)
                    await synthesize(engine, text, path)
                    stamp.write_text(signature, encoding="utf-8")
                durations[step["id"]] = round(duration(path), 2)

    (workspace / "durations.json").write_text(json.dumps(durations, indent=1), encoding="utf-8")
    print(f"{len(durations)} steps, {sum(durations.values()) / 60:.1f} minutes of narration")


if __name__ == "__main__":
    asyncio.run(main())
