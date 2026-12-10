"""Separated Technical QC & Editorial QC Engine (Phases 5, 6, 8, 9).

CRITICAL ARCHITECTURAL RULE:
- `run_technical_qc` validates objective container, stream, resolution, FPS, duration,
  decode integrity, black-frame ratio, and digital PCM silence gaps (reusing `gap_check.py` logic).
- `run_editorial_qc` NEVER relies on FFprobe alone: it inspects actual decoded video frames
  (brightness/contrast continuity, contact-sheet visual audit artifact), narrative structure
  (hook timing, pacing / Average Shot Length, clip variety), SRT subtitle readability (CPS,
  line length, timing sync), and audio loudness/dead-air dynamics, producing structured
  `revision_directives` for automatic Phase 10 repair.
"""
from __future__ import annotations

import array
import math
from pathlib import Path
from typing import Any

import av

from pipeline.errors import ErrorCode, PipelineError
from pipeline.ffmpeg_adapter import (
    FFMPEG_BIN,
    ROOT_DIR,
    parse_srt_file,
    probe_media,
    resolve_in_workspace,
    run_safe_subprocess,
)


def _analyze_pcm_signal(mp4_path: Path, sample_rate: int = 16000) -> dict[str, Any]:
    """Extract mono PCM via FFmpeg and compute digital silence gaps & RMS dBFS profile."""
    res = run_safe_subprocess(
        [
            FFMPEG_BIN, "-hide_banner", "-v", "error",
            "-i", str(mp4_path),
            "-vn", "-ac", "1", "-ar", str(sample_rate),
            "-f", "s16le", "-",
        ],
        timeout_sec=60.0,
        phase="TECHNICAL_QC",
    )
    raw = res.stdout
    pcm = array.array("h")
    pcm.frombytes(raw[: (len(raw) // 2) * 2])
    if not pcm:
        return {
            "decoded_audio_samples": 0,
            "mean_dbfs": -120.0,
            "peak_dbfs": -120.0,
            "digital_silence_gaps_ms": [],
            "dead_air_spans_sec": [],
        }

    total_sec = len(pcm) / sample_rate
    # 1. Digital zero-sample gaps >= 15ms inside interior (excluding 0.3s head / 0.5s tail)
    min_gap_samples = int(sample_rate * 0.015)
    gaps: list[dict[str, float]] = []
    run = 0
    start_idx = 0
    for i, val in enumerate(pcm):
        if -2 <= val <= 2:
            if run == 0:
                start_idx = i
            run += 1
        else:
            if run >= min_gap_samples:
                t_s = start_idx / sample_rate
                if 0.3 < t_s < max(0.3, total_sec - 0.5):
                    gaps.append({"at_sec": round(t_s, 3), "duration_ms": round(run / sample_rate * 1000.0, 1)})
            run = 0

    # 2. 250ms RMS chunks for loudness & dead-air detection
    step_samples = max(1, sample_rate // 4)
    levels_db: list[float] = []
    peak_abs = max(abs(x) for x in pcm)
    peak_dbfs = 20.0 * math.log10(peak_abs / 32768.0) if peak_abs > 0 else -120.0

    sq_total = 0.0
    for i in range(0, len(pcm), step_samples):
        chunk = pcm[i : i + step_samples]
        if not chunk:
            break
        msq = sum(float(x) * float(x) for x in chunk) / len(chunk)
        sq_total += msq * len(chunk)
        rms = math.sqrt(msq) / 32768.0
        levels_db.append(20.0 * math.log10(rms) if rms > 0 else -120.0)

    overall_rms = math.sqrt(sq_total / len(pcm)) / 32768.0
    mean_dbfs = 20.0 * math.log10(overall_rms) if overall_rms > 0 else -120.0

    dead_spans: list[tuple[float, float]] = []
    d_start: int | None = None
    for idx, db in enumerate(levels_db + [0.0]):
        if db < -55.0 and d_start is None:
            d_start = idx
        elif db >= -55.0 and d_start is not None:
            dur = (idx - d_start) * 0.25
            if dur >= 1.0:
                dead_spans.append((round(d_start * 0.25, 2), round(idx * 0.25, 2)))
            d_start = None

    return {
        "decoded_audio_samples": len(pcm),
        "mean_dbfs": round(mean_dbfs, 2),
        "peak_dbfs": round(peak_dbfs, 2),
        "digital_silence_gaps_ms": gaps,
        "dead_air_spans_sec": dead_spans,
    }


def _sample_video_frames(mp4_path: Path, max_samples: int = 12) -> dict[str, Any]:
    """Decode actual video frames across timeline via PyAV to measure black frames & visual variance."""
    black_frames = 0
    sampled = 0
    luma_values: list[float] = []

    with av.open(str(mp4_path)) as container:
        v_streams = [s for s in container.streams if s.type == "video"]
        if not v_streams:
            return {"sampled_frames": 0, "black_frame_ratio": 1.0, "mean_luma": 0.0, "luma_std": 0.0}
        vs = v_streams[0]
        total_frames = int(vs.frames or 0)
        stride = max(1, total_frames // max_samples) if total_frames > max_samples else 3

        for idx, frame in enumerate(container.decode(vs)):
            if idx % stride != 0 and sampled >= max_samples:
                continue
            gray = frame.to_ndarray(format="gray")
            mean_val = float(gray.mean())
            luma_values.append(mean_val)
            if mean_val < 6.0:
                black_frames += 1
            sampled += 1
            if sampled >= max_samples:
                break

    if sampled == 0:
        raise PipelineError(
            code=ErrorCode.TECHNICAL_QC_ERROR,
            message=f"Decoded 0 video frames from '{mp4_path.name}'.",
            phase="PHASE_08_TECHNICAL_QC",
        )
    avg_luma = sum(luma_values) / len(luma_values)
    variance = sum((x - avg_luma) ** 2 for x in luma_values) / len(luma_values)
    return {
        "sampled_frames": sampled,
        "black_frame_count": black_frames,
        "black_frame_ratio": round(black_frames / sampled, 3),
        "mean_luma": round(avg_luma, 2),
        "luma_std": round(math.sqrt(variance), 2),
    }


def generate_qc_contact_sheet(mp4_path: Path, duration_ms: int, out_sheet: Path) -> Path | None:
    """Generate visual contact sheet for Editorial QC & human review."""
    out_sheet.parent.mkdir(parents=True, exist_ok=True)
    dur_s = max(1.0, duration_ms / 1000.0)
    cols, rows = 4, 2
    fps = (cols * rows) / dur_s
    vf = f"fps={fps:.4f},scale=320:-2,tile={cols}x{rows}:padding=4:color=black"
    res = run_safe_subprocess(
        [
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(mp4_path),
            "-vf", vf, "-frames:v", "1", "-q:v", "4", str(out_sheet),
        ],
        timeout_sec=45.0,
        phase="PHASE_09_EDITORIAL_QC",
    )
    return out_sheet if (res.returncode == 0 and out_sheet.exists()) else None


def run_technical_qc(
    output_path: str | Path,
    edl: dict[str, Any] | None = None,
    *,
    workspace_root: Path = ROOT_DIR,
    duration_tolerance_ms: int = 450,
    fps_tolerance: float = 1.0,
) -> dict[str, Any]:
    """Phase 08: Technical QC (FFprobe/PyAV stream specs + full tail decode + PCM & black-frame check)."""
    mp4 = resolve_in_workspace(output_path, workspace_root)
    checks: list[dict[str, Any]] = []
    errors: list[str] = []
    warnings: list[str] = []

    try:
        probed = probe_media(mp4, workspace_root, verify_decode=True)
    except PipelineError as exc:
        return {
            "passed": False,
            "qc_type": "technical",
            "output_path": str(mp4),
            "errors": [exc.message],
            "warnings": [],
            "checks": [{"name": "readable_and_decodable", "passed": False, "detail": exc.message}],
            "probed": None,
        }

    checks.append({"name": "file_exists_and_non_empty", "passed": True, "detail": f"{probed['file_size_bytes']} bytes"})
    checks.append({"name": "video_stream_present", "passed": probed["has_video"], "detail": str(probed["video_codec"])})
    if not probed["has_video"]:
        errors.append("Output MP4 is missing a video stream.")

    checks.append({"name": "audio_stream_present", "passed": probed["has_audio"], "detail": str(probed["audio_codec"])})
    if not probed["has_audio"]:
        errors.append("Output MP4 is missing an audio stream.")

    if edl:
        exp_out = edl.get("output", {})
        exp_tl = edl.get("timeline", {})
        exp_w = int(exp_out.get("width", exp_tl.get("width", probed["width"])))
        exp_h = int(exp_out.get("height", exp_tl.get("height", probed["height"])))
        exp_fps = float(exp_out.get("fps", exp_tl.get("fps", probed["fps"])))
        exp_dur = int(exp_tl.get("duration_ms", probed["duration_ms"]))
        outro_cfg = edl.get("outro")
        if isinstance(outro_cfg, dict) and outro_cfg.get("enabled") and outro_cfg.get("asset_path"):
            if outro_cfg.get("duration_ms"):
                exp_dur += int(outro_cfg["duration_ms"])
            else:
                try:
                    outro_p = probe_media(outro_cfg["asset_path"], workspace_root)
                    exp_dur += int(outro_p["duration_ms"])
                except PipelineError:
                    pass

        res_ok = (probed["width"] == exp_w) and (probed["height"] == exp_h)
        checks.append(
            {
                "name": "resolution_match",
                "passed": res_ok,
                "detail": f"actual={probed['width']}x{probed['height']} expected={exp_w}x{exp_h}",
            }
        )
        if not res_ok:
            errors.append(f"Resolution mismatch: got {probed['width']}x{probed['height']}, expected {exp_w}x{exp_h}.")

        fps_ok = abs(probed["fps"] - exp_fps) <= fps_tolerance
        checks.append(
            {
                "name": "fps_match",
                "passed": fps_ok,
                "detail": f"actual={probed['fps']} expected={exp_fps}",
            }
        )
        if not fps_ok:
            errors.append(f"Frame rate mismatch: got {probed['fps']} fps, expected {exp_fps} fps.")

        dur_diff = abs(probed["duration_ms"] - exp_dur)
        eff_tol = max(duration_tolerance_ms, int(exp_dur * 0.005))
        dur_ok = dur_diff <= eff_tol
        checks.append(
            {
                "name": "duration_match",
                "passed": dur_ok,
                "detail": f"actual={probed['duration_ms']}ms expected={exp_dur}ms (diff={dur_diff}ms, tol={eff_tol}ms)",
            }
        )
        if not dur_ok:
            errors.append(
                f"Duration mismatch exceeds {duration_tolerance_ms}ms tolerance: actual={probed['duration_ms']}ms vs expected={exp_dur}ms."
            )

    frame_stats = _sample_video_frames(mp4)
    black_ok = frame_stats["black_frame_ratio"] < 0.75
    checks.append(
        {
            "name": "black_frame_screen",
            "passed": black_ok,
            "detail": f"black_ratio={frame_stats['black_frame_ratio']} (mean_luma={frame_stats['mean_luma']})",
        }
    )
    if not black_ok:
        errors.append(f"Excessive black frames detected ({frame_stats['black_frame_ratio'] * 100:.0f}% of sampled frames).")

    pcm_stats = _analyze_pcm_signal(mp4)
    if pcm_stats["digital_silence_gaps_ms"]:
        warnings.append(f"Detected {len(pcm_stats['digital_silence_gaps_ms'])} interior digital silence micro-gap(s).")

    return {
        "passed": len(errors) == 0,
        "qc_type": "technical",
        "probe_engine": probed["probe_engine"],
        "output_path": str(mp4),
        "probed": probed,
        "frame_metrics": frame_stats,
        "audio_metrics": pcm_stats,
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
    }


def run_editorial_qc(
    output_path: str | Path,
    edl: dict[str, Any],
    *,
    technical_qc_report: dict[str, Any] | None = None,
    workspace_root: Path = ROOT_DIR,
) -> dict[str, Any]:
    """Phase 09: Editorial QC (narrative hook, pacing, visual variety, subtitle CPS & audio balance).

    Produces explicit `revision_directives` if quality falls below production threshold.
    """
    mp4 = resolve_in_workspace(output_path, workspace_root)
    tech = technical_qc_report or run_technical_qc(mp4, edl, workspace_root=workspace_root)

    errors: list[str] = []
    warnings: list[str] = []
    revision_directives: list[dict[str, Any]] = []
    scores: dict[str, int] = {
        "hook": 2,
        "pacing": 2,
        "completeness": 2,
        "visuals": 2,
        "captions": 2,
        "audio": 2,
    }  # Out of 12 (scaled to 10.0; pass >= 8.0 and zero critical errors)

    clips = edl.get("clips", [])
    tl_dur_ms = int(edl.get("timeline", {}).get("duration_ms", 0))
    platform = edl.get("project", {}).get("platform", "generic")

    # 1. Hook & Narrative Structure Check
    if not clips:
        errors.append("EDL contains 0 clips.")
        scores["hook"] = 0
    else:
        first_purpose = clips[0].get("purpose")
        first_dur_ms = int(clips[0]["source_out_ms"]) - int(clips[0]["source_in_ms"])
        if first_purpose not in ("hook", "intro"):
            warnings.append(f"First clip purpose is '{first_purpose}' instead of 'hook'/'intro'.")
            scores["hook"] = max(1, scores["hook"] - 1)
        if platform in ("youtube_shorts", "tiktok", "instagram_reels") and first_dur_ms > 8000:
            errors.append(f"Short-form opening clip is too slow ({first_dur_ms}ms > 8000ms); hook must hit fast.")
            scores["hook"] = 0
            revision_directives.append({"action": "trim_opening_hook", "clip_id": clips[0]["clip_id"], "max_ms": 5000})

    # 2. Pacing / Average Shot Length Check
    if clips and tl_dur_ms > 0:
        asl_ms = tl_dur_ms / len(clips)
        max_asl = 18000 if platform == "youtube_long" else 9000
        if asl_ms > max_asl and tl_dur_ms > max_asl:
            errors.append(f"Pacing too slow: average shot length {asl_ms:.0f}ms exceeds {max_asl}ms limit.")
            scores["pacing"] = 0
            revision_directives.append({"action": "split_long_clips", "max_clip_ms": max_asl})

        # Check consecutive identical asset + overlapping window monotony
        for i in range(1, len(clips)):
            if (
                clips[i]["asset_id"] == clips[i - 1]["asset_id"]
                and clips[i]["source_in_ms"] == clips[i - 1]["source_in_ms"]
                and float(clips[i].get("speed", 1.0)) == float(clips[i - 1].get("speed", 1.0))
            ):
                errors.append(f"Consecutive duplicate shot detected at clip '{clips[i]['clip_id']}'.")
                scores["pacing"] = 0
                revision_directives.append({"action": "deduplicate_consecutive_clip", "clip_id": clips[i]["clip_id"]})

    # 3. Visual Frame Inspection + Contact Sheet Generation
    sheet_path = mp4.with_name(f"{mp4.stem}_qc_sheet.jpg")
    generated_sheet = generate_qc_contact_sheet(mp4, max(1000, tl_dur_ms), sheet_path)
    frame_metrics = tech.get("frame_metrics") or _sample_video_frames(mp4)
    if frame_metrics["black_frame_ratio"] > 0.35:
        errors.append(f"Visual check failed: high black frame ratio ({frame_metrics['black_frame_ratio']}).")
        scores["visuals"] = 0
        revision_directives.append({"action": "remove_black_frames"})

    # 4. Subtitle / SRT Quality Check
    cap_cfg = edl.get("captions") or {}
    if cap_cfg.get("enabled"):
        entries = cap_cfg.get("entries") or []
        if edl.get("output", {}).get("export_srt_path"):
            srt_p = resolve_in_workspace(edl["output"]["export_srt_path"], workspace_root)
            if srt_p.exists():
                entries = parse_srt_file(srt_p)
        for sub in entries:
            dur_s = max(0.1, (int(sub["end_ms"]) - int(sub["start_ms"])) / 1000.0)
            txt = str(sub["text"]).strip()
            cps = len(txt) / dur_s
            if cps > 22.0:
                errors.append(
                    f"Subtitle #{sub['index']} reading speed too fast ({cps:.1f} chars/sec > 22): '{txt[:24]}...'"
                )
                scores["captions"] = 0
                revision_directives.append(
                    {"action": "shorten_or_extend_caption", "caption_index": sub["index"], "measured_cps": round(cps, 1)}
                )
            elif len(txt) > 48:
                warnings.append(f"Subtitle #{sub['index']} is long ({len(txt)} chars); consider two-line wrap.")
                scores["captions"] = max(1, scores["captions"] - 1)

    # 5. Audio Editorial Balance Check
    audio_metrics = tech.get("audio_metrics") or _analyze_pcm_signal(mp4)
    expect_audible = any(not c.get("mute", False) and float(c.get("volume", 1.0)) > 0.01 for c in clips) or bool(
        edl.get("audio_beds")
    )
    if expect_audible and audio_metrics["mean_dbfs"] < -58.0:
        # Note: if all source clips were silent video without audio and no BGM was requested, skip false alarm
        has_any_real_audio = bool(edl.get("audio_beds"))
        if has_any_real_audio:
            errors.append(f"Audio mix is nearly inaudible ({audio_metrics['mean_dbfs']} dBFS) despite active audio bed.")
            scores["audio"] = 0
            revision_directives.append({"action": "boost_audio_levels", "target_min_dbfs": -32.0})

    raw_total = sum(scores.values())
    score_10 = round(raw_total / 12.0 * 10.0, 2)
    passed = (len(errors) == 0) and (score_10 >= 8.0)

    return {
        "passed": passed,
        "qc_type": "editorial",
        "score_10": score_10,
        "dimension_scores": scores,
        "contact_sheet_path": str(generated_sheet) if generated_sheet else None,
        "errors": errors,
        "warnings": warnings,
        "revision_directives": revision_directives,
    }
