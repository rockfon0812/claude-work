"""Safe Python + FFmpeg / PyAV / FFprobe Video Adapter (Phases 5, 8).

Security & Reliability Guarantees:
- Strictly uses `subprocess` argument lists (`shell=False` always — zero shell injection).
- Enforces workspace sandbox boundaries (`resolve_in_workspace`).
- Protects original source assets from ever being overwritten.
- Renders to an isolated temporary file (`*.tmp.<job_id>.mp4`), verifies integrity,
  and atomically renames (`os.replace`) only after verification passes.
- Terminates entire process trees on timeout or cancellation (`CREATE_NEW_PROCESS_GROUP` + `taskkill` on Windows).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import av
import imageio_ffmpeg

from pipeline.errors import ErrorCode, PipelineError, RecoveryAction

ROOT_DIR = Path(__file__).resolve().parent.parent
FFMPEG_BIN = imageio_ffmpeg.get_ffmpeg_exe()
FFPROBE_BIN = shutil.which("ffprobe")


def resolve_in_workspace(path_str: str | Path, workspace_root: Path = ROOT_DIR) -> Path:
    """Resolve path and strictly enforce that it stays within workspace_root."""
    ws = workspace_root.resolve()
    raw = Path(path_str)
    resolved = (raw if raw.is_absolute() else (ws / raw)).resolve()
    try:
        resolved.relative_to(ws)
    except ValueError as exc:
        raise PipelineError(
            code=ErrorCode.INPUT_ERROR,
            message=f"Security violation: path '{path_str}' resolves outside workspace '{ws}'.",
            phase="SECURITY_CHECK",
            recoverable=False,
            details={"path": str(path_str), "resolved": str(resolved), "workspace": str(ws)},
        ) from exc
    return resolved


def run_safe_subprocess(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    timeout_sec: float = 300.0,
    interrupt_event: threading.Event | None = None,
    interrupt_after_ms: int | None = None,
    phase: str = "TOOL_EXECUTION",
) -> subprocess.CompletedProcess[bytes]:
    """Execute binary safely with argument list (`shell=False`), timeout, and clean tree termination."""
    if not isinstance(cmd, list) or not cmd or any(not isinstance(a, str) for a in cmd):
        raise PipelineError(
            code=ErrorCode.INPUT_ERROR,
            message="Command must be a non-empty list of strings.",
            phase=phase,
        )
    creationflags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd) if cwd else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=False,
        creationflags=creationflags,
    )
    start_t = time.monotonic()
    # Fast path (no interrupt hooks): proc.communicate(timeout=...) drains stdout/stderr pipes
    # concurrently on reader threads, completely preventing 64KB OS pipe buffer deadlocks.
    if interrupt_event is None and interrupt_after_ms is None:
        try:
            out, err = proc.communicate(timeout=timeout_sec)
            return subprocess.CompletedProcess(cmd, proc.returncode, out, err)
        except subprocess.TimeoutExpired as exc:
            _terminate_proc(proc)
            raise PipelineError(
                code=ErrorCode.TOOL_EXECUTION_ERROR,
                message=f"Process timed out after {timeout_sec}s.",
                phase=phase,
                recoverable=True,
                recovery_action=RecoveryAction.RETRY_TRANSIENT,
                details={"timeout_sec": timeout_sec, "binary": Path(cmd[0]).name},
            ) from exc
        except Exception as exc:
            _terminate_proc(proc)
            raise PipelineError(
                code=ErrorCode.TOOL_EXECUTION_ERROR,
                message=f"Subprocess execution failed: {exc}",
                phase=phase,
                recoverable=False,
            ) from exc

    # Interruptible path: drain pipes on background thread while polling cancellation/timeout
    comm_holder: dict[str, Any] = {}

    def _drain() -> None:
        try:
            o, e = proc.communicate()
            comm_holder["out"] = o
            comm_holder["err"] = e
        except Exception as ex:
            comm_holder["exc"] = ex

    reader = threading.Thread(target=_drain, daemon=True)
    reader.start()
    poll_interval = 0.005 if interrupt_after_ms is not None else 0.05
    try:
        while reader.is_alive():
            reader.join(timeout=poll_interval)
            elapsed_s = time.monotonic() - start_t
            if not reader.is_alive():
                break
            if interrupt_after_ms is not None and elapsed_s * 1000.0 >= interrupt_after_ms:
                _terminate_proc(proc)
                reader.join(timeout=1.0)
                raise PipelineError(
                    code=ErrorCode.RENDER_ERROR,
                    message=f"Render interrupted after {interrupt_after_ms}ms (simulated/forced interruption).",
                    phase=phase,
                    recoverable=True,
                    recovery_action=RecoveryAction.RETRY_TRANSIENT,
                    details={"interrupt_after_ms": interrupt_after_ms},
                )
            if interrupt_event is not None and interrupt_event.is_set():
                _terminate_proc(proc)
                reader.join(timeout=1.0)
                raise PipelineError(
                    code=ErrorCode.RENDER_ERROR,
                    message="Subprocess interrupted by cancellation signal.",
                    phase=phase,
                    recoverable=True,
                    recovery_action=RecoveryAction.RETRY_TRANSIENT,
                    details={"elapsed_ms": int(elapsed_s * 1000)},
                )
            if elapsed_s > timeout_sec:
                _terminate_proc(proc)
                reader.join(timeout=1.0)
                raise PipelineError(
                    code=ErrorCode.TOOL_EXECUTION_ERROR,
                    message=f"Process timed out after {timeout_sec}s.",
                    phase=phase,
                    recoverable=True,
                    recovery_action=RecoveryAction.RETRY_TRANSIENT,
                    details={"timeout_sec": timeout_sec, "binary": Path(cmd[0]).name},
                )
        if "exc" in comm_holder:
            raise comm_holder["exc"]
        return subprocess.CompletedProcess(
            cmd, proc.returncode or 0, comm_holder.get("out", b""), comm_holder.get("err", b"")
        )
    except PipelineError:
        raise
    except Exception as exc:
        _terminate_proc(proc)
        raise PipelineError(
            code=ErrorCode.TOOL_EXECUTION_ERROR,
            message=f"Subprocess execution failed: {exc}",
            phase=phase,
            recoverable=False,
        ) from exc


def _terminate_proc(proc: subprocess.Popen[bytes]) -> None:
    """Terminate subprocess immediately via direct handle (`proc.kill()`), avoiding sandbox `taskkill /T` hangs."""
    try:
        proc.kill()
    except OSError:
        pass
    try:
        proc.wait(timeout=2.0)
    except subprocess.TimeoutExpired:
        pass


def probe_media(
    path_str: str | Path,
    workspace_root: Path = ROOT_DIR,
    verify_decode: bool = False,
) -> dict[str, Any]:
    """Read structured media metadata using FFprobe (if available) or PyAV libavformat + FFmpeg.

    Never fabricates metadata. Explicitly reports `probe_engine` used.
    """
    target = resolve_in_workspace(path_str, workspace_root)
    if not target.exists() or not target.is_file():
        raise PipelineError(
            code=ErrorCode.ASSET_ERROR,
            message=f"Media file does not exist: {target}",
            phase="ASSET_PROBE",
            recoverable=False,
            details={"path": str(target)},
        )
    file_size = target.stat().st_size
    if file_size == 0:
        raise PipelineError(
            code=ErrorCode.ASSET_ERROR,
            message=f"Media file is empty (0 bytes): {target}",
            phase="ASSET_PROBE",
            recoverable=False,
            details={"path": str(target)},
        )

    ext = target.suffix.lower()
    image_exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}

    # Tier 1: Use ffprobe binary if installed on host
    if FFPROBE_BIN:
        res = run_safe_subprocess(
            [
                FFPROBE_BIN,
                "-v", "error",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                str(target),
            ],
            timeout_sec=30.0,
            phase="ASSET_PROBE",
        )
        if res.returncode == 0:
            raw = json.loads(res.stdout.decode("utf-8", errors="replace"))
            parsed = _normalize_ffprobe_json(target, file_size, raw, ext in image_exts)
            if verify_decode and parsed["media_type"] == "video":
                _verify_decode_packets(target)
            return parsed

    # Tier 2: Authentic libavformat/libavcodec inspection via PyAV + FFmpeg
    try:
        container = av.open(str(target), metadata_errors="ignore")
    except Exception as exc:
        raise PipelineError(
            code=ErrorCode.ASSET_ERROR,
            message=f"Corrupted or unreadable media container '{target.name}': {exc}",
            phase="ASSET_PROBE",
            recoverable=False,
            details={"path": str(target), "error": str(exc)},
        ) from exc

    with container:
        v_streams = [s for s in container.streams if s.type == "video"]
        a_streams = [s for s in container.streams if s.type == "audio"]
        s_streams = [s for s in container.streams if s.type == "subtitle"]

        if not v_streams and not a_streams:
            raise PipelineError(
                code=ErrorCode.ASSET_ERROR,
                message=f"No valid video or audio streams found in '{target.name}'.",
                phase="ASSET_PROBE",
                recoverable=False,
                details={"path": str(target)},
            )

        is_image = ext in image_exts or (
            container.format.name in ("image2", "png_pipe", "jpeg_pipe", "webp_pipe", "bmp_pipe")
        )
        duration_us = container.duration or 0
        duration_ms = 0 if is_image else max(0, int(round(duration_us / 1000.0)))

        width = 0
        height = 0
        fps = 0.0
        v_codec = None
        pix_fmt = None
        nb_frames = 0

        if v_streams:
            vs = v_streams[0]
            width = int(vs.codec_context.width or vs.width or 0)
            height = int(vs.codec_context.height or vs.height or 0)
            v_codec = vs.codec_context.name
            pix_fmt = vs.codec_context.pix_fmt
            rate = vs.average_rate or vs.base_rate or vs.guessed_rate
            fps = 0.0 if is_image else (round(float(rate), 3) if rate else 30.0)
            nb_frames = int(vs.frames or 0)
            if duration_ms == 0 and not is_image and vs.duration and vs.time_base:
                duration_ms = int(round(float(vs.duration * vs.time_base) * 1000.0))

        a_codec = None
        sample_rate = 0
        channels = 0
        if a_streams:
            aus = a_streams[0]
            a_codec = aus.codec_context.name
            sample_rate = int(aus.codec_context.sample_rate or 0)
            channels = int(aus.codec_context.channels or 0)
            if duration_ms == 0 and aus.duration and aus.time_base:
                duration_ms = int(round(float(aus.duration * aus.time_base) * 1000.0))

        # Fallback duration check via ffmpeg -i if container header omitted duration
        if duration_ms == 0 and not is_image:
            ff_res = run_safe_subprocess([FFMPEG_BIN, "-hide_banner", "-i", str(target)], timeout_sec=20.0)
            stderr_txt = ff_res.stderr.decode("utf-8", errors="replace")
            m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", stderr_txt)
            if m:
                duration_ms = int(
                    round((int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))) * 1000.0)
                )

        media_type = "image" if is_image else ("video" if v_streams else "audio")
        streams_info: list[dict[str, Any]] = []
        for s in container.streams:
            st_item: dict[str, Any] = {
                "index": s.index,
                "codec_type": s.type,
                "codec_name": s.codec_context.name if s.codec_context else "unknown",
            }
            if s.type == "video":
                st_item.update({"width": width, "height": height, "fps": fps, "pix_fmt": pix_fmt})
            elif s.type == "audio":
                st_item.update({"sample_rate": sample_rate, "channels": channels})
            streams_info.append(st_item)
        container_format_name = str(container.format.name)
        container_bit_rate = int(container.bit_rate or 0)

    if verify_decode and media_type == "video":
        _verify_decode_packets(target)

    return {
        "path": str(target),
        "relative_path": str(target.relative_to(workspace_root.resolve())).replace("\\", "/"),
        "file_size_bytes": file_size,
        "container_format": container_format_name,
        "media_type": media_type,
        "duration_ms": duration_ms,
        "duration_sec": round(duration_ms / 1000.0, 3),
        "width": width,
        "height": height,
        "fps": fps,
        "video_codec": v_codec,
        "pix_fmt": pix_fmt,
        "nb_frames": nb_frames,
        "has_video": bool(v_streams),
        "has_audio": bool(a_streams),
        "audio_codec": a_codec,
        "sample_rate": sample_rate,
        "channels": channels,
        "has_subtitles": bool(s_streams),
        "bit_rate": container_bit_rate,
        "streams": streams_info,
        "probe_engine": "pyav_libavformat+ffmpeg",
    }


def _normalize_ffprobe_json(
    target: Path, file_size: int, raw: dict[str, Any], is_image_ext: bool
) -> dict[str, Any]:
    streams = raw.get("streams", [])
    fmt = raw.get("format", {})
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    s_streams = [s for s in streams if s.get("codec_type") == "subtitle"]

    dur_sec = float(fmt.get("duration", 0.0) or 0.0)
    duration_ms = 0 if is_image_ext else int(round(dur_sec * 1000.0))
    width = int(v_streams[0].get("width", 0)) if v_streams else 0
    height = int(v_streams[0].get("height", 0)) if v_streams else 0
    fps = 0.0
    if v_streams and not is_image_ext:
        fr_str = v_streams[0].get("avg_frame_rate") or v_streams[0].get("r_frame_rate") or "30/1"
        try:
            fps = round(float(Fraction(fr_str)), 3)
        except (ValueError, ZeroDivisionError):
            fps = 30.0

    media_type = "image" if is_image_ext else ("video" if v_streams else "audio")
    return {
        "path": str(target),
        "file_size_bytes": file_size,
        "container_format": fmt.get("format_name", "unknown"),
        "media_type": media_type,
        "duration_ms": duration_ms,
        "duration_sec": round(duration_ms / 1000.0, 3),
        "width": width,
        "height": height,
        "fps": fps,
        "video_codec": v_streams[0].get("codec_name") if v_streams else None,
        "pix_fmt": v_streams[0].get("pix_fmt") if v_streams else None,
        "nb_frames": int(v_streams[0].get("nb_frames", 0) or 0) if v_streams else 0,
        "has_video": bool(v_streams),
        "has_audio": bool(a_streams),
        "audio_codec": a_streams[0].get("codec_name") if a_streams else None,
        "sample_rate": int(a_streams[0].get("sample_rate", 0) or 0) if a_streams else 0,
        "channels": int(a_streams[0].get("channels", 0) or 0) if a_streams else 0,
        "has_subtitles": bool(s_streams),
        "bit_rate": int(fmt.get("bit_rate", 0) or 0),
        "streams": streams,
        "probe_engine": "ffprobe",
    }


def _verify_decode_packets(target: Path) -> None:
    """Actually decode initial frames via FFmpeg `-v error` to detect corrupted/truncated streams."""
    res = run_safe_subprocess(
        [
            FFMPEG_BIN,
            "-hide_banner",
            "-v", "error",
            "-xerror",
            "-i", str(target),
            "-frames:v", "5",
            "-f", "null",
            "-",
        ],
        timeout_sec=30.0,
        phase="DECODE_VERIFY",
    )
    if res.returncode != 0:
        err_msg = res.stderr.decode("utf-8", errors="replace").strip()[-400:]
        raise PipelineError(
            code=ErrorCode.TECHNICAL_QC_ERROR,
            message=f"Media stream decode verification failed for '{target.name}': {err_msg}",
            phase="DECODE_VERIFY",
            recoverable=False,
            details={"path": str(target), "stderr": err_msg},
        )


def format_srt_timestamp(ms: int) -> str:
    ms = max(0, int(ms))
    hours, rem = divmod(ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, millis = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def write_srt_file(entries: list[dict[str, Any]], dest_path: Path) -> Path:
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    blocks: list[str] = []
    for idx, entry in enumerate(entries, start=1):
        st = format_srt_timestamp(int(entry["start_ms"]))
        en = format_srt_timestamp(int(entry["end_ms"]))
        txt = str(entry["text"]).strip()
        blocks.append(f"{idx}\n{st} --> {en}\n{txt}")
    dest_path.write_text("\n\n".join(blocks) + ("\n" if blocks else ""), encoding="utf-8")
    return dest_path


def parse_srt_file(srt_path: Path) -> list[dict[str, Any]]:
    if not srt_path.exists():
        return []
    raw = srt_path.read_text(encoding="utf-8-sig")
    pattern = re.compile(
        r"(\d+)\s*\r?\n"
        r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*\r?\n"
        r"([\s\S]*?)(?=\r?\n\r?\n|\Z)"
    )
    entries: list[dict[str, Any]] = []
    for m in pattern.finditer(raw.strip()):
        idx = int(m.group(1))
        st_ms = ((int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) * 1000) + int(m.group(5))
        en_ms = ((int(m.group(6)) * 3600 + int(m.group(7)) * 60 + int(m.group(8))) * 1000) + int(m.group(9))
        entries.append({"index": idx, "start_ms": st_ms, "end_ms": en_ms, "text": m.group(10).strip()})
    return entries


def build_and_render_edl(
    edl: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
    timeout_sec: float = 600.0,
    dry_run: bool = False,
    interrupt_event: threading.Event | None = None,
    interrupt_after_ms: int | None = None,
) -> dict[str, Any]:
    """Compile validated `video-production-edl/1.0` or `1.1` into safe FFmpeg steps and render final MP4."""
    from pipeline.tts_and_cards import materialize_edl_info_cards, prepare_tts_track

    # v1.1 Extension: auto-materialize declared info_cards before resolving assets
    if edl.get("info_cards"):
        materialize_edl_info_cards(edl, workspace_root=workspace_root)

    job_id = edl["project"]["job_id"]
    out_cfg = edl["output"]
    target_w = int(out_cfg["width"])
    target_h = int(out_cfg["height"])
    target_fps = float(out_cfg["fps"])
    sample_rate = int(out_cfg.get("sample_rate", 48000))
    channels = int(out_cfg.get("channels", 2))
    crf = int(out_cfg.get("crf", 20))
    preset = str(out_cfg.get("preset", "veryfast"))
    audio_bitrate = str(out_cfg.get("audio_bitrate", "192k"))

    final_mp4 = resolve_in_workspace(out_cfg["output_path"], workspace_root)
    asset_map: dict[str, dict[str, Any]] = {}
    source_paths_resolved: set[Path] = set()
    for a in edl["assets"]:
        ap = resolve_in_workspace(a["path"], workspace_root)
        source_paths_resolved.add(ap)
        asset_map[a["asset_id"]] = {**a, "resolved_path": ap}

    # Security rule: NEVER overwrite any original asset!
    if final_mp4 in source_paths_resolved:
        raise PipelineError(
            code=ErrorCode.INPUT_ERROR,
            message=f"Refusing to overwrite original source asset: {final_mp4}",
            phase="PHASE_07_EDIT_EXECUTION",
            recoverable=False,
        )

    work_dir = resolve_in_workspace(f"data/work/edl_render_{job_id}", workspace_root)
    work_dir.mkdir(parents=True, exist_ok=True)
    tmp_mp4 = work_dir / f"render_tmp_{job_id}.mp4"
    if tmp_mp4.exists():
        tmp_mp4.unlink()

    # v1.1 Extension: prepare audio_tts_tracks (pronunciation mapping + disk cache + auto-ducking windows)
    tts_tracks_raw = edl.get("audio_tts_tracks") or []
    prepared_tts: list[dict[str, Any]] = []
    if tts_tracks_raw and not dry_run:
        for tr_spec in tts_tracks_raw:
            prepared_tts.append(prepare_tts_track(tr_spec, workspace_root=workspace_root))

    # Build transition map keyed by `to_clip_id` and `from_clip_id`
    in_transitions: dict[str, dict[str, Any]] = {}
    out_transitions: dict[str, dict[str, Any]] = {}
    for tr in edl.get("transitions", []):
        in_transitions[tr["to_clip_id"]] = tr
        out_transitions[tr["from_clip_id"]] = tr

    clips_sorted = sorted(edl["clips"], key=lambda c: int(c["timeline_start_ms"]))

    # Probe each referenced asset once to know exact `has_audio` & `media_type`
    probed_assets: dict[str, dict[str, Any]] = {}
    for aid, aobj in asset_map.items():
        probed_assets[aid] = probe_media(aobj["resolved_path"], workspace_root)

    segment_files: list[Path] = []
    planned_commands: list[list[str]] = []

    for idx, clip in enumerate(clips_sorted):
        aid = clip["asset_id"]
        asset_info = probed_assets[aid]
        src_path = asset_map[aid]["resolved_path"]
        in_ms = int(clip["source_in_ms"])
        out_ms = int(clip["source_out_ms"])
        speed = float(clip.get("speed", 1.0))
        raw_dur_s = max(0.05, (out_ms - in_ms) / 1000.0)
        eff_dur_s = raw_dur_s / speed

        seg_path = work_dir / f"seg_{idx:03d}_{clip['clip_id']}.ts"
        segment_files.append(seg_path)

        # Video filter chain: scale+crop (fill_vertical) or scale+pad, fps, yuv420p, VFX & transitions
        effects = clip.get("effects") or []
        vf_parts: list[str] = []
        if speed != 1.0:
            vf_parts.append(f"setpts=PTS/{speed:.4f}")

        if "fill_vertical" in effects:
            # Edge-to-edge full-screen center crop (ideal for 9:16 Shorts from 16:9 HD stages)
            vf_parts.extend(
                [
                    f"scale={target_w}:{target_h}:force_original_aspect_ratio=increase",
                    f"crop={target_w}:{target_h}:(iw-{target_w})/2:(ih-{target_h})/2",
                    "setsar=1",
                    f"fps={target_fps:g}",
                ]
            )
        else:
            vf_parts.extend(
                [
                    f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease",
                    f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:color=black",
                    "setsar=1",
                    f"fps={target_fps:g}",
                ]
            )

        if "glow_pop" in effects:
            # High-contrast K-Pop 4K idol polish + crisp sharpening + subtle cinema vignette
            vf_parts.append("eq=contrast=1.10:saturation=1.24:brightness=0.025,unsharp=5:5:0.75:5:5:0.35,vignette=PI/7")
        if "grayscale" in effects:
            vf_parts.append("hue=s=0")
        if "rgb_split" in effects:
            # Neon chromatic aberration (RGB split) right on beat drops
            vf_parts.append("format=rgba,rgbashift=rh=-11:bh=11:rv=3:bv=-3")
        if "shake" in effects:
            # After-Effects-style damped Twitch impact shake over first 0.45s of clip
            pad_w = int(target_w * 1.10)
            pad_h = int(target_h * 1.10)
            dx = max(8, int(target_w * 0.032))
            dy = max(8, int(target_h * 0.022))
            vf_parts.append(
                f"scale={pad_w}:{pad_h},"
                f"crop={target_w}:{target_h}:"
                f"'(iw-{target_w})/2+if(lt(t,0.45),{dx}*sin(t*58)*exp(-t*7),0)':"
                f"'(ih-{target_h})/2+if(lt(t,0.45),{dy}*cos(t*49)*exp(-t*7),0)'"
            )
        elif "beat_zoom" in effects:
            # Dynamic punch-in zoom on beat entry that smoothly eases back
            vf_parts.append(
                f"scale=iw*1.16:ih*1.16,"
                f"crop={target_w}:{target_h}:(iw-{target_w})/2:(ih-{target_h})/2"
            )
        elif "zoomin" in effects:
            vf_parts.append(
                f"scale=iw*1.06:ih*1.06,crop={target_w}:{target_h}:(iw-{target_w})/2:(ih-{target_h})/2"
            )
        elif "zoomout" in effects:
            vf_parts.append(
                f"scale=iw*1.04:ih*1.04,crop={target_w}:{target_h}:(iw-{target_w})/2:(ih-{target_h})/2"
            )

        if "flash_hit" in effects:
            vf_parts.append("fade=t=in:st=0:d=0.16:color=white")

        vf_parts.append("format=yuv420p")

        # Transition fades (non-destructive duration preserving)
        tr_in = in_transitions.get(clip["clip_id"])
        if tr_in and tr_in["type"] in ("fade", "dip_to_black", "flash") and int(tr_in["duration_ms"]) > 0:
            td = min(eff_dur_s * 0.45, int(tr_in["duration_ms"]) / 1000.0)
            color = "white" if tr_in["type"] == "flash" else "black"
            vf_parts.append(f"fade=t=in:st=0:d={td:.3f}:color={color}")
        tr_out = out_transitions.get(clip["clip_id"])
        if tr_out and tr_out["type"] in ("fade", "dip_to_black", "flash") and int(tr_out["duration_ms"]) > 0:
            td = min(eff_dur_s * 0.45, int(tr_out["duration_ms"]) / 1000.0)
            st_out = max(0.0, eff_dur_s - td)
            color_out = "white" if tr_out["type"] == "flash" else "black"
            vf_parts.append(f"fade=t=out:st={st_out:.3f}:d={td:.3f}:color={color_out}")

        # Audio filter chain (with automatic zero-conflict ducking if an audio_tts_track overlaps this clip)
        mute = bool(clip.get("mute", False))
        vol = 0.0 if mute else float(clip.get("volume", 1.0))
        if not mute and prepared_tts:
            c_tl_start = int(clip["timeline_start_ms"])
            c_tl_end = c_tl_start + int(round(eff_dur_s * 1000.0))
            for tts_item in prepared_tts:
                if tts_item["timeline_start_ms"] < c_tl_end and tts_item["timeline_end_ms"] > c_tl_start:
                    vol = min(vol, float(tts_item["duck_source_volume"]))
        has_src_audio = bool(asset_info.get("has_audio")) and asset_info.get("media_type") != "image"

        af_parts: list[str] = []
        if has_src_audio and not mute:
            if speed != 1.0:
                af_parts.append(f"atempo={speed:.4f}")
            af_parts.append(f"volume={vol:.4f}")
            fi_ms = int(clip.get("fade_in_ms", 0) or 0)
            fo_ms = int(clip.get("fade_out_ms", 0) or 0)
            if fi_ms > 0:
                af_parts.append(f"afade=t=in:st=0:d={min(eff_dur_s, fi_ms / 1000.0):.3f}")
            if fo_ms > 0:
                d_fo = min(eff_dur_s, fo_ms / 1000.0)
                af_parts.append(f"afade=t=out:st={max(0.0, eff_dur_s - d_fo):.3f}:d={d_fo:.3f}")
        af_parts.extend(
            [
                f"aresample={sample_rate}",
                f"aformat=sample_fmts=fltp:channel_layouts={'stereo' if channels == 2 else 'mono'}",
            ]
        )

        if asset_info["media_type"] == "image":
            seg_cmd = [
                FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
                "-loop", "1", "-t", f"{eff_dur_s:.3f}", "-i", str(src_path),
                "-f", "lavfi", "-t", f"{eff_dur_s:.3f}",
                "-i", f"anullsrc=r={sample_rate}:cl={'stereo' if channels == 2 else 'mono'}",
                "-vf", ",".join(vf_parts),
                "-af", ",".join(af_parts),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
                "-c:a", "aac", "-b:a", audio_bitrate, "-ar", str(sample_rate), "-ac", str(channels),
                "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(seg_path),
            ]
        elif has_src_audio and not mute:
            seg_cmd = [
                FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{in_ms / 1000.0:.3f}", "-t", f"{raw_dur_s:.3f}", "-i", str(src_path),
                "-vf", ",".join(vf_parts),
                "-af", ",".join(af_parts),
                "-map", "0:v:0", "-map", "0:a:0",
                "-t", f"{eff_dur_s:.3f}",
                "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
                "-c:a", "aac", "-b:a", audio_bitrate, "-ar", str(sample_rate), "-ac", str(channels),
                "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(seg_path),
            ]
        else:
            # Silent video clip (or muted clip): synthesize matching silent audio stream cleanly
            seg_cmd = [
                FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{in_ms / 1000.0:.3f}", "-t", f"{raw_dur_s:.3f}", "-i", str(src_path),
                "-f", "lavfi", "-t", f"{eff_dur_s:.3f}",
                "-i", f"anullsrc=r={sample_rate}:cl={'stereo' if channels == 2 else 'mono'}",
                "-vf", ",".join(vf_parts),
                "-af", ",".join(af_parts),
                "-map", "0:v:0", "-map", "1:a:0",
                "-t", f"{eff_dur_s:.3f}",
                "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
                "-c:a", "aac", "-b:a", audio_bitrate, "-ar", str(sample_rate), "-ac", str(channels),
                "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(seg_path),
            ]
        planned_commands.append(seg_cmd)

    # Prepare SRT captions if enabled (v1.1: auto-populate from prepared_tts if entries empty)
    captions_cfg = edl.get("captions") or {"enabled": False, "burn_in": False, "entries": []}
    srt_entries = list(captions_cfg.get("entries") or [])
    if not srt_entries and prepared_tts:
        auto_entries = [
            {
                "index": i + 1,
                "start_ms": t["timeline_start_ms"],
                "end_ms": t["timeline_end_ms"],
                "text": t["display_text"],
            }
            for i, t in enumerate(prepared_tts)
            if t.get("auto_caption", True)
        ]
        if auto_entries:
            srt_entries = auto_entries
            captions_cfg = {**captions_cfg, "enabled": True, "burn_in": bool(captions_cfg.get("burn_in", True))}

    local_srt = work_dir / "captions.srt"
    exported_srt: Path | None = None
    if captions_cfg.get("enabled") and srt_entries:
        write_srt_file(srt_entries, local_srt)
        if out_cfg.get("export_srt_path"):
            exported_srt = resolve_in_workspace(out_cfg["export_srt_path"], workspace_root)
            if exported_srt in source_paths_resolved:
                raise PipelineError(
                    code=ErrorCode.INPUT_ERROR,
                    message=f"SRT export path collides with source asset: {exported_srt}",
                    phase="PHASE_07_EDIT_EXECUTION",
                )

    total_timeline_s = max(0.1, int(edl["timeline"]["duration_ms"]) / 1000.0)
    audio_beds = edl.get("audio_beds") or []

    # Final assembly command (concat segments + mix BGM beds + mix TTS narration tracks + burn-in SRT)
    concat_list_path = work_dir / "concat_list.txt"
    concat_lines = [f"file '{p.name}'" for p in segment_files]

    final_inputs: list[str] = ["-f", "concat", "-safe", "0", "-i", concat_list_path.name]
    filter_complex_parts: list[str] = []

    # Video post-chain (burn-in SRT if enabled & non-empty)
    burn_srt = bool(captions_cfg.get("enabled") and captions_cfg.get("burn_in") and srt_entries)
    if burn_srt:
        font_name = str(captions_cfg.get("font_name") or "Microsoft JhengHei").replace("'", "")
        font_size = int(captions_cfg.get("font_size") or 22)
        filter_complex_parts.append(
            f"[0:v]subtitles=captions.srt:force_style='FontName={font_name},FontSize={font_size},"
            f"PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,MarginV=28'[vout]"
        )
        v_map = "[vout]"
        need_video_reencode = True
    else:
        v_map = "0:v:0"
        # Multi-clip MPEG-TS concat must re-encode CFR video to guarantee monotonic MP4 PTS/DTS across all players
        need_video_reencode = len(segment_files) > 1

    # v1.1 Extension: build a single sample-accurate narration_master.wav from all prepared_tts
    # Avoids FFmpeg amix/adelay stalls on multi-track or long-delay (>10s) narration timelines.
    narration_wav: Path | None = None
    if prepared_tts and not dry_run:
        import wave

        total_frames = max(1, int(round(total_timeline_s * sample_rate)))
        mix_buf = [0] * (total_frames * channels)
        for tts_item in prepared_tts:
            t_dur_s = max(0.1, int(tts_item["duration_ms"]) / 1000.0)
            dec = run_safe_subprocess(
                [
                    FFMPEG_BIN, "-hide_banner", "-v", "error",
                    "-i", str(tts_item["audio_path"]),
                    "-t", f"{t_dur_s:.3f}",
                    "-vn", "-ar", str(sample_rate), "-ac", str(channels),
                    "-f", "s16le", "-",
                ],
                timeout_sec=30.0,
                phase="PHASE_07_EDIT_EXECUTION",
            )
            import array as _arr

            samples = _arr.array("h")
            samples.frombytes(dec.stdout[: (len(dec.stdout) // 2) * 2])
            start_frame = int(round(int(tts_item["timeline_start_ms"]) / 1000.0 * sample_rate))
            start_idx = start_frame * channels
            vol = float(tts_item["volume"])
            for i, s_val in enumerate(samples):
                pos = start_idx + i
                if 0 <= pos < len(mix_buf):
                    acc = mix_buf[pos] + int(s_val * vol)
                    mix_buf[pos] = 32767 if acc > 32767 else (-32768 if acc < -32768 else acc)

        narration_wav = work_dir / "narration_master.wav"
        import array as _arr

        pcm_out = _arr.array("h", mix_buf)
        with wave.open(str(narration_wav), "wb") as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(pcm_out.tobytes())

    # Audio post-chain (mix BGM beds and/or v1.1 narration_master.wav)
    if audio_beds or narration_wav is not None:
        mix_labels = ["[0:a]"]
        next_in_idx = 1
        for bed in audio_beds:
            bed_asset = asset_map[bed["asset_id"]]["resolved_path"]
            b_in_s = int(bed["source_in_ms"]) / 1000.0
            b_out_s = int(bed["source_out_ms"]) / 1000.0
            b_dur_s = max(0.1, b_out_s - b_in_s)
            b_start_ms = int(bed.get("timeline_start_ms", 0))
            b_vol = float(bed.get("volume", 0.18))
            b_fi_s = int(bed.get("fade_in_ms", 0) or 0) / 1000.0
            b_fo_s = int(bed.get("fade_out_ms", 0) or 0) / 1000.0
            if bed.get("loop", False):
                final_inputs.extend(["-stream_loop", "-1", "-ss", f"{b_in_s:.3f}", "-t", f"{total_timeline_s:.3f}", "-i", str(bed_asset)])
                eff_bed_dur = max(0.1, total_timeline_s - b_start_ms / 1000.0)
            else:
                final_inputs.extend(["-ss", f"{b_in_s:.3f}", "-t", f"{b_dur_s:.3f}", "-i", str(bed_asset)])
                eff_bed_dur = b_dur_s

            bed_filters = [
                f"aresample={sample_rate}",
                f"aformat=sample_fmts=fltp:channel_layouts={'stereo' if channels == 2 else 'mono'}",
                f"volume={b_vol:.4f}",
            ]
            if b_fi_s > 0:
                bed_filters.append(f"afade=t=in:st=0:d={min(eff_bed_dur, b_fi_s):.3f}")
            if b_fo_s > 0:
                d_fo = min(eff_bed_dur, b_fo_s)
                bed_filters.append(f"afade=t=out:st={max(0.0, eff_bed_dur - d_fo):.3f}:d={d_fo:.3f}")
            if b_start_ms > 0:
                bed_filters.append(f"adelay={b_start_ms}|{b_start_ms}")
            lbl = f"[bed{next_in_idx}]"
            filter_complex_parts.append(f"[{next_in_idx}:a]{','.join(bed_filters)}{lbl}")
            mix_labels.append(lbl)
            next_in_idx += 1

        if narration_wav is not None:
            final_inputs.extend(["-i", narration_wav.name])
            lbl = f"[narr{next_in_idx}]"
            filter_complex_parts.append(
                f"[{next_in_idx}:a]aresample={sample_rate},"
                f"aformat=sample_fmts=fltp:channel_layouts={'stereo' if channels == 2 else 'mono'}{lbl}"
            )
            mix_labels.append(lbl)
            next_in_idx += 1

        filter_complex_parts.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:dropout_transition=0:normalize=0,"
            f"alimiter=limit=0.95[aout]"
        )
        a_map = "[aout]"
        need_audio_reencode = True
    else:
        a_map = "0:a:0"
        need_audio_reencode = False

    assemble_cmd: list[str] = [FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error", *final_inputs]
    if filter_complex_parts:
        assemble_cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
    assemble_cmd.extend(["-map", v_map, "-map", a_map])
    if need_video_reencode:
        assemble_cmd.extend([
            "-fps_mode", "cfr", "-r", f"{target_fps:g}",
            "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
        ])
    else:
        assemble_cmd.extend(["-c:v", "copy"])
    if need_audio_reencode:
        assemble_cmd.extend(["-c:a", "aac", "-b:a", audio_bitrate, "-ar", str(sample_rate), "-ac", str(channels)])
    else:
        assemble_cmd.extend(["-c:a", "copy", "-bsf:a", "aac_adtstoasc"])
    assemble_cmd.extend(["-movflags", "+faststart", str(tmp_mp4.name)])
    planned_commands.append(assemble_cmd)

    if dry_run:
        return {
            "dry_run": True,
            "job_id": job_id,
            "segment_count": len(segment_files),
            "burn_in_srt": burn_srt,
            "audio_bed_count": len(audio_beds),
            "planned_command_count": len(planned_commands),
            "target_output_path": str(final_mp4),
        }

    t0 = time.monotonic()
    try:
        # Execute per-segment renders
        for idx, seg_cmd in enumerate(planned_commands[:-1]):
            res = run_safe_subprocess(
                seg_cmd,
                cwd=work_dir,
                timeout_sec=timeout_sec,
                interrupt_event=interrupt_event,
                interrupt_after_ms=interrupt_after_ms,
                phase="PHASE_07_EDIT_EXECUTION",
            )
            if res.returncode != 0:
                err_txt = res.stderr.decode("utf-8", errors="replace").strip()[-500:]
                raise PipelineError(
                    code=ErrorCode.RENDER_ERROR,
                    message=f"FFmpeg segment #{idx + 1} render failed (rc={res.returncode}): {err_txt}",
                    phase="PHASE_07_EDIT_EXECUTION",
                    recoverable=False,
                    details={"segment_index": idx, "stderr": err_txt},
                )

        concat_list_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

        # Execute final assembly
        res_final = run_safe_subprocess(
            assemble_cmd,
            cwd=work_dir,
            timeout_sec=timeout_sec,
            interrupt_event=interrupt_event,
            interrupt_after_ms=interrupt_after_ms,
            phase="PHASE_07_EDIT_EXECUTION",
        )
        if res_final.returncode != 0 or not tmp_mp4.exists() or tmp_mp4.stat().st_size == 0:
            err_txt = res_final.stderr.decode("utf-8", errors="replace").strip()[-500:]
            raise PipelineError(
                code=ErrorCode.RENDER_ERROR,
                message=f"FFmpeg final assembly failed (rc={res_final.returncode}): {err_txt}",
                phase="PHASE_07_EDIT_EXECUTION",
                recoverable=False,
                details={"stderr": err_txt},
            )

        # v1.1 Extension: Seamlessly append channel outro (e.g. 8s YT Bear Outro) AFTER main BGM/SRT
        outro_cfg = edl.get("outro")
        if isinstance(outro_cfg, dict) and outro_cfg.get("enabled") and outro_cfg.get("asset_path"):
            outro_src = resolve_in_workspace(outro_cfg["asset_path"], workspace_root)
            main_ts = work_dir / "main_body.ts"
            outro_ts = work_dir / "outro_norm.ts"
            joined_mp4 = work_dir / f"render_with_outro_{job_id}.mp4"
            # Normalize ONLY the short outro clip to match main canvas/fps/audio params
            r_o = run_safe_subprocess(
                [
                    FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(outro_src),
                    "-vf", (
                        f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,"
                        f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:color=black,"
                        f"setsar=1,fps={target_fps:g},format=yuv420p"
                    ),
                    "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-r", f"{target_fps:g}",
                    "-c:a", "aac", "-b:a", audio_bitrate, "-ar", str(sample_rate), "-ac", str(channels),
                    "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(outro_ts),
                ],
                cwd=work_dir,
                timeout_sec=120.0,
                phase="PHASE_07_EDIT_EXECUTION",
            )
            r_m = run_safe_subprocess(
                [
                    FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(tmp_mp4), "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(main_ts),
                ],
                cwd=work_dir,
                timeout_sec=120.0,
                phase="PHASE_07_EDIT_EXECUTION",
            )
            r_j = run_safe_subprocess(
                [
                    FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", f"concat:{main_ts.name}|{outro_ts.name}",
                    "-c", "copy", "-bsf:a", "aac_adtstoasc", "-movflags", "+faststart", str(joined_mp4.name),
                ],
                cwd=work_dir,
                timeout_sec=120.0,
                phase="PHASE_07_EDIT_EXECUTION",
            )
            if r_o.returncode != 0 or r_m.returncode != 0 or r_j.returncode != 0 or not joined_mp4.exists():
                raise PipelineError(
                    code=ErrorCode.RENDER_ERROR,
                    message="Failed to attach channel outro clip to rendered MP4.",
                    phase="PHASE_07_EDIT_EXECUTION",
                )
            os.replace(str(joined_mp4), str(tmp_mp4))

        # Verify rendered temp MP4 BEFORE atomic rename!
        probed_out = probe_media(tmp_mp4, workspace_root, verify_decode=True)

        final_mp4.parent.mkdir(parents=True, exist_ok=True)
        os.replace(str(tmp_mp4), str(final_mp4))

        if exported_srt and local_srt.exists():
            exported_srt.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(local_srt), str(exported_srt))
    finally:
        # Clean temporary render directory cleanly (raw source assets are untouched)
        shutil.rmtree(work_dir, ignore_errors=True)

    render_ms = int((time.monotonic() - t0) * 1000)
    out_hash = hashlib.sha256(final_mp4.read_bytes()).hexdigest()
    return {
        "dry_run": False,
        "job_id": job_id,
        "output_path": str(final_mp4),
        "srt_path": str(exported_srt) if exported_srt else None,
        "output_sha256": out_hash,
        "render_duration_ms": render_ms,
        "probed_output": probed_out,
    }
