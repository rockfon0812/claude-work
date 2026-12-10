"""Lightweight BGM beat & drop detector using FFmpeg PCM decoding + NumPy spectral/onset flux (no heavy librosa dependency)."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import imageio_ffmpeg
import numpy as np


def analyze_bgm_beats(bgm_path: Path, max_sec: float = 45.0, sr: int = 22050) -> dict[str, Any]:
    """Return strong onset/beat timestamps (sec) and highest-energy drop window."""
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    r = subprocess.run(
        [ff, "-hide_banner", "-v", "error", "-i", str(bgm_path), "-t", f"{max_sec:.2f}",
         "-vn", "-ar", str(sr), "-ac", "1", "-f", "f32le", "-"],
        check=True, capture_output=True,
    )
    x = np.frombuffer(r.stdout, dtype=np.float32)
    hop = int(sr * 0.05)  # 50ms hop
    n_frames = max(1, len(x) // hop)
    rms = np.array([float(np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2))) for i in range(n_frames)], dtype=np.float32)

    # Positive energy flux (onset strength)
    flux = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    thresh = float(np.mean(flux) + 1.35 * np.std(flux))
    beats: list[float] = []
    min_gap_frames = 8  # >= 0.40s between detected strong beats
    last_f = -min_gap_frames
    for i in range(1, len(flux) - 1):
        if flux[i] >= thresh and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]:
            if i - last_f >= min_gap_frames:
                beats.append(round(i * 0.05, 2))
                last_f = i

    # Smoothed energy curve to find major musical drop (1.5s rolling window)
    win = 30
    if len(rms) > win:
        smooth = np.convolve(rms, np.ones(win) / win, mode="valid")
        drop_idx = int(np.argmax(np.diff(smooth, prepend=smooth[0])))
        drop_sec = round(drop_idx * 0.05, 2)
    else:
        drop_sec = 0.0

    return {
        "bgm_path": str(bgm_path),
        "analyzed_sec": round(len(x) / sr, 2),
        "drop_sec": drop_sec,
        "peak_sec": round(int(np.argmax(rms)) * 0.05, 2),
        "strong_beats": beats,
    }
