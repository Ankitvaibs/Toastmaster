"""Audio loading and silence detection."""
from __future__ import annotations

import os
import subprocess
import tempfile
import wave

import numpy as np

SR = 16000


def to_wav(path: str) -> str:
    """Convert any audio file (m4a, mp3, ogg, webm, wav...) to 16 kHz mono WAV with ffmpeg."""
    out = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    cmd = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", path,
           "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", out]
    subprocess.run(cmd, check=True)
    return out


def read_wav(path: str) -> np.ndarray:
    with wave.open(path, "rb") as w:
        data = w.readframes(w.getnframes())
    return np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0


def silences(samples: np.ndarray, min_len: float = 0.25, rel_db: float = 30.0):
    """Silent stretches, with the threshold set relative to the recording's own loud parts.

    Returns a list of (start, end) in seconds.
    """
    hop = int(0.01 * SR)
    win = int(0.025 * SR)
    if len(samples) < win:
        return []
    n = 1 + (len(samples) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    rms = np.sqrt(np.mean(samples[idx] ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    loud = np.percentile(db, 95)
    floor = np.percentile(db, 5)
    thr = max(loud - rel_db, floor + 6)
    quiet = db < thr
    out, start = [], None
    for i, q in enumerate(quiet):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * 0.01 >= min_len:
                out.append((start * 0.01, i * 0.01 + 0.015))
            start = None
    if start is not None and (n - start) * 0.01 >= min_len:
        out.append((start * 0.01, n * 0.01))
    return out


def cleanup(path: str) -> None:
    try:
        os.remove(path)
    except OSError:
        pass
