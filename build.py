"""Offline build. Requires Python, numpy, ffmpeg and the four recordings."""

import base64
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np

from art import sleeve

out = Path("docs")
audio = out / "audio"
for name, lang in (("song", "en"), ("speech", "ja")):
    raw = Path("private") / (name + "-lossless")
    if raw.exists():
        assert raw.read_bytes()[:4] == b"fLaC"
        shutil.copyfile(raw, audio / f"{name}-{lang}.flac")
names = ["speech-en.flac", "speech-ja.flac", "song-ja.mp3", "song-en.flac"]
data = []
inputs = []
for name in names:
    f = audio / name
    inputs += ["-i", str(f)]
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(f),
            "-ar",
            "48000",
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    a = np.frombuffer(raw, dtype="<f4").reshape(-1, 2)
    peaks = np.array([np.max(abs(seg)) for seg in np.array_split(a, 300)])
    data.append(
        dict(
            file=name,
            duration=len(a) / 48000,
            peaks=np.round((peaks / peaks.max()) ** 0.65 * 100).astype(int).tolist(),
            b64=base64.b64encode(f.read_bytes()).decode(),
        )
    )
assert (
    data[0]["duration"] == data[1]["duration"]
    and data[2]["duration"] == data[3]["duration"]
)
filters = (
    ";".join(
        f"[{i}:a]aresample=48000,volume={-1 if i < 2 else -5}dB,apad=pad_dur={1.4 if i == 1 else 0.65}[a{i}]"
        for i in range(4)
    )
    + ";[a0][a1][a2][a3]concat=n=4:v=0:a=1[mix]"
)
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        *inputs,
        "-filter_complex",
        filters,
        "-map",
        "[mix]",
        "-b:a",
        "256k",
        "-metadata",
        "title=Night Service — Speech EN to JA / Song JA to EN",
        str(out / "Night Service.mp3"),
    ],
    check=True,
)
page = Path("player.html").read_text(encoding="utf8")
art = [
    "data:image/svg+xml;base64," + base64.b64encode(sleeve(i).encode()).decode()
    for i in (0, 1)
]
(out / "index.html").write_text(
    page.replace("__SLEEVES__", json.dumps(art)).replace("__AUDIO__", json.dumps(data)),
    encoding="utf8",
)
