"""共用工具：路徑、設定、yt-dlp 與 ffmpeg 呼叫。"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUT = ROOT / "output"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
TODAY = date.today().isoformat()

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass


def load_config() -> dict:
    # utf-8-sig：有人用 PowerShell 改過設定檔時會帶 BOM，照樣讀得進來
    return json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))


def read_json(path: Path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8-sig"))
    return default


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def ytdlp(args: list[str], timeout: int = 600) -> subprocess.CompletedProcess:
    # --force-ipv4：本機走 IPv6 連 YouTube 會卡在 Downloading webpage（素材部門 11-17 實測，IPv4 只要 3 秒）
    cmd = [sys.executable, "-m", "yt_dlp", "--ffmpeg-location", str(Path(FFMPEG).resolve()), "--force-ipv4",
           "--no-warnings", "--ignore-config", *args]  # 不要加 youtube:lang=zh-TW：會讓觀看數解析成 0
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         encoding="utf-8", errors="replace")
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        # 連同 yt-dlp 叫起來的 ffmpeg 一起結束，否則它會繼續掛著並鎖住檔案
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        p.communicate()
        raise
    return subprocess.CompletedProcess(cmd, p.returncode, out, err)


def ytdlp_json(url: str, extra: list[str] | None = None, timeout: int = 180) -> dict | None:
    """回傳 yt-dlp -J 的結果；失敗或逾時回傳 None（並把原因印到 stderr），不讓一支影片拖垮整批。"""
    try:
        r = ytdlp(["-J", *(extra or []), url], timeout=timeout)
    except subprocess.TimeoutExpired:
        print(f"[yt-dlp 逾時 {timeout} 秒] {url}", file=sys.stderr)
        return None
    if r.returncode != 0 or not r.stdout.strip():
        print(f"[yt-dlp 失敗] {url}\n  {r.stderr.strip()[-300:]}", file=sys.stderr)
        return None
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        print(f"[yt-dlp 輸出無法解析] {url}", file=sys.stderr)
        return None


def ffmpeg(args: list[str], cwd: Path | None = None, timeout: int = 1800) -> subprocess.CompletedProcess:
    cmd = [FFMPEG, "-hide_banner", "-y", *args]
    return subprocess.run(cmd, capture_output=True, cwd=cwd, timeout=timeout)
