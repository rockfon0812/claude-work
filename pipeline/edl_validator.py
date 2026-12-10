"""EDL 1.0 JSON Schema & Deep Semantic Validator + Legacy Plan Bridge (Phases 5, 7).

Validates `video-production-edl/1.0` strictly:
1. Structural JSON Schema Draft 2020-12 validation against `schemas/edl-1.0.schema.json`.
2. Workspace security & non-overwrite of original source assets.
3. Physical asset existence & readable stream verification via `probe_media()`.
4. Millisecond timecode legality (`source_in_ms >= 0`, `source_out_ms > source_in_ms`,
   `source_out_ms <= actual_asset_duration_ms`, non-negative `timeline_start_ms`).
5. Sequential / non-overlapping clip order on each track & timeline total duration match.
6. Output specification legality (`width`/`height` even integers for `yuv420p`, supported codecs & transitions).
7. SRT caption ordering, bounds, and non-empty text checks.
8. Warnings for duplicate source ranges and resolution/FPS mismatches.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pipeline.errors import ErrorCode, PipelineError
from pipeline.ffmpeg_adapter import ROOT_DIR, probe_media, resolve_in_workspace

SCHEMA_PATH = ROOT_DIR / "schemas" / "edl-1.0.schema.json"
SCHEMA_V11_PATH = ROOT_DIR / "schemas" / "edl-1.1.schema.json"
VALIDATOR_VERSION = "1.1.0"


def _validate_json_schema_node(
    instance: Any, schema: dict[str, Any], path: str, errors: list[str]
) -> None:
    """Zero-dependency Draft 2020-12 JSON Schema subset validator tailored to `edl-1.0.schema.json`."""
    expected_type = schema.get("type")
    if expected_type == "object":
        if not isinstance(instance, dict):
            errors.append(f"{path}: expected object, got {type(instance).__name__}")
            return
        for req in schema.get("required", []):
            if req not in instance:
                errors.append(f"{path}: missing required property '{req}'")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for k in instance:
                if k not in props:
                    errors.append(f"{path}: unexpected additional property '{k}'")
        for k, val in instance.items():
            if k in props:
                _validate_json_schema_node(val, props[k], f"{path}.{k}", errors)

    elif expected_type == "array":
        if not isinstance(instance, list):
            errors.append(f"{path}: expected array, got {type(instance).__name__}")
            return
        min_items = schema.get("minItems")
        if min_items is not None and len(instance) < min_items:
            errors.append(f"{path}: array length {len(instance)} < minItems ({min_items})")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for idx, item in enumerate(instance):
                _validate_json_schema_node(item, item_schema, f"{path}[{idx}]", errors)

    elif expected_type == "string":
        if not isinstance(instance, str):
            errors.append(f"{path}: expected string, got {type(instance).__name__}")
            return
        if "const" in schema and instance != schema["const"]:
            errors.append(f"{path}: expected const '{schema['const']}', got '{instance}'")
        if "enum" in schema and instance not in schema["enum"]:
            errors.append(f"{path}: '{instance}' is not one of supported enum {schema['enum']}")
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: string length {len(instance)} < minLength ({schema['minLength']})")
        if "pattern" in schema and not re.match(schema["pattern"], instance):
            errors.append(f"{path}: '{instance}' does not match pattern '{schema['pattern']}'")

    elif expected_type == "integer":
        if isinstance(instance, bool) or not isinstance(instance, int):
            errors.append(f"{path}: expected integer (milliseconds), got {type(instance).__name__} ({instance!r})")
            return
        if "enum" in schema and instance not in schema["enum"]:
            errors.append(f"{path}: {instance} not in allowed values {schema['enum']}")
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum ({schema['minimum']})")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum ({schema['maximum']})")

    elif expected_type == "number":
        if isinstance(instance, bool) or not isinstance(instance, (int, float)):
            errors.append(f"{path}: expected number, got {type(instance).__name__}")
            return
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum ({schema['minimum']})")
        if "exclusiveMinimum" in schema and instance <= schema["exclusiveMinimum"]:
            errors.append(f"{path}: {instance} <= exclusiveMinimum ({schema['exclusiveMinimum']})")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum ({schema['maximum']})")

    elif expected_type == "boolean":
        if not isinstance(instance, bool):
            errors.append(f"{path}: expected boolean, got {type(instance).__name__}")


def validate_edl(
    edl: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
    schema_path: Path = SCHEMA_PATH,
    probe_assets: bool = True,
) -> dict[str, Any]:
    """Validate `video-production-edl/1.0` both structurally and against physical media files."""
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(edl, dict):
        return {
            "valid": False,
            "validator_version": VALIDATOR_VERSION,
            "validated_at": datetime.now(timezone.utc).isoformat(),
            "errors": ["EDL root must be a JSON object."],
            "warnings": [],
            "asset_probes": {},
        }

    active_schema_path = (
        SCHEMA_V11_PATH
        if (edl.get("schema_version") == "video-production-edl/1.1" and SCHEMA_V11_PATH.exists())
        else schema_path
    )
    schema = json.loads(active_schema_path.read_text(encoding="utf-8"))
    _validate_json_schema_node(edl, schema, "$", errors)

    # v1.1 Extension: auto-materialize declared info_cards before asset probing if needed
    if edl.get("info_cards") and probe_assets:
        from pipeline.tts_and_cards import materialize_edl_info_cards

        try:
            materialize_edl_info_cards(edl, workspace_root=workspace_root)
        except PipelineError as exc:
            errors.append(f"$.info_cards: {exc.message}")

    # Even if schema had minor issues, run semantic checks where fields exist
    assets = edl.get("assets") if isinstance(edl.get("assets"), list) else []
    clips = edl.get("clips") if isinstance(edl.get("clips"), list) else []
    timeline = edl.get("timeline") if isinstance(edl.get("timeline"), dict) else {}
    output = edl.get("output") if isinstance(edl.get("output"), dict) else {}
    captions = edl.get("captions") if isinstance(edl.get("captions"), dict) else {}
    audio_beds = edl.get("audio_beds") if isinstance(edl.get("audio_beds"), list) else []
    transitions = edl.get("transitions") if isinstance(edl.get("transitions"), list) else []

    # 1. Output codec / dimension checks (yuv420p requires width & height divisible by 2)
    out_w = output.get("width")
    out_h = output.get("height")
    if isinstance(out_w, int) and out_w % 2 != 0:
        errors.append(f"$.output.width: {out_w} must be an even integer for H.264 yuv420p encoding.")
    if isinstance(out_h, int) and out_h % 2 != 0:
        errors.append(f"$.output.height: {out_h} must be an even integer for H.264 yuv420p encoding.")
    if isinstance(timeline.get("width"), int) and isinstance(out_w, int) and timeline["width"] != out_w:
        warnings.append(f"Timeline width ({timeline['width']}) differs from output width ({out_w}); output width will govern.")
    if isinstance(timeline.get("height"), int) and isinstance(out_h, int) and timeline["height"] != out_h:
        warnings.append(f"Timeline height ({timeline['height']}) differs from output height ({out_h}); output height will govern.")

    # 2. Asset existence, workspace sandbox & physical media probe
    asset_lookup: dict[str, dict[str, Any]] = {}
    probed_map: dict[str, dict[str, Any]] = {}
    resolved_source_paths: set[Path] = set()

    for idx, asset in enumerate(assets):
        if not isinstance(asset, dict):
            continue
        aid = asset.get("asset_id")
        apath = asset.get("path")
        if not aid or not apath:
            continue
        if aid in asset_lookup:
            errors.append(f"$.assets[{idx}]: duplicate asset_id '{aid}'.")
            continue
        asset_lookup[aid] = asset
        try:
            rp = resolve_in_workspace(apath, workspace_root)
            resolved_source_paths.add(rp)
            if not rp.exists():
                errors.append(f"$.assets[{idx}] ('{aid}'): asset file does not exist at '{apath}'.")
                continue
            if probe_assets:
                pinfo = probe_media(rp, workspace_root)
                probed_map[aid] = pinfo
                declared_type = asset.get("media_type")
                if declared_type and declared_type != pinfo["media_type"]:
                    warnings.append(
                        f"$.assets[{idx}] ('{aid}'): declared media_type='{declared_type}' differs from probed '{pinfo['media_type']}'."
                    )
                if pinfo["media_type"] == "video":
                    if isinstance(out_w, int) and isinstance(out_h, int):
                        if pinfo["width"] != out_w or pinfo["height"] != out_h:
                            warnings.append(
                                f"Asset '{aid}' resolution ({pinfo['width']}x{pinfo['height']}) differs from output ({out_w}x{out_h}); scale+pad normalization will be applied."
                            )
                    if isinstance(output.get("fps"), (int, float)) and abs(pinfo["fps"] - float(output["fps"])) > 0.5:
                        warnings.append(
                            f"Asset '{aid}' FPS ({pinfo['fps']}) differs from output FPS ({output['fps']}); frame-rate normalization will be applied."
                        )
                    if not pinfo["has_audio"]:
                        warnings.append(
                            f"Asset '{aid}' has no audio stream; silent PCM track will be synthesized automatically."
                        )
        except PipelineError as exc:
            errors.append(f"$.assets[{idx}] ('{aid}'): {exc.message}")

    # Check output path safety & non-collision with source assets
    if isinstance(output.get("output_path"), str) and output["output_path"]:
        try:
            out_rp = resolve_in_workspace(output["output_path"], workspace_root)
            if out_rp in resolved_source_paths:
                errors.append(f"$.output.output_path '{output['output_path']}' must not overwrite an input asset.")
        except PipelineError as exc:
            errors.append(f"$.output.output_path: {exc.message}")

    # 3. Validate Clips: asset_id, source_in_ms, source_out_ms, timeline order & duplicate usage
    allowed_tracks = set(timeline.get("tracks") or [])
    track_cursor: dict[str, int] = {}
    seen_clip_ids: set[str] = set()
    seen_ranges: set[tuple[str, int, int]] = set()
    max_timeline_end_ms = 0

    for idx, clip in enumerate(clips):
        if not isinstance(clip, dict):
            continue
        cid = clip.get("clip_id", f"clip_{idx}")
        if cid in seen_clip_ids:
            errors.append(f"$.clips[{idx}]: duplicate clip_id '{cid}'.")
        seen_clip_ids.add(cid)

        aid = clip.get("asset_id")
        if aid not in asset_lookup:
            errors.append(f"$.clips[{idx}] ('{cid}'): references unknown asset_id '{aid}'.")

        s_in = clip.get("source_in_ms")
        s_out = clip.get("source_out_ms")
        t_start = clip.get("timeline_start_ms")
        track = clip.get("track", "video_main")
        speed = float(clip.get("speed", 1.0) or 1.0)

        if allowed_tracks and track not in allowed_tracks:
            errors.append(f"$.clips[{idx}] ('{cid}'): track '{track}' is not declared in timeline.tracks {sorted(allowed_tracks)}.")

        if isinstance(s_in, int) and isinstance(s_out, int):
            if s_in < 0:
                errors.append(f"$.clips[{idx}] ('{cid}'): negative source_in_ms ({s_in}).")
            if s_out <= s_in:
                errors.append(f"$.clips[{idx}] ('{cid}'): source_out_ms ({s_out}) must be > source_in_ms ({s_in}).")
            if aid in probed_map:
                pinfo = probed_map[aid]
                # Images have 0 native duration and can last arbitrary duration; video/audio cannot exceed physical length (+100ms container rounding tolerance)
                if pinfo["media_type"] in ("video", "audio") and pinfo["duration_ms"] > 0:
                    if s_out > pinfo["duration_ms"] + 100:
                        errors.append(
                            f"$.clips[{idx}] ('{cid}'): source_out_ms ({s_out}ms) exceeds asset '{aid}' actual duration ({pinfo['duration_ms']}ms)."
                        )
            rk = (str(aid), s_in, s_out)
            if rk in seen_ranges:
                warnings.append(f"$.clips[{idx}] ('{cid}'): duplicate source clip range {aid}[{s_in}..{s_out}ms].")
            seen_ranges.add(rk)

            if isinstance(t_start, int):
                if t_start < 0:
                    errors.append(f"$.clips[{idx}] ('{cid}'): negative timeline_start_ms ({t_start}).")
                prev_end = track_cursor.get(track, 0)
                if idx > 0 and track in track_cursor and t_start < prev_end - 5:
                    errors.append(
                        f"$.clips[{idx}] ('{cid}'): timeline_start_ms ({t_start}ms) overlaps previous clip end ({prev_end}ms) on track '{track}'."
                    )
                if track in track_cursor and t_start > prev_end + 5:
                    errors.append(
                        f"$.clips[{idx}] ('{cid}'): timeline gap detected ({prev_end}ms -> {t_start}ms) on track '{track}'."
                    )
                clip_timeline_dur = int(round((s_out - s_in) / speed))
                clip_end = t_start + clip_timeline_dur
                track_cursor[track] = clip_end
                max_timeline_end_ms = max(max_timeline_end_ms, clip_end)

    tl_dur = timeline.get("duration_ms")
    if isinstance(tl_dur, int) and max_timeline_end_ms > 0 and abs(tl_dur - max_timeline_end_ms) > 150:
        errors.append(
            f"$.timeline.duration_ms ({tl_dur}ms) does not match sum/end of clips ({max_timeline_end_ms}ms)."
        )

    # 4. Validate Audio Beds
    for idx, bed in enumerate(audio_beds):
        if not isinstance(bed, dict):
            continue
        aid = bed.get("asset_id")
        if aid not in asset_lookup:
            errors.append(f"$.audio_beds[{idx}]: unknown asset_id '{aid}'.")
        b_in = bed.get("source_in_ms")
        b_out = bed.get("source_out_ms")
        if isinstance(b_in, int) and isinstance(b_out, int):
            if b_out <= b_in:
                errors.append(f"$.audio_beds[{idx}]: source_out_ms ({b_out}) must be > source_in_ms ({b_in}).")
            if aid in probed_map and not bed.get("loop", False):
                pinfo = probed_map[aid]
                if pinfo["duration_ms"] > 0 and b_out > pinfo["duration_ms"] + 100:
                    errors.append(
                        f"$.audio_beds[{idx}]: source_out_ms ({b_out}ms) exceeds audio asset '{aid}' duration ({pinfo['duration_ms']}ms) without loop=true."
                    )

    # 5. Validate Transitions
    for idx, tr in enumerate(transitions):
        if not isinstance(tr, dict):
            continue
        fc = tr.get("from_clip_id")
        tc = tr.get("to_clip_id")
        if fc not in seen_clip_ids:
            errors.append(f"$.transitions[{idx}]: from_clip_id '{fc}' does not exist in clips.")
        if tc not in seen_clip_ids:
            errors.append(f"$.transitions[{idx}]: to_clip_id '{tc}' does not exist in clips.")

    # 6. Validate Captions
    if captions.get("enabled"):
        prev_sub_end = 0
        for idx, sub in enumerate(captions.get("entries") or []):
            if not isinstance(sub, dict):
                continue
            st = sub.get("start_ms")
            en = sub.get("end_ms")
            if isinstance(st, int) and isinstance(en, int):
                if en <= st:
                    errors.append(f"$.captions.entries[{idx}]: end_ms ({en}) must be > start_ms ({st}).")
                if st < prev_sub_end:
                    errors.append(
                        f"$.captions.entries[{idx}]: start_ms ({st}) overlaps previous subtitle end_ms ({prev_sub_end})."
                    )
                if isinstance(tl_dur, int) and en > tl_dur + 250:
                    warnings.append(
                        f"$.captions.entries[{idx}]: subtitle end_ms ({en}ms) extends slightly past timeline duration ({tl_dur}ms)."
                    )
                prev_sub_end = max(prev_sub_end, en)

    # 7. v1.1 Extension Checks: audio_tts_tracks & outro
    for idx, tts in enumerate(edl.get("audio_tts_tracks") or []):
        if not isinstance(tts, dict):
            continue
        t_st = tts.get("timeline_start_ms")
        if isinstance(t_st, int) and isinstance(tl_dur, int) and t_st >= tl_dur:
            errors.append(f"$.audio_tts_tracks[{idx}]: timeline_start_ms ({t_st}ms) must be < timeline duration ({tl_dur}ms).")
        if tts.get("audio_path"):
            try:
                ap = resolve_in_workspace(tts["audio_path"], workspace_root)
                if not ap.exists():
                    errors.append(f"$.audio_tts_tracks[{idx}]: audio_path does not exist: '{tts['audio_path']}'.")
            except PipelineError as exc:
                errors.append(f"$.audio_tts_tracks[{idx}]: {exc.message}")

    outro_cfg = edl.get("outro")
    if isinstance(outro_cfg, dict) and outro_cfg.get("enabled"):
        try:
            op = resolve_in_workspace(outro_cfg["asset_path"], workspace_root)
            if not op.exists():
                errors.append(f"$.outro.asset_path does not exist: '{outro_cfg['asset_path']}'.")
        except PipelineError as exc:
            errors.append(f"$.outro.asset_path: {exc.message}")

    canonical_str = json.dumps(
        {k: v for k, v in edl.items() if k != "validation"},
        ensure_ascii=False,
        sort_keys=True,
    )
    checksum = hashlib.sha256(canonical_str.encode("utf-8")).hexdigest()
    now_iso = datetime.now(timezone.utc).isoformat()
    valid = len(errors) == 0

    return {
        "valid": valid,
        "validator_version": VALIDATOR_VERSION,
        "validated_at": now_iso,
        "checksum": checksum,
        "errors": errors,
        "warnings": warnings,
        "computed_timeline_duration_ms": max_timeline_end_ms,
        "asset_probes": probed_map,
    }


def legacy_plan_to_edl(
    plan_item: dict[str, Any],
    *,
    project_id: str,
    job_id: str,
    output_path: str,
    workspace_root: Path = ROOT_DIR,
) -> dict[str, Any]:
    """Convert an existing `tools/make_short.py` local plan object into `video-production-edl/1.0`."""
    aspect = plan_item.get("aspect", "9:16")
    w, h = (1920, 1080) if aspect == "16:9" else (1080, 1920)
    fps = 30.0

    assets_map: dict[str, dict[str, Any]] = {}
    clips: list[dict[str, Any]] = []
    captions_entries: list[dict[str, Any]] = []
    transitions: list[dict[str, Any]] = []

    cursor_ms = 0
    for idx, seg in enumerate(plan_item.get("segments", []), start=1):
        src = seg.get("image") or seg.get("url") or plan_item.get("url")
        if not src or str(src).startswith("http"):
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message=f"Segment #{idx} uses remote URL '{src}'; download local asset before EDL conversion.",
                phase="PHASE_05_EDIT_PLANNING",
            )
        aid = f"asset_{hashlib.md5(str(src).encode('utf-8')).hexdigest()[:8]}"
        if aid not in assets_map:
            pinfo = probe_media(src, workspace_root)
            assets_map[aid] = {
                "asset_id": aid,
                "path": str(src),
                "media_type": pinfo["media_type"],
                "duration_ms": pinfo["duration_ms"],
                "width": pinfo["width"],
                "height": pinfo["height"],
                "fps": pinfo["fps"],
                "has_audio": pinfo["has_audio"],
                "credit": seg.get("credit") or plan_item.get("credit", ""),
            }
        if seg.get("image"):
            s_in = 0
            s_out = int(round(float(seg.get("seconds", 5.0)) * 1000))
        else:
            s_in = int(round(float(seg.get("start", 0.0)) * 1000))
            s_out = int(round(float(seg.get("end", 5.0)) * 1000))
        speed = float(seg.get("speed", 1.0))
        dur_ms = int(round((s_out - s_in) / speed))
        cid = f"clip_{idx:03d}"
        purpose = "hook" if idx == 1 else ("cta" if idx == len(plan_item.get("segments", [])) else "main")
        clips.append(
            {
                "clip_id": cid,
                "asset_id": aid,
                "source_in_ms": s_in,
                "source_out_ms": s_out,
                "timeline_start_ms": cursor_ms,
                "track": "video_main",
                "purpose": purpose,
                "volume": float(seg.get("volume", 1.0)),
                "mute": bool(seg.get("mute", False)),
                "speed": speed,
                "fade_in_ms": 100,
                "fade_out_ms": 100,
                "effects": [seg["fx"]] if seg.get("fx") in ("zoomin", "zoomout") else ["none"],
                "note": seg.get("note", ""),
            }
        )
        say = str(seg.get("say", "")).strip()
        if say:
            captions_entries.append(
                {
                    "index": len(captions_entries) + 1,
                    "start_ms": cursor_ms + 100,
                    "end_ms": max(cursor_ms + 300, cursor_ms + dur_ms - 100),
                    "text": say[:60],
                }
            )
        if idx > 1:
            tr_raw = seg.get("transition", "cut")
            tr_map = {"cut": "cut", "dip": "dip_to_black", "flash": "flash", "fade": "fade"}
            tr_type = tr_map.get(tr_raw, "cut")
            transitions.append(
                {
                    "from_clip_id": f"clip_{idx - 1:03d}",
                    "to_clip_id": cid,
                    "type": tr_type,
                    "duration_ms": 0 if tr_type == "cut" else 250,
                }
            )
        cursor_ms += dur_ms

    return {
        "schema_version": "video-production-edl/1.0",
        "project": {
            "project_id": project_id,
            "job_id": job_id,
            "title": str(plan_item.get("title", "Untitled")),
            "platform": "youtube_long" if aspect == "16:9" else "youtube_shorts",
            "aspect_ratio": aspect,
            "language": "zh-TW",
            "target_duration_ms": cursor_ms,
            "style": str(plan_item.get("style", "gaming")),
            "created_at": datetime.now(timezone.utc).isoformat(),
        },
        "assets": list(assets_map.values()),
        "timeline": {
            "duration_ms": cursor_ms,
            "fps": fps,
            "width": w,
            "height": h,
            "tracks": ["video_main", "audio_main", "audio_bgm", "subtitle_main"],
        },
        "clips": clips,
        "captions": {
            "enabled": bool(captions_entries),
            "format": "srt",
            "burn_in": bool(captions_entries),
            "entries": captions_entries,
        },
        "audio_beds": [],
        "transitions": transitions,
        "output": {
            "output_path": output_path,
            "export_srt_path": str(Path(output_path).with_suffix(".srt")).replace("\\", "/"),
            "container": "mp4",
            "video_codec": "libx264",
            "audio_codec": "aac",
            "width": w,
            "height": h,
            "fps": fps,
            "crf": 20,
            "preset": "veryfast",
            "audio_bitrate": "192k",
            "sample_rate": 48000,
            "channels": 2,
        },
        "validation": {
            "validated": False,
            "validator_version": VALIDATOR_VERSION,
            "errors": [],
            "warnings": [],
        },
    }
