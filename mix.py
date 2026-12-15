"""Build the station soundscape underneath the dry narration."""

import subprocess

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

sr = 48000
voice = np.frombuffer(
    subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            "private/voice.mp3",
            "-ac",
            "1",
            "-ar",
            str(sr),
            "-f",
            "f32le",
            "-",
        ]
    ),
    dtype="<f4",
).astype(float)
voice *= 0.76 / np.max(np.abs(voice))
offset = int(sr * 2.2)
n = len(voice) + offset + int(sr * 1.35)
t = np.arange(n) / sr
rng = np.random.default_rng(32)


def noise(lo, hi):
    x = sosfilt(
        butter(3, [lo, hi], fs=sr, btype="bandpass", output="sos"), rng.normal(size=n)
    )
    return x / x.std()


def bell(t0, pitch, vol):
    u = np.maximum(t - t0, 0)
    return (
        vol
        * (1 - np.exp(-u * 180))
        * np.exp(-u * 2.3)
        * (
            np.sin(2 * np.pi * pitch * u)
            + 0.23 * np.sin(2 * np.pi * pitch * 2.003 * u)
            + 0.06 * np.sin(2 * np.pi * pitch * 4.05 * u)
        )
    )


b = np.zeros(n)
for s, p in [(0.28, 659.25), (0.59, 493.88), (0.9, 587.33), (1.22, 392)]:
    b += bell(s, p, 0.103) + bell(s + 0.112, p, 0.015)
train = (
    noise(60, 250) * 0.019
    + noise(380, 820) * 0.005
    + 0.012 * np.sin(2 * np.pi * (215 * t - 2.7 * t * t))
)
train *= np.exp(-t / 3.5)
layers = []
for i in range(2):
    rain = noise(1100, 7900) * 0.0036 + noise(150, 1800) * 0.0052
    for _ in range(760):
        k = rng.integers(0, n - 2400)
        u = t[:2400]
        rain[k : k + 2400] += (
            rng.uniform(0.002, 0.027)
            * np.sin(6.283 * u * (rng.uniform(850, 4300) + u * 12000))
            * np.exp(-u * 155)
        )
    bed = (
        rain * (1 + 0.09 * np.sin(2.7 * t))
        + train * (0.94 + (-1) ** i * 0.38 * np.cos(t * 0.68))
        + np.roll(b, i * 12)
    )
    bed *= np.minimum(1, t / 0.15) * np.minimum(1, (t[-1] - t) / 1.12)
    bed[offset : offset + len(voice)] += voice
    layers.append(bed)
mix = np.array(layers).T
assert abs(mix).max() < 1
sf.write("docs/audio/speech-en.flac", mix, sr, subtype="PCM_16")
print(t[-1], abs(mix).max())
