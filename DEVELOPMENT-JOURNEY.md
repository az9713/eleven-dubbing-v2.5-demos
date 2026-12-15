# Development Journey — Night Service

**Date** · 2026-12-15  
**Deliverable** · [Listen on GitHub Pages](https://az9713.github.io/eleven-dubbing-v2.5-demos/)  
**Opening request** · “Read the sources in cwd”  
**Final artifacts** · [Standalone player](docs/index.html), [four recordings](docs/audio/) and [continuous MP3](docs/Night%20Service.mp3)

## 1. The brief grew from reading a transcript to producing a record

The initial folder contained one text file. It held links to ElevenLabs, a YouTube demonstration and a timestamped transcript. The demonstration described dubbing speech and song directly from a finished mix.

The next request set the direction. “now can you create a couple showcases : speech and songs to showcase the dubbing api mentioned in the sources ?  i perfer english <-> japanese.”

The user supplied a local credential and required confidentiality. That part of the exchange stays private. The two examples divide the directions between them. Speech goes from English to Japanese. Song goes from Japanese to English. A listener can hear both directions in under a minute and a half.

The user then asked for convenient HTML playback, model confirmation, a README with sources, a GitHub release and a record of how Codex made it. The requested repository did not exist. Given a choice of local preparation, a private repository or public hosting, the user selected a public repository and GitHub Pages.

## 2. Starting with a transcript and a working API key

The first Git probe returned `fatal: not a git repository (or any of the parent directories): .git`. There was no earlier application or asset library to extend.

Python 3.13, FFmpeg, FFprobe, NumPy, SciPy, SoundFile, Requests, python-dotenv, Playwright, Chromium, Git and the GitHub CLI were already installed on Windows. No development server was necessary.

The web reader could access the [product guide](https://elevenlabs.io/docs/eleven-creative/products/dubbing). The app returned “This page has no readable lines.” The video reader reported “URL https://www.youtube.com/watch?v=uh7BBetf3AQ is not accessible via this tool.” The supplied transcript provided the demo's content. No demo audio was extracted.

The local ElevenLabs dubbing, text-to-speech and music skills provided the request patterns. The [current capabilities guide](https://elevenlabs.io/docs/overview/capabilities/dubbing) and [quickstart](https://elevenlabs.io/docs/eleven-api/guides/cookbooks/dubbing) settled the model question. The local dubbing skill still showed v2 in its examples. The new model needed the literal ID `dubbing_v2.5`.

The client reads the key case-insensitively from a local environment file. The authenticated subscription, projects and voices endpoints all returned HTTP 200. The signed audio downloads used separate requests without the API key.

## 3. Two scenes from the same night

### A missing train

The first piece needed enough silence to hear the timing. A traveler misses the last train. A woman laughs at him. The joke depends on what he is still doing.

Eleven v3 read the English script in the stock George voice, with stability 0.5. The dry performance runs about 13.12 seconds. [mix.py](mix.py) added a 2.2-second lead-in and a 1.35-second tail. The output is stereo FLAC at 48 kHz.

A four-note station signal descends from E to B, rises to D and resolves to G. Filtered noise and a falling oscillator suggest the departing train. Short decaying chirps sit over two bands of noise for the rain. A fixed random seed keeps the sound design repeatable.

These elements give the ear something to follow before the first spoken word. They also make the dubbing task harder than translating a dry studio recording.

### A walk to the sea

The second piece answers the first. If we miss the last train, why not walk to the sea?

[produce.py](produce.py) sent an original six-line Japanese lyric to Eleven Music `music_v2`. The plan requested a solo female lead, clean syncopated guitar, electric piano, melodic bass and tight drums. A 23-second chorus leads into a three-second instrumental ending. The rendered MP3 decodes to 26.04 seconds.

The voice enters around five seconds into the mix. A guitar figure continues underneath the words. That gives the listener a useful reference when switching languages.

## 4. The transcript and the performance disagree

The song exposed the most interesting failure. The API placed the first source segment at 7.22 seconds, well after the singer began. It split 歩こう between 歩 and こう。 It transcribed 靴音 with an extra syllable. The written ending was 朝が来るまで / 二人で歩こう. The source performance sounds closer to 朝が来る / 歩こう.

Those differences arose at two stages. The music generator had already compressed the lyric. Transcription then divided the words awkwardly. The English dub still sang “Until morning comes, let’s keep walking.” That line conveys the main idea but loses the explicit “the two of us.”

The player displays the intended Japanese lyric and discloses the discrepancy. It uses manually chosen phrase boundaries based on listening. They are approximate and shared across each pair. For speech, the API grouped nearly the entire story into a single second segment. The player splits that segment around the exchange so the punchline is easy to replay.

The source transcript was reviewed before adding each target. Neither project received segment edits or a second generation. Keeping the first results makes the imperfection audible. A cleaned-up re-performance would answer a different question.

### Production steps

The included recordings are sufficient for playback and the offline build. The following steps illustrate a **new, billable run**. Use a separate working copy, a fresh private cache and a local `.env` with your own `ELEVENLABS_API_KEY`. Do not put the key in a shell command, browser script or commit.

Install FFmpeg and FFprobe. Install the Python dependencies in an isolated environment.

```sh
python -m pip install requests python-dotenv numpy scipy soundfile
python produce.py balance
```

To dub the **included** original mixes again, skip source generation. To generate **new** originals, start in a scratch copy without the bundled media in `docs/audio/`. The client skips an existing song. The mixing step writes a new speech file.

```sh
python produce.py source speech
python mix.py
python produce.py source song
```

Prepare each project and inspect the resulting source transcript. Project creation incurs the first language charge. A successful creation leaves an ID in the ignored local cache. Preserve that cache when resuming.

```sh
python produce.py prepare speech
python produce.py prepare song
```

Add one language per project, download the two FLACs and build.

```sh
python produce.py dub speech
python produce.py dub song
python build.py
```

The client posts multipart media to `/v1/dubbing/project`, polls to `ready`, adds the language at `/language`, then polls the target to `completed`. Reads of the language result supply temporary lossless download links. Two creation calls per pair still require several HTTP reads.

If a write times out before the client saves an ID, inspect the account before retrying. Blind retries risk duplicate charges. The credit guard is a rough estimate. It cannot guarantee the price on another plan.

Generation is stochastic. A fresh take needs new cue points, captions, durations and verification hashes. The included [verification record](verification.json) and [tests](check.py) describe this release.

## 5. What Codex used

Codex handled the work inline. No subagents were involved. The user requested the Claude `/dev-journey` skill for this retrospective. Codex read the local skill and followed its structure using the active session record.

| Component | Role in this build |
| --- | --- |
| Python and Requests | Generate the source audio, submit finished mixes and fetch target transcripts and lossless audio. |
| NumPy, SciPy and SoundFile | Synthesize the station ambience and write the English mix. |
| FFmpeg and FFprobe | Inspect real durations and tags, decode audio, compute waveform peaks and assemble the MP3 listening copy. |
| [art.py](art.py) | Draw two deterministic SVG sleeves with a coastal railway, a passenger in yellow and a sunrise over the sea. |
| [build.py](build.py) | Inline the sleeves, waveform data and recordings into one portable HTML file. |
| [player.html](player.html) | Use Web Audio for synchronized playback, Canvas for the waveform and ordinary HTML buttons for navigation. |
| Playwright and Chromium | Exercise the controls and compare downloaded audio with repository files. |
| Ruff, Git and GitHub CLI | Format Python, stage an explicit file list and publish from `main` with Pages rooted at `/docs`. |

A dark interface with a warm accent matches the night setting. The mobile layout shrinks the sleeve to keep the controls in reach. The page uses no third-party fonts, scripts or analytics.

Both recordings in a pair start at the same audio-clock time. A language change ramps gain between the sources with a seven-millisecond time constant. Native audio loop points keep a repeated phrase independent of the screen refresh rate. The single-file approach costs roughly 8.9 MB for the HTML, including the audio. It also makes the player usable offline.

## 6. What went wrong, and the fixes

1. A documentation lookup returned `undefined` when the reader result was treated as an object with a content field. Reading the returned text directly exposed the actual guide.
2. The local Python environment emitted a `RequestsDependencyWarning` about urllib3 and character decoding packages. Requests succeeded. The client scopes warning suppression to the import. A new installation should use an isolated environment.
3. Long audio previews were sometimes replaced by `[omitted 1 audio items ...]`. Short, overlapping excerpts made the vocal entries and ending audible. Preview conversion did not alter the release masters.
4. A mono analysis pass appeared to show peaks above full scale. FFmpeg's downmix changed the numbers. Measuring the actual stereo channels showed maxima around 0.77 and 0.84 for speech and 0.90 and 1.00 for the Japanese and English song. A full-scale peak merits care. It does not on its own prove clipping.
5. The repository lookup returned HTTP 404. The user chose public creation. GitHub CLI created the repository and the local branch uses the public handle and its GitHub no-reply identity.
6. Windows refused the original output directory rename with “Access to the path [local path redacted] is denied.” The build switched to a fresh `docs/` folder and copied the four masters. The old staging directory stays outside Git.
7. The first privacy check stopped at `AssertionError: docs/index.html`. A short local identifier appeared by coincidence in the case-folded Base64 text. The corrected check split out all six embedded payloads, decoded them and inspected the HTML and the actual media separately. No content exemption was needed.

The account balance fell by 6,464 credits across source creation and dubbing. Early balance reads lagged the work. The figure is an observed aggregate change, not an itemized invoice or a quote for a future run. No quota error interrupted production.

## 7. Verification

Both authenticated project responses and both target responses returned `dubbing_v2.5`. Both targets reported `completed`. A fresh download of each API output matched its published FLAC byte for byte. The public record contains model IDs, languages, durations and SHA-256 hashes. It omits account data, project IDs and signed links.

At 48 kHz, the speech pair each decoded to 800,160 sample frames. The song pair each decoded to 1,249,920. Equal frame counts allow the player to switch without repositioning. They say nothing about whether a singer placed a particular syllable on the right beat.

The first two seconds of the song also gave a useful caution. The highest normalized waveform cross-correlation of the mono signals was about 0.36. The groove sounds similar, but the two waveforms differ even before the lead vocal. This test cannot isolate which processing stage changed the sound.

Codex inspected desktop and phone-width screenshots. The Chromium checks exercised synchronized playback, A/B switching, pause, seeking, native looping and the transition between versions. They verified all four downloaded files against the release hashes. Phone-width emulation does not test Safari or a physical phone.

After GitHub Pages reported a successful build, the same Chromium tests passed against the public URL. The four direct recording links and the continuous MP3 each returned HTTP 200 and the same bytes as their local files.

The vendor's reported word error improvement was outside the scope of this pair of examples. No native-speaker panel or controlled music benchmark was run.

## 8. Where things stand

[Play the story](https://az9713.github.io/eleven-dubbing-v2.5-demos/#speech) or [play the song](https://az9713.github.io/eleven-dubbing-v2.5-demos/#song). The [README](README.md) is the entry point for listeners and source links. The repository retains the generation scripts and public verification record. Credentials, working files and the supplied transcript stay local.

The strongest follow-up experiment would hold the instrumental arrangement fixed and compare the vocal timing against an isolated guide vocal. The present full mixes support listening comparisons. They do not separate timing changes in the singer from changes in the accompaniment.
