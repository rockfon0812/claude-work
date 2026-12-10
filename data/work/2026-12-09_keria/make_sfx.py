"""熊博士研究筆記的固定音效：用 numpy 合成（不從網路下載）。輸出 assets/sfx/notebook/*.wav（48 kHz 立體聲 16-bit）。

  page_flip  翻頁：紙張掠過的沙聲（帶通雜訊由低掃到高）＋落下的輕拍
  stamp      蓋章：橡皮章壓下的悶響（低頻衰減正弦＋短促擠壓聲）
  pen_circle 紅筆圈選：麥克筆在紙上畫兩圈的沙沙聲（雜訊依筆劃節奏起伏）
  pen_write  手寫：較短促的筆劃沙聲（寫字、寫便條）
  rewind     倒帶：磁帶倒轉的上升嗡聲＋快速咔噠
  book_close 闔書：風聲收攏＋厚紙板合上的低拍
  pin        圖釘：短促的「啪」＋小金屬叮
用法： python make_sfx.py
"""
import wave
from pathlib import Path

import numpy as np

SR = 48000
OUT = Path(__file__).resolve().parents[3] / "assets" / "sfx" / "notebook"
rng = np.random.default_rng(7)


def t_of(sec):
    return np.arange(int(SR * sec)) / SR


def bandpass(x, lo, hi):
    """FFT 帶通（簡單、夠用）。"""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    # 邊緣柔化，避免振鈴
    edge = 0.15
    m = np.clip(np.minimum((f - lo * (1 - edge)) / (lo * edge + 1e-9), ((hi * (1 + edge)) - f) / (hi * edge + 1e-9)), 0, 1)
    return np.fft.irfft(X * m, len(x))


def lowpass(x, hi):
    return bandpass(x, 1, hi)


def env_adsr(n, a, d, peak_at=None):
    t = np.arange(n) / SR
    e = np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) / max(d, 1e-4))
    return e


def norm(x, peak=0.8):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def save(name, mono, width=0.15):
    mono = norm(mono)
    # 輕微立體：右聲道延遲 0.4 ms 的版本混一點
    d = int(SR * 0.0004)
    r = np.concatenate([np.zeros(d), mono[:-d]]) * width + mono * (1 - width)
    st = np.stack([mono, r], 1)
    fade = int(SR * 0.004)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    pcm = (np.clip(st, -1, 1) * 32767).astype("<i2")
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(name, f"{len(mono) / SR:.2f}s")


def page_flip():
    n = int(SR * 0.55)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    # 分三段帶通再交叉，模擬頻率由低往高掃
    lo = bandpass(noise, 600, 2500)
    hi = bandpass(noise, 2500, 9000)
    sweep = np.clip(t / 0.35, 0, 1)
    swish = lo * (1 - sweep) + hi * sweep
    e = np.sin(np.pi * np.clip(t / 0.38, 0, 1)) ** 1.5
    # 紙張抖動：快速起伏
    flutter = 1 + 0.35 * np.sin(2 * np.pi * (18 + 20 * t) * t)
    x = swish * e * flutter
    # 落下的輕拍
    tp = t - 0.36
    thump = np.where(tp > 0, np.sin(2 * np.pi * 140 * tp) * np.exp(-tp / 0.03), 0)
    tap = np.where(tp > 0, lowpass(rng.standard_normal(n), 3000) * np.exp(-np.maximum(tp, 0) / 0.012), 0)
    return x * 0.9 + thump * 0.5 + tap * 0.4


def stamp():
    n = int(SR * 0.6)
    t = np.arange(n) / SR
    t0 = t - 0.04
    on = t0 > 0
    body = np.where(on, np.sin(2 * np.pi * (85 - 25 * np.clip(t0 / 0.15, 0, 1)) * t0) * np.exp(-np.maximum(t0, 0) / 0.09), 0)
    knock = np.where(on, lowpass(rng.standard_normal(n), 1800) * np.exp(-np.maximum(t0, 0) / 0.018), 0)
    squish = lowpass(rng.standard_normal(n), 900) * np.exp(-((t - 0.02) / 0.02) ** 2) * 0.5
    tail = np.where(on, np.sin(2 * np.pi * 190 * t0) * np.exp(-np.maximum(t0, 0) / 0.05), 0) * 0.25
    return body * 1.0 + knock * 0.6 + squish + tail


def pen(sec, strokes_hz, seed):
    r = np.random.default_rng(seed)
    n = int(SR * sec)
    t = np.arange(n) / SR
    noise = bandpass(r.standard_normal(n), 2200, 8000) + 0.4 * bandpass(r.standard_normal(n), 700, 2200)
    phase = 2 * np.pi * strokes_hz * t + 0.6 * np.sin(2 * np.pi * 0.7 * t)
    stroke = 0.35 + 0.65 * np.abs(np.sin(phase)) ** 0.7
    grain = 1 + 0.25 * r.standard_normal(n // 240 + 1).repeat(240)[:n]
    e = np.minimum(t / 0.05, 1) * np.minimum((sec - t) / 0.12, 1)
    return noise * stroke * grain * np.clip(e, 0, 1)


def rewind():
    n = int(SR * 1.0)
    t = np.arange(n) / SR
    f = 180 + 900 * (t / 1.0) ** 1.4
    ph = 2 * np.pi * np.cumsum(f) / SR
    whine = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph))
    clicks_rate = 25 + 50 * t
    cl_ph = np.cumsum(clicks_rate) / SR
    clicks = (np.diff(np.floor(cl_ph), prepend=0) > 0).astype(float)
    clicks = np.convolve(clicks, np.exp(-np.arange(200) / 25), "same")
    hiss = bandpass(rng.standard_normal(n), 3000, 10000) * 0.25
    e = np.minimum(t / 0.08, 1) * np.minimum((1.0 - t) / 0.1, 1)
    return (whine * 0.45 + clicks * 0.5 + hiss) * np.clip(e, 0, 1)


def book_close():
    n = int(SR * 0.75)
    t = np.arange(n) / SR
    air = bandpass(rng.standard_normal(n), 300, 3500) * np.clip(t / 0.22, 0, 1) ** 2 * (t < 0.25)
    t0 = t - 0.25
    on = t0 > 0
    clap = np.where(on, lowpass(rng.standard_normal(n), 2500) * np.exp(-np.maximum(t0, 0) / 0.02), 0)
    thud = np.where(on, np.sin(2 * np.pi * (95 - 30 * np.clip(t0 / 0.2, 0, 1)) * t0) * np.exp(-np.maximum(t0, 0) / 0.11), 0)
    return air * 0.5 + clap * 0.7 + thud * 0.9


def pin():
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    snap = lowpass(rng.standard_normal(n), 5000) * np.exp(-t / 0.008)
    tick = np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.04) * 0.25
    body = np.sin(2 * np.pi * 220 * t) * np.exp(-t / 0.03) * 0.5
    return snap + tick + body


if __name__ == "__main__":
    save("page_flip", page_flip())
    save("stamp", stamp())
    save("pen_circle", pen(1.0, 2.2, 11))
    save("pen_write", pen(1.4, 4.5, 12))
    save("rewind", rewind())
    save("book_close", book_close())
    save("pin", pin())


def drone(seconds: float = 17.3):
    """冷開場低頻墊底（腳本：冷開場不放配樂、低頻 riser 墊底）：55/82.5 Hz＋低通雜訊，慢慢鼓起，結尾淡出接 R04 配樂。"""
    sr = 48000
    t = np.arange(int(seconds * sr)) / sr
    swell = 0.55 + 0.45 * np.clip(t / (seconds * 0.8), 0, 1) ** 1.5
    lfo = 1 + 0.12 * np.sin(2 * np.pi * 0.23 * t)
    tone = np.sin(2 * np.pi * 55 * t) + 0.55 * np.sin(2 * np.pi * 82.5 * t + 0.7) + 0.25 * np.sin(2 * np.pi * 110 * t + 1.3)
    rng = np.random.default_rng(11)
    n = rng.normal(0, 1, len(t))
    k = np.exp(-np.arange(2400) / 300.0); k /= k.sum()
    n = np.convolve(n, k, mode="same") * 3.0
    x = (tone * 0.75 + n * 0.25) * swell * lfo
    fade = np.minimum(1, t / 0.4) * np.minimum(1, (seconds - t) / 1.2)
    x = x * fade
    x = x / np.max(np.abs(x)) * 0.16
    st = np.stack([x, np.roll(x, 240)], axis=1)
    pcm = (np.clip(st, -1, 1) * 32767).astype("<i2")
    with wave.open(str(OUT / "drone.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    drone()


def roomtone(seconds: float = 2.3):
    """留白段底噪（審片 12-09：R27b 2 秒留白不要數位死寂）：低通粉紅雜訊，檔內 RMS 約 -38 dBFS（混音 ×0.55 後約 -43 dB；v2 audio_check 門檻 -50 dB）。"""
    sr = 48000
    rng = np.random.default_rng(21)
    n = rng.normal(0, 1, int(seconds * sr))
    k = np.exp(-np.arange(1200) / 120.0); k /= k.sum()
    x = np.convolve(n, k, mode="same")
    x = x / np.sqrt(np.mean(x ** 2)) * 10 ** (-38 / 20)
    t = np.arange(len(x)) / sr
    x *= np.minimum(1, t / 0.15) * np.minimum(1, (seconds - t) / 0.15)
    st = np.stack([x, np.roll(x, 97)], axis=1)
    pcm = (np.clip(st, -1, 1) * 32767).astype("<i2")
    with wave.open(str(OUT / "roomtone.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    roomtone()
