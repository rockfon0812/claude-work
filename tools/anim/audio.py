"""聲音：旁白語音合成（沿用 make_short.tts：edge-tts＋發音校正詞典＋逐詞時間）、音量包絡（對嘴用）、混音。"""
from __future__ import annotations

import hashlib
import re
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

from common import DATA, FFMPEG, ROOT

SR = 48000
CACHE = DATA / "anim" / "cache" / "tts"
VOICE = "zh-CN-YunyangNeural"   # 使用者固定偏好（zh-TW-YunJheNeural 伺服器端壞了）


def synth(text: str, voice: str = VOICE, rate: str = "+0%") -> tuple[Path, list]:
    """合成旁白（有快取），回傳 (mp3 路徑, 逐詞時間 [(起, 訖, 詞)])。"""
    from make_short import tts   # 同一套 edge-tts 呼叫與 assets/tts_pronunciation.json 替換

    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.md5(f"{voice}|{rate}|{text}".encode("utf-8")).hexdigest()[:16]
    mp3, js = CACHE / f"{key}.mp3", CACHE / f"{key}.json"
    if mp3.exists() and js.exists() and mp3.stat().st_size > 1000:
        return mp3, [tuple(w) for w in json.loads(js.read_text(encoding="utf-8"))]
    words = tts(text, mp3, voice, rate)
    js.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    return mp3, words


def decode(path: Path, sr: int = SR) -> np.ndarray:
    """任何音檔 → 單聲道 float32（-1..1）。"""
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(p), "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw[: len(raw) // 2 * 2], dtype=np.int16).astype(np.float32) / 32768.0


def envelope(x: np.ndarray, fps: int, sr: int = SR) -> np.ndarray:
    """每格的響度（0–1），用 95 百分位正規化；給對嘴選嘴型。"""
    hop = sr // fps
    n = len(x) // hop + 1
    pad = np.zeros(n * hop, dtype=np.float32)
    pad[: len(x)] = x
    rms = np.sqrt((pad.reshape(n, hop) ** 2).mean(axis=1))
    ref = np.percentile(rms[rms > 1e-4], 95) if np.any(rms > 1e-4) else 1.0
    env = np.clip(rms / max(ref, 1e-6), 0, 1)
    # 輕微平滑（前後各半格），嘴巴不會抖
    k = np.array([0.25, 0.5, 0.25])
    return np.convolve(env, k, mode="same")


def trim_tail(x: np.ndarray, sr: int = SR, thresh: float = 0.004) -> float:
    """語音最後一個有聲的位置（秒），用來算場景長度。"""
    idx = np.where(np.abs(x) > thresh)[0]
    return (idx[-1] / sr) if len(idx) else 0.0


def _fade(n: int, ln: int, out: bool) -> np.ndarray:
    ln = max(1, min(ln, n))
    f = np.ones(n, dtype=np.float32)
    ramp = np.linspace(0, 1, ln, dtype=np.float32)
    if out:
        f[-ln:] = ramp[::-1]
    else:
        f[:ln] = ramp
    return f


def _loop(m: np.ndarray, n: int, xf: float = 1.5) -> np.ndarray:
    """配樂鋪滿 n 個樣本：先裁掉頭尾靜音，接縫用 xf 秒交叉淡化（11-25 ep01 在 355 秒循環處斷音 0.76 秒）。"""
    nz = np.nonzero(np.abs(m) > 1e-3)[0]
    if len(nz):
        m = m[nz[0]:nz[-1] + 1]
    if len(m) >= n:
        return m[:n].copy()
    k = min(int(xf * SR), len(m) // 4)
    out = m.copy()
    up = np.linspace(0, 1, k, dtype=np.float32)
    while len(out) < n:
        seam = out[-k:] * up[::-1] + m[:k] * up
        out = np.concatenate([out[:-k], seam, m[k:]])
    return out[:n]


def _bgm_track(n: int, segs: list, xf: float = 1.2) -> np.ndarray:
    """segs：[(開始秒, 配樂檔或 None, 音量倍率)]，依開始時間排序。每段從它開始鋪到下一段開始；
    換曲時前後各延伸 xf/2 秒交叉淡化；同一首連續就不重新開始。"""
    out = np.zeros(n, dtype=np.float32)
    merged = []
    for t0, path, vol in sorted(segs, key=lambda x: x[0]):
        if merged and merged[-1][1] == path and merged[-1][2] == vol:
            continue
        merged.append((t0, path, vol))
    h = int(xf * SR / 2)
    for i, (t0, path, vol) in enumerate(merged):
        a = int(t0 * SR)
        b = int(merged[i + 1][0] * SR) if i + 1 < len(merged) else n
        if path is None or b <= a:
            continue
        a0 = max(0, a - (h if i > 0 else 0))
        b0 = min(n, b + (h if i + 1 < len(merged) else 0))
        m = decode(path)
        if len(m) == 0:
            continue
        seg = _loop(m, b0 - a0) * float(vol)
        env = np.ones(b0 - a0, dtype=np.float32)
        if i > 0:
            k = min(2 * h, len(env))
            env[:k] = np.linspace(0, 1, k, dtype=np.float32)
        else:
            env *= _fade(len(env), int(1.0 * SR), False)
        if i + 1 < len(merged):
            k = min(2 * h, len(env))
            env[-k:] *= np.linspace(1, 0, k, dtype=np.float32)
        out[a0:b0] += seg * env
    return out


def _write_wav(x: np.ndarray, out: Path) -> None:
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())


def measure_lufs(path: Path) -> tuple[float, float]:
    """(整合響度 LUFS, true peak dBTP)，用 ffmpeg ebur128。"""
    r = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true:framelog=quiet",
                        "-f", "null", "-"], capture_output=True)
    err = r.stderr.decode("utf-8", "replace")
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    return (float(i[-1]) if i else -70.0, float(tp[-1]) if tp else 0.0)


def mix(total: float, voices: list[tuple[float, np.ndarray]], bgm, bgm_vol: float,
        sfx: list[tuple[float, Path, float]], out: Path, loudness: float | None = -14.0) -> Path:
    """voices：[(開始秒, 單聲道樣本)]；bgm：配樂檔、None，或分段 [(開始秒, 檔或 None, 音量倍率)]（場景換曲時交叉淡化）；
    旁白時配樂自動壓低（ducking）；sfx：[(秒, 檔, 音量)]。
    loudness：最後整支做線性響度正規化（一個增益＋限幅，跟 make_short 長片一樣），目標 LUFS，預設 -14、true peak 約 -1 dBTP。"""
    n = int(total * SR) + 1
    vo = np.zeros(n, dtype=np.float32)
    for t0, x in voices:
        a = int(t0 * SR)
        b = min(n, a + len(x))
        if b > a:
            vo[a:b] += x[: b - a]
    mixv = vo.copy()
    if bgm is not None and not isinstance(bgm, list):
        bgm = [(0.0, bgm, 1.0)]
    if bgm:
        m = _bgm_track(n, bgm)
        # 旁白包絡（0.25 秒平滑）→ 壓低配樂
        win = int(0.25 * SR)
        act = (np.abs(vo) > 0.01).astype(np.float32)
        ker = np.ones(win, dtype=np.float32) / win
        act = np.clip(np.convolve(act, ker, mode="same") * 3, 0, 1)
        gain = bgm_vol * (1 - 0.45 * act)
        mixv += m * gain * _fade(n, int(1.5 * SR), True)
    for t0, p, vol in sfx:
        s = decode(p) * float(vol)
        a = int(t0 * SR)
        b = min(n, a + len(s))
        if b > a:
            mixv[a:b] += s[: b - a]
    if loudness is None:
        peak = np.max(np.abs(mixv)) if len(mixv) else 1.0
        if peak > 0.98:
            mixv *= 0.98 / peak
        _write_wav(mixv, out)
        return out
    # 先寫一份留足餘裕的暫存量響度，再一次增益＋限幅（alimiter 上限 0.84 ≈ -1.5 dBFS，true peak 約 -1 dBTP）
    peak = float(np.max(np.abs(mixv))) if len(mixv) else 1.0
    pre_gain = 0.5 / peak if peak > 0 else 1.0
    tmp = out.with_name(out.stem + "_premix.wav")
    _write_wav(mixv * pre_gain, tmp)
    measured, _ = measure_lufs(tmp)
    gain_db = float(loudness) - measured if measured > -60 else 0.0
    # 限幅器會吃掉一點響度：量成品、再補差額，最多 3 次（誤差 0.3 LU 內就停）
    for _ in range(3):
        r = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp), "-af",
                            f"volume={gain_db:.2f}dB,alimiter=limit=0.84:attack=2:release=50:level=false",
                            "-c:a", "pcm_s16le", "-ar", str(SR), str(out)], capture_output=True)
        if r.returncode != 0:
            raise RuntimeError("響度正規化失敗：" + r.stderr.decode("utf-8", "replace")[-400:])
        got, _ = measure_lufs(out)
        if measured <= -60 or abs(got - float(loudness)) <= 0.3:
            break
        gain_db += float(loudness) - got
    tmp.unlink(missing_ok=True)
    return out
