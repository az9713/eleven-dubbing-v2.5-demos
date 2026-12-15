"""Run from this folder. Network writes are opt-in, billable and cached."""

import json
import sys
import time
import warnings
from pathlib import Path

from dotenv import dotenv_values

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import requests

sys.stdout.reconfigure(encoding="utf-8")
cache = Path("private")
cache.mkdir(exist_ok=True)
media = Path("docs/audio")
media.mkdir(exist_ok=True, parents=True)


def call(method, path, **kwargs):
    key = next(
        v
        for k, v in dotenv_values(".env", interpolate=False).items()
        if k.upper() == "ELEVENLABS_API_KEY"
    )
    try:
        r = requests.request(
            method,
            "https://api.elevenlabs.io/v1/" + path,
            headers={"xi-api-key": key},
            timeout=(12, 240),
            allow_redirects=False,
            **kwargs,
        )
    except requests.RequestException as exc:
        raise SystemExit(type(exc).__name__ + " during API request") from None
    if not 200 <= r.status_code < 300:
        try:
            d = r.json()["detail"]
            status = (
                d.get("status") if isinstance(d, dict) else [x.get("loc") for x in d]
            )
        except Exception:
            status = "unavailable"
        raise SystemExit(
            f"API error {r.status_code} {str(status).replace(key, '[removed]')[:120]}"
        )
    return r


def remaining():
    j = call("GET", "user/subscription").json()
    return j["character_limit"] - j["character_count"]


def save(p, j):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(j, ensure_ascii=False, indent=2), encoding="utf8")
    tmp.replace(p)


def source(track):
    if track == "song":
        p = media / "song-ja.mp3"
        path = "music?output_format=auto"
        styles = [
            "Japanese city pop",
            "bright 104 bpm night drive groove",
            "expressive solo female lead singing in Japanese, clear diction up front",
            "syncopated clean electric guitar",
            "sparkling electric piano",
            "melodic bass and tight drums",
            "warm polished stereo production",
        ]
        lyrics = "終電を逃したら\n海まで歩こう\n君の靴音が\n私のリズム\n朝が来るまで\n二人で歩こう"
        body = {
            "model_id": "music_v2",
            "composition_plan": {
                "chunks": [
                    {
                        "text": "[Chorus]\n" + lyrics,
                        "duration_ms": 23000,
                        "positive_styles": styles,
                        "negative_styles": [
                            "backing vocals",
                            "spoken word",
                            "rap",
                            "long intro",
                        ],
                        "context_adherence": "high",
                    },
                    {
                        "text": "[Instrumental outro, resolving final chord]",
                        "duration_ms": 3000,
                        "positive_styles": ["electric piano", "short ending"],
                        "negative_styles": ["vocals"],
                        "context_adherence": "high",
                    },
                ]
            },
        }
    else:
        p = cache / "voice.mp3"
        path = "text-to-speech/JBFqnCBsd6RMkjVDRZzb?output_format=mp3_44100_192"
        story = "At midnight, I missed the last train. Across the platform, a woman in a yellow raincoat started laughing. “What’s so funny?” I asked. “You,” she said. “You’re still running.”"
        body = {
            "model_id": "eleven_v3",
            "text": story,
            "language_code": "en",
            "voice_settings": {"stability": 0.5},
        }
    if p.exists():
        return
    if remaining() < 1100:
        raise SystemExit("Low balance")
    save(cache / (track + "-input.json"), body)
    r = call("POST", path, json=body)
    assert "audio" in r.headers.get("Content-Type", "") and len(r.content) > 4000
    p.write_bytes(r.content)
    print(p, len(r.content), remaining())


def dub(track, stage):
    src, dst, filename = (
        ("en", "ja", "speech-en.flac")
        if track == "speech"
        else ("ja", "en", "song-ja.mp3")
    )
    record = cache / (track + ".json")
    path = "dubbing/project"
    if not record.exists():
        if stage != "prepare":
            raise SystemExit("Prepare first")
        import subprocess

        f = media / filename
        length = float(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "csv=p=0",
                    str(f),
                ]
            )
        )
        if length > 30 or remaining() < length * 220 + 500:
            raise SystemExit("Check duration and balance")
        with f.open("rb") as fp:
            p = call(
                "POST",
                path,
                files={
                    "file": (
                        filename,
                        fp,
                        "audio/flac" if src == "en" else "audio/mpeg",
                    )
                },
                data={
                    "source_language": src,
                    "model_id": "dubbing_v2.5",
                    "reference": "Night Service / " + track,
                },
            ).json()
        save(record, {"project_id": p["project_id"]})
    state = json.loads(record.read_text())
    path += "/" + state["project_id"]

    def wait(url, done):
        last = None
        for _ in range(100):
            j = call("GET", url).json()
            status = j["status"]
            if status != last:
                print(track, status, flush=True)
            last = status
            if status == done:
                return j
            if status in ("failed", "stale"):
                raise SystemExit(status)
            time.sleep(4)
        raise SystemExit("Timed out")

    p = wait(path, "ready")
    print(p["model_id"], p["media"]["duration_s"], "remaining", remaining())
    if p["model_id"] != "dubbing_v2.5":
        raise SystemExit("Unexpected model")
    if stage == "prepare":
        url = path
    else:
        path += "/language"
        if "language_id" not in state:
            if len(p["language_ids"]) > 1:
                raise SystemExit("Multiple targets")
            state["language_id"] = (
                p["language_ids"][0]
                if p["language_ids"]
                else call("POST", path, json={"target_language": dst}).json()[
                    "language_id"
                ]
            )
            save(record, state)
        url = path + "/" + state["language_id"]
        lang = wait(url, "completed")
        if lang["target_language"] != dst or lang["model_id"] != "dubbing_v2.5":
            raise SystemExit("Unexpected language or model")
        out = cache / (track + "-lossless")
        if not out.exists():
            try:
                link = lang["outputs"]["lossless_audio"]
                assert link.startswith("https://")
                r = requests.get(link, timeout=90)
                assert r.ok and len(r.content) > 10000
                out.write_bytes(r.content)
            except Exception:
                raise SystemExit("Could not download signed output") from None
        print(out.stat().st_size)
    segs = call("GET", url + "/transcript").json()["segments"]
    clean = [
        {k: s.get(k) for k in ("start_s", "end_s", "text", "translation")} for s in segs
    ]
    save(cache / (track + "-" + stage + ".json"), clean)
    print(clean)


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "balance":
        print(remaining())
    elif stage in ("source", "prepare", "dub") and sys.argv[2] in ("speech", "song"):
        if stage == "source":
            source(sys.argv[2])
        else:
            dub(sys.argv[2], stage)
