# Night Service

**[Listen to the story](https://az9713.github.io/eleven-dubbing-v2.5-demos/#speech) · [Listen to the song](https://az9713.github.io/eleven-dubbing-v2.5-demos/#song) · [Play all four recordings in order](https://az9713.github.io/eleven-dubbing-v2.5-demos/Night%20Service.mp3)**

What happens to a punchline or a melody when the words have to fit the same few seconds in another language? These two original recordings went through the ElevenLabs Dubbing Projects API as complete stereo mixes. Both projects and both completed targets reported **`dubbing_v2.5`**.

| Piece | Original | Dub | Duration per track |
| --- | --- | --- | ---: |
| The Last Train · short story | [English FLAC](https://az9713.github.io/eleven-dubbing-v2.5-demos/audio/speech-en.flac) | [Japanese FLAC](https://az9713.github.io/eleven-dubbing-v2.5-demos/audio/speech-ja.flac) | 16.67 s |
| Walk to the Sea · city pop | [Japanese MP3](https://az9713.github.io/eleven-dubbing-v2.5-demos/audio/song-ja.mp3) | [English FLAC](https://az9713.github.io/eleven-dubbing-v2.5-demos/audio/song-en.flac) | 26.04 s |

## Try it

Press **Play**, then switch between **A** (original) and **B** (dub) without losing your place. **Play both** plays the entire original followed by the dub. Select a bilingual line to jump to it. **Loop line** repeats the phrase while you change languages.

- **Speech** — Listen for the four-note station chime, then skip to 0:10 for the exchange across the platform. The source uses the George voice with Eleven v3, plus a locally synthesized train, chime and rain.
- **Song** — Switch at 0:05 as the vocal enters. Listen to how “the sound of your shoes clicking” fits over the guitar. Eleven Music v2 generated the Japanese performance from original lyrics. The source singer compresses the ending and appears to skip a few words. The player shows the intended Japanese lyrics alongside the English dub.

The [offline player](https://github.com/az9713/eleven-dubbing-v2.5-demos/raw/refs/heads/main/docs/index.html) contains all four recordings and both illustrations. Save the HTML and open it in a recent browser. Playback needs no account, API key or server.

## How the recordings were made

Codex created a project for each source, explicitly selected `dubbing_v2.5`, checked the source transcript, added one language target and downloaded the completed lossless audio. No manual vocal separation or replacement singing was used. The two published dub FLACs match the API downloads byte for byte. The continuous MP3 is a separate listening copy with level adjustments and short gaps.

[Development journey](DEVELOPMENT-JOURNEY.md) · [Model and SHA-256 record](verification.json) · [API client](produce.py) · [Player template](player.html)

The verification record summarizes authenticated responses with identifying fields removed. It lets you check file integrity. It is a project record, not an independently signed attestation. Matching duration alone cannot establish musical or translation accuracy.

## Rebuild or test locally

Use Python 3.13 and FFmpeg on your path. From the repository root, run the following for an **offline rebuild** using the included recordings.

```sh
python -m pip install numpy playwright
python build.py
python -m playwright install chromium
python check.py
```

The build assembles [the player](docs/index.html) from the template, [illustrations](art.py) and recordings. The browser test checks playback, switching, seeking, loops, sequencing and downloads. For a fresh **billable** production run, see [the production steps](DEVELOPMENT-JOURNEY.md#production-steps). Keep credentials local.

## Sources

The starting material was a supplied transcript of the [ElevenLabs demonstration](https://www.youtube.com/watch?v=uh7BBetf3AQ) and links to the [Dubbing app](https://elevenlabs.io/app/dubbing) and [product guide](https://elevenlabs.io/docs/eleven-creative/products/dubbing). The examples use original material. No audio from that video is included.

The [v2.5 capabilities guide](https://elevenlabs.io/docs/overview/capabilities/dubbing) documents full-mix singing and language support. The [API quickstart](https://elevenlabs.io/docs/eleven-api/guides/cookbooks/dubbing) describes project creation, billing and retrieval. The source generators use [text to speech](https://elevenlabs.io/docs/api-reference/text-to-speech/convert) and [music composition](https://elevenlabs.io/docs/api-reference/music/compose).
