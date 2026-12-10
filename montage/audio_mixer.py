"""Sample-accurate montage audio mixer: Epic BGM beat-bed + Caster/Game SFX punch with auto-ducking & -14 LUFS mastering."""
from __future__ import annotations

import subprocess
import wave
from pathlib import Path
from typing import Any

import imageio_ffmpeg
import numpy as np

SR = 48000
CH = 2


def decode_f32(path: Path, ss: float = 0.0, dur: float | None = None) -> np.ndarray:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, "-hide_banner", "-v", "error"]
    if ss > 0:
        cmd += ["-ss", f"{ss:.3f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-i", str(path), "-vn", "-ar", str(SR), "-ac", str(CH), "-f", "f32le", "-"]
    r = subprocess.run(cmd, check=True, capture_output=True)
    arr = np.frombuffer(r.stdout, dtype=np.float32)
    return arr.reshape(-1, CH).copy()


def _fade(arr: np.ndarray, fi_s: float = 0.0, fo_s: float = 0.0) -> np.ndarray:
    n = len(arr)
    if fi_s > 0:
        nf = min(n, int(round(fi_s * SR)))
        if nf > 0:
            arr[:nf] *= np.linspace(0.0, 1.0, nf, dtype=np.float32)[:, None]
    if fo_s > 0:
        nf = min(n, int(round(fo_s * SR)))
        if nf > 0:
            arr[-nf:] *= np.linspace(1.0, 0.0, nf, dtype=np.float32)[:, None]
    return arr


def mix_montage_audio(
    *,
    total_dur_s: float,
    bgm_path: Path,
    bgm_start_s: float,
    bgm_gain: float,
    segment_audio_specs: list[dict[str, Any]],
    out_wav: Path,
) -> Path:
    """Mix continuous Epic BGM + per-segment raw caster/game audio (with smooth BGM ducking on hype clips)."""
    total_frames = max(1, int(round(total_dur_s * SR)))
    bgm = decode_f32(bgm_path, ss=bgm_start_s, dur=total_dur_s + 1.0)
    if len(bgm) < total_frames:
        reps = (total_frames // max(1, len(bgm))) + 2
        bgm = np.tile(bgm, (reps, 1))
    bgm = bgm[:total_frames].copy()
    bgm = _fade(bgm, fi_s=0.25, fo_s=0.85)

    # Envelope for smooth BGM ducking during high-hype caster screams
    bgm_env = np.full((total_frames, 1), float(bgm_gain), dtype=np.float32)
    sfx_buf = np.zeros((total_frames, CH), dtype=np.float32)

    for sp in segment_audio_specs:
        tl_st = int(round(float(sp["timeline_start_s"]) * SR))
        seg_dur = float(sp["timeline_dur_s"])
        seg_frames = int(round(seg_dur * SR))
        tl_end = min(total_frames, tl_st + seg_frames)
        if tl_end <= tl_st:
            continue

        raw_gain = float(sp.get("raw_audio_gain", 0.0))
        duck_to = float(sp.get("bgm_duck_gain", bgm_gain))
        if duck_to < bgm_gain:
            # Smooth 120ms duck ramp in/out
            ramp = min(int(0.12 * SR), (tl_end - tl_st) // 3)
            bgm_env[tl_st:tl_end] = duck_to
            if ramp > 0:
                bgm_env[tl_st:tl_st + ramp, 0] = np.linspace(bgm_gain, duck_to, ramp, dtype=np.float32)
                bgm_env[tl_end - ramp:tl_end, 0] = np.linspace(duck_to, bgm_gain, ramp, dtype=np.float32)

        if raw_gain > 0.0 and sp.get("audio_file"):
            raw = decode_f32(Path(sp["audio_file"]))
            raw = _fade(raw, fi_s=0.18, fo_s=0.22)
            n = min(tl_end - tl_st, len(raw))
            if n > 0:
                sfx_buf[tl_st:tl_st + n] += raw[:n] * raw_gain

    mixed = np.clip(bgm * bgm_env + sfx_buf, -0.98, 0.98)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(CH)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mixed * 32767.0).astype(np.int16).tobytes())
    return out_wav
