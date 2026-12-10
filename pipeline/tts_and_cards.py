"""EDL 1.1 Studio Extensions: AI TTS Narration (`edge-tts` + pronunciation dict) & Infographic Cards (`card.py`).

Bridges existing studio assets (`assets/tts_pronunciation.json`, `config.json` font_bold,
`tools/card.py` visual design) cleanly into the `video-production-edl/1.1` pipeline.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import re
import tempfile
from pathlib import Path
from typing import Any

from pipeline.errors import ErrorCode, PipelineError
from pipeline.ffmpeg_adapter import FFMPEG_BIN, ROOT_DIR, probe_media, resolve_in_workspace, run_safe_subprocess

PRONUNCIATION_PATH = ROOT_DIR / "assets" / "tts_pronunciation.json"
TTS_CACHE_DIR = ROOT_DIR / "data" / "cache" / "tts"
CARD_LEVEL_COLORS = {
    "official": "00C853",
    "report": "FFD600",
    "rumor": "FF4D4D",
    "none": "8A94A6",
}


def load_pronunciation_map(dict_path: Path = PRONUNCIATION_PATH) -> dict[str, str]:
    """Load pronunciation replacements from `assets/tts_pronunciation.json`."""
    if not dict_path.exists():
        return {}
    raw = json.loads(dict_path.read_text(encoding="utf-8-sig"))
    merged: dict[str, str] = {}
    for key, val in raw.items():
        if key.startswith("_") or not isinstance(val, dict):
            continue
        for src_term, spoken in val.items():
            if isinstance(src_term, str) and isinstance(spoken, str):
                merged[src_term] = spoken
    return merged


def apply_pronunciation_dict(text: str, dict_path: Path = PRONUNCIATION_PATH) -> str:
    """Transform display text into Edge-TTS spoken text using the verified studio pronunciation map."""
    pmap = load_pronunciation_map(dict_path)
    if not pmap:
        return text
    out = text
    # Longest terms first so multi-word keys like 'DORAN OUT' match before 'Doran'
    for src_term in sorted(pmap.keys(), key=len, reverse=True):
        spoken = pmap[src_term]
        if re.fullmatch(r"[A-Za-z0-9 _\-]+", src_term):
            out = re.sub(rf"(?<![A-Za-z0-9]){re.escape(src_term)}(?![A-Za-z0-9])", spoken, out)
        else:
            out = out.replace(src_term, spoken)
    return out


def _get_studio_font_path(workspace_root: Path = ROOT_DIR) -> Path:
    cfg_path = workspace_root / "config.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
        fp = Path(cfg.get("font_bold", "C:/Windows/Fonts/msjhbd.ttc"))
        if fp.exists():
            return fp
    fallback = Path("C:/Windows/Fonts/msjhbd.ttc")
    if fallback.exists():
        return fallback
    raise PipelineError(
        code=ErrorCode.ASSET_ERROR,
        message="Cannot locate studio bold font for info_cards rendering.",
        phase="INFO_CARD_RENDER",
    )


def render_info_card(card_spec: dict[str, Any], workspace_root: Path = ROOT_DIR) -> dict[str, Any]:
    """Render an infographic card PNG matching `tools/card.py` styling safely via FFmpeg."""
    out_path = resolve_in_workspace(card_spec["output_path"], workspace_root)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    size_str = str(card_spec.get("size") or "1920x1080")
    w, h = (int(x) for x in size_str.split("x"))
    rows = card_spec.get("rows") or []
    bg = str(card_spec.get("bg") or "0E1116").lstrip("#")
    font_path = _get_studio_font_path(workspace_root)

    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        (tdir / "font.ttc").write_bytes(font_path.read_bytes())

        def _drawtext(fname: str, txt: str, fsize: int, color: str, x_expr: str, y_val: int, box: str | None = None) -> str:
            (tdir / fname).write_text(txt, encoding="utf-8")
            deco = f":box=1:boxcolor=0x{box}:boxborderw=14" if box else ":borderw=3:bordercolor=black"
            return (
                f"drawtext=fontfile=font.ttc:textfile={fname}:expansion=none:"
                f"fontsize={fsize}:fontcolor={color}{deco}:x={x_expr}:y={y_val}"
            )

        def _text_units(s: str) -> float:
            return sum(1.0 if ord(ch) > 0x2E80 else 0.56 for ch in s)

        def _fit_size(txt: str, base_sz: int, max_px: float) -> int:
            units = max(1.0, _text_units(txt))
            return max(18, min(base_sz, int(max_px / units)))

        portrait = h > w
        base_dim = min(w, h)
        title_txt = str(card_spec.get("title", ""))
        title_sz = _fit_size(title_txt, int(base_dim * (0.070 if portrait else 0.072)), w * 0.88)
        title_y = int(h * (0.14 if portrait else 0.08))

        vf: list[str] = [
            _drawtext("title.txt", title_txt, title_sz, "0xFFE000", "(w-text_w)/2", title_y)
        ]
        top = int(h * (0.28 if portrait else 0.26))
        bottom = int(h * (0.64 if portrait else 0.76))
        step = min(int(h * (0.11 if portrait else 0.14)), (bottom - top) // max(len(rows), 1))
        base_row_sz = int(min(step * 0.52, base_dim * (0.048 if portrait else 0.065)) * float(card_spec.get("scale", 1.0)))
        label_x = int(w * (0.06 if portrait else 0.08))
        # Auto-fit row font size across all rows so NO row ever overflows the right margin!
        fsize = base_row_sz
        for row in rows:
            body_txt = str(row[1])
            body_x_est = label_x + fsize * (3.1 if portrait else 4.0)
            avail_w = max(200.0, w * 0.94 - body_x_est)
            fsize = min(fsize, _fit_size(body_txt, fsize, avail_w))

        body_x = int(label_x + fsize * (3.1 if portrait else 4.0))
        for idx, row in enumerate(rows):
            label = str(row[0])
            body = str(row[1])
            level_key = str(row[2]) if len(row) > 2 else "none"
            col = CARD_LEVEL_COLORS.get(level_key, level_key.lstrip("#"))
            y = top + idx * step
            vf.append(_drawtext(f"l{idx}.txt", label, fsize, "black", str(label_x), y, col))
            vf.append(_drawtext(f"b{idx}.txt", body, fsize, "white", str(body_x), y))

        if card_spec.get("note"):
            note_txt = str(card_spec["note"])
            note_sz = _fit_size(note_txt, int(base_dim * 0.028), w * 0.90)
            note_y = int(h * (0.67 if portrait else 0.79))
            vf.append(_drawtext("note.txt", note_txt, note_sz, "0xB0B8C4", "(w-text_w)/2", note_y))

        res = run_safe_subprocess(
            [
                FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", f"color=c=0x{bg}:s={w}x{h}",
                "-vf", ",".join(vf),
                "-frames:v", "1", str(out_path),
            ],
            cwd=tdir,
            timeout_sec=30.0,
            phase="INFO_CARD_RENDER",
        )
        if res.returncode != 0 or not out_path.exists():
            err = res.stderr.decode("utf-8", errors="replace").strip()[-300:]
            raise PipelineError(
                code=ErrorCode.RENDER_ERROR,
                message=f"Failed to render info_card '{card_spec.get('card_id')}': {err}",
                phase="INFO_CARD_RENDER",
            )

    probed = probe_media(out_path, workspace_root)
    return {
        "card_id": card_spec["card_id"],
        "asset_id": card_spec["asset_id"],
        "output_path": str(out_path),
        "width": probed["width"],
        "height": probed["height"],
    }


def materialize_edl_info_cards(edl: dict[str, Any], workspace_root: Path = ROOT_DIR) -> list[dict[str, Any]]:
    """Render all `info_cards` declared in an EDL 1.1 and ensure they are registered in `edl['assets']`."""
    cards = edl.get("info_cards") or []
    if not cards:
        return []
    existing_ids = {a["asset_id"] for a in edl.get("assets", [])}
    rendered: list[dict[str, Any]] = []
    for c in cards:
        info = render_info_card(c, workspace_root=workspace_root)
        rendered.append(info)
        if c["asset_id"] not in existing_ids:
            edl.setdefault("assets", []).append(
                {
                    "asset_id": c["asset_id"],
                    "path": c["output_path"],
                    "media_type": "image",
                    "duration_ms": 0,
                    "width": info["width"],
                    "height": info["height"],
                    "fps": 0.0,
                    "has_audio": False,
                    "credit": c.get("note", "自製資訊卡"),
                }
            )
            existing_ids.add(c["asset_id"])
    return rendered


async def _edge_tts_synthesize_async(spoken_text: str, out_mp3: Path, voice: str, rate: str) -> None:
    import edge_tts

    comm = edge_tts.Communicate(spoken_text, voice=voice, rate=rate)
    await comm.save(str(out_mp3))


def prepare_tts_track(
    track: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
) -> dict[str, Any]:
    """Resolve or synthesize an `audio_tts_tracks` item with disk caching & pronunciation mapping."""
    display_text = str(track["text"]).strip()
    spoken_text = apply_pronunciation_dict(display_text)
    voice = str(track.get("voice") or "zh-CN-YunjianNeural")
    rate = str(track.get("rate") or "+10%")

    if track.get("audio_path"):
        audio_p = resolve_in_workspace(track["audio_path"], workspace_root)
        if not audio_p.exists():
            raise PipelineError(
                code=ErrorCode.ASSET_ERROR,
                message=f"Pre-synthesized TTS audio_path not found: {audio_p}",
                phase="PHASE_07_EDIT_EXECUTION",
            )
        source_mode = "pre_synthesized_file"
    else:
        cache_dir = resolve_in_workspace("data/cache/tts", workspace_root)
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache_key = hashlib.sha256(f"{voice}|{rate}|{spoken_text}".encode("utf-8")).hexdigest()[:24]
        audio_p = cache_dir / f"{cache_key}.mp3"
        if audio_p.exists() and audio_p.stat().st_size > 1000:
            source_mode = "tts_disk_cache"
        else:
            import time

            last_exc: Exception | None = None
            for attempt in range(3):
                try:
                    asyncio.run(_edge_tts_synthesize_async(spoken_text, audio_p, voice, rate))
                    if audio_p.exists() and audio_p.stat().st_size > 1000:
                        last_exc = None
                        break
                except Exception as exc:
                    last_exc = exc
                    time.sleep(0.8 * (attempt + 1))
            if last_exc is not None:
                raise PipelineError(
                    code=ErrorCode.TOOL_EXECUTION_ERROR,
                    message=f"Edge-TTS synthesis failed for '{track['tts_id']}' (network required if uncached): {last_exc}",
                    phase="PHASE_07_EDIT_EXECUTION",
                    recoverable=True,
                    details={"tts_id": track["tts_id"], "voice": voice, "spoken_text": spoken_text},
                ) from last_exc
            source_mode = "edge_tts_live"

    probed = probe_media(audio_p, workspace_root)
    dur_ms = int(probed["duration_ms"])
    start_ms = int(track["timeline_start_ms"])
    max_dur = track.get("max_duration_ms")
    effective_dur_ms = min(dur_ms, int(max_dur)) if max_dur else dur_ms

    return {
        "tts_id": track["tts_id"],
        "audio_path": audio_p,
        "display_text": display_text,
        "spoken_text": spoken_text,
        "timeline_start_ms": start_ms,
        "timeline_end_ms": start_ms + effective_dur_ms,
        "duration_ms": effective_dur_ms,
        "volume": float(track.get("volume", 1.0)),
        "duck_source_volume": float(track.get("duck_source_volume", 0.06)),
        "auto_caption": bool(track.get("auto_caption", True)),
        "source_mode": source_mode,
    }
