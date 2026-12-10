"""7 Specialized Video Production Agents (Phase 6).

Agents:
1. `ProducerAgent`          — Project intake & structured `ProjectBrief`
2. `MediaAnalystAgent`      — Parallel asset probe, scene/audio energy detection, verified transcripts
3. `CreativeDirectorAgent`  — Hook, 3s opening, narrative structure & `CreativePlan`
4. `EditingPlannerAgent`    — Generates & revises `video-production-edl/1.0` JSON EDL
5. `ToolOperatorAgent`      — Executes `video_adapter_render` strictly via registered tool layer
6. `QualityControllerAgent` — Executes separated Technical QC & Editorial QC
7. `DeliveryAgent`          — Packages versioned MP4, SRT, EDL, QC report, thumbnail & Delivery Manifest
"""
from __future__ import annotations

import array
import concurrent.futures
import hashlib
import json
import math
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import av

from pipeline.errors import ErrorCode, PipelineError, RecoveryAction
from pipeline.ffmpeg_adapter import FFMPEG_BIN, ROOT_DIR, resolve_in_workspace, run_safe_subprocess
from pipeline.state_store import StateStore, sha256_file
from pipeline.video_adapter_tools import invoke_tool


# ---------------------------------------------------------------------------
# Agent 1: Producer Agent
# ---------------------------------------------------------------------------

class ProducerAgent:
    name = "ProducerAgent"

    def run(self, request: dict[str, Any]) -> dict[str, Any]:
        project_id = str(request.get("project_id") or "").strip()
        job_id = str(request.get("job_id") or "").strip()
        title = str(request.get("title") or "").strip()
        if not project_id or not job_id or not title:
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message="Request must provide non-empty 'project_id', 'job_id', and 'title'.",
                phase="PHASE_01_PROJECT_INTAKE",
            )
        raw_assets = request.get("assets")
        if not isinstance(raw_assets, list) or not raw_assets:
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message="Request must provide a non-empty 'assets' list.",
                phase="PHASE_01_PROJECT_INTAKE",
            )

        platform = str(request.get("platform") or "youtube_shorts")
        if platform not in ("youtube_long", "youtube_shorts", "tiktok", "instagram_reels", "generic"):
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message=f"Unsupported platform: '{platform}'",
                phase="PHASE_01_PROJECT_INTAKE",
            )

        aspect_ratio = str(
            request.get("aspect_ratio")
            or ("16:9" if platform == "youtube_long" else "9:16")
        )
        if aspect_ratio == "16:9":
            width, height = int(request.get("width", 1920)), int(request.get("height", 1080))
        elif aspect_ratio == "9:16":
            width, height = int(request.get("width", 1080)), int(request.get("height", 1920))
        else:
            width, height = int(request.get("width", 1080)), int(request.get("height", 1080))

        target_duration_ms = int(
            request.get("target_duration_ms")
            or (480_000 if platform == "youtube_long" else 30_000)
        )
        if target_duration_ms < 500:
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message=f"target_duration_ms ({target_duration_ms}) must be >= 500ms.",
                phase="PHASE_01_PROJECT_INTAKE",
            )

        return {
            "project_id": project_id,
            "job_id": job_id,
            "title": title,
            "platform": platform,
            "audience": str(request.get("audience") or "繁體中文科技與影視觀眾"),
            "aspect_ratio": aspect_ratio,
            "width": width,
            "height": height,
            "fps": float(request.get("fps", 30.0)),
            "target_duration_ms": target_duration_ms,
            "category": str(request.get("category") or "gaming"),
            "style": str(request.get("style") or "documentary"),
            "language": str(request.get("language") or "zh-TW"),
            "tone": str(request.get("tone") or "節奏明快、查證嚴謹"),
            "script_lines": request.get("script_lines") or [],
            "bgm_path": request.get("bgm_path"),
            "bgm_volume": float(request.get("bgm_volume", 0.18)),
            "enable_asr": bool(request.get("enable_asr", False)),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }


# ---------------------------------------------------------------------------
# Agent 2: Media Analyst Agent (Parallel Asset Inspection)
# ---------------------------------------------------------------------------

class MediaAnalystAgent:
    name = "MediaAnalystAgent"

    def __init__(self, workspace_root: Path = ROOT_DIR, state_store: StateStore | None = None) -> None:
        self.workspace_root = workspace_root
        self.state_store = state_store

    def analyze_assets(self, asset_manifest: list[dict[str, Any]], enable_asr: bool = False) -> dict[str, Any]:
        """Analyze multiple raw media assets concurrently with verifiable timecodes.

        Rule: Any unanalyzed field MUST be marked 'unavailable' or 'unverified'.
        """
        max_workers = min(4, max(1, len(asset_manifest)))
        analyzed: list[dict[str, Any]] = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = {
                pool.submit(self._analyze_single_asset, item, enable_asr): item["asset_id"]
                for item in asset_manifest
            }
            for fut in concurrent.futures.as_completed(futures):
                analyzed.append(fut.result())

        # Preserve deterministic manifest order
        order = {item["asset_id"]: i for i, item in enumerate(asset_manifest)}
        analyzed.sort(key=lambda x: order.get(x["asset_id"], 999))

        # Detect duplicate files by SHA-256
        seen_hashes: dict[str, str] = {}
        duplicates: list[dict[str, str]] = []
        usable_video_ids: list[str] = []
        audio_bed_ids: list[str] = []

        for item in analyzed:
            sha = item.get("sha256")
            if sha and sha in seen_hashes:
                item["suitable"] = False
                item["rejection_reason"] = f"duplicate_of:{seen_hashes[sha]}"
                duplicates.append({"asset_id": item["asset_id"], "duplicate_of": seen_hashes[sha]})
            elif sha:
                seen_hashes[sha] = item["asset_id"]

            if item["suitable"]:
                if item["media_type"] in ("video", "image"):
                    usable_video_ids.append(item["asset_id"])
                elif item["media_type"] == "audio":
                    audio_bed_ids.append(item["asset_id"])

        return {
            "analyzed_at": datetime.now(timezone.utc).isoformat(),
            "total_assets": len(analyzed),
            "usable_video_assets": usable_video_ids,
            "usable_audio_beds": audio_bed_ids,
            "duplicates": duplicates,
            "assets": analyzed,
        }

    def _analyze_single_asset(self, asset_entry: dict[str, Any], enable_asr: bool) -> dict[str, Any]:
        aid = asset_entry["asset_id"]
        rel_path = asset_entry["path"]
        probe_env = invoke_tool(
            "video_adapter_probe",
            {"path": rel_path},
            workspace_root=self.workspace_root,
            state_store=self.state_store,
        )
        if not probe_env["ok"]:
            err = probe_env["error"]
            raise PipelineError(
                code=ErrorCode.ASSET_ERROR,
                message=f"MediaAnalyst failed to probe '{aid}' ({rel_path}): {err['message']}",
                phase="PHASE_03_MEDIA_ANALYSIS",
                details=err,
            )

        media = probe_env["data"]["media"]
        abs_path = Path(media["path"])
        file_hash = sha256_file(abs_path)
        dur_ms = int(media["duration_ms"])

        scenes = self._detect_visual_scenes(abs_path, media) if media["media_type"] == "video" else []
        audio_profile = self._analyze_audio_windows(abs_path, media) if media["has_audio"] else {
            "status": "unavailable",
            "reason": "no_audio_stream",
            "peak_windows_ms": [],
        }

        # Check sidecar SRT if present; run faster-whisper ONLY if explicitly requested
        sidecar_srt = abs_path.with_suffix(".srt")
        transcript_status = "unavailable"
        transcript_segments: list[dict[str, Any]] = []
        if sidecar_srt.exists():
            from pipeline.ffmpeg_adapter import parse_srt_file

            parsed = parse_srt_file(sidecar_srt)
            transcript_status = "verified_sidecar_srt"
            transcript_segments = [
                {
                    "asset_id": aid,
                    "start_ms": s["start_ms"],
                    "end_ms": s["end_ms"],
                    "text": s["text"],
                }
                for s in parsed
            ]
        elif enable_asr and media["has_audio"]:
            transcript_status, transcript_segments = self._try_whisper_asr(aid, abs_path, min(dur_ms, 30_000))

        # Mark B-roll candidate windows with verifiable millisecond bounds
        b_roll_candidates: list[dict[str, Any]] = []
        if media["media_type"] == "video" and dur_ms >= 500:
            if scenes:
                for sc in scenes:
                    if sc["end_ms"] - sc["start_ms"] >= 800 and not sc.get("is_dark", False):
                        b_roll_candidates.append(
                            {
                                "asset_id": aid,
                                "source_in_ms": sc["start_ms"],
                                "source_out_ms": sc["end_ms"],
                                "mean_luma": sc["mean_luma"],
                                "verified": True,
                            }
                        )
            if not b_roll_candidates:
                b_roll_candidates.append(
                    {
                        "asset_id": aid,
                        "source_in_ms": 0,
                        "source_out_ms": dur_ms,
                        "mean_luma": scenes[0]["mean_luma"] if scenes else "unverified",
                        "verified": True,
                    }
                )
        elif media["media_type"] == "image":
            b_roll_candidates.append(
                {
                    "asset_id": aid,
                    "source_in_ms": 0,
                    "source_out_ms": 5000,
                    "mean_luma": "unverified",
                    "verified": True,
                }
            )

        suitable = True
        rejection_reason = None
        if media["media_type"] == "video" and dur_ms < 300:
            suitable = False
            rejection_reason = "video_too_short_under_300ms"
        elif scenes and all(s.get("is_dark", False) for s in scenes):
            suitable = False
            rejection_reason = "all_sampled_scenes_dark"

        return {
            "asset_id": aid,
            "path": rel_path,
            "sha256": file_hash,
            "media_type": media["media_type"],
            "metadata": media,
            "audio_analysis": audio_profile,
            "transcript_status": transcript_status,
            "transcript": transcript_segments,
            "scenes": scenes,
            "visual_subjects": "unverified",  # Explicitly marked unverified unless vision model classifies
            "b_roll_candidates": b_roll_candidates,
            "suitable": suitable,
            "rejection_reason": rejection_reason,
            "role_hint": asset_entry.get("role", "auto"),
            "preferred_in_ms": asset_entry.get("preferred_in_ms"),
            "preferred_out_ms": asset_entry.get("preferred_out_ms"),
        }

    def _detect_visual_scenes(self, path: Path, media: dict[str, Any]) -> list[dict[str, Any]]:
        dur_ms = int(media["duration_ms"])
        if dur_ms <= 0:
            return []
        samples: list[tuple[int, float]] = []
        with av.open(str(path)) as container:
            v_streams = [s for s in container.streams if s.type == "video"]
            if not v_streams:
                return []
            vs = v_streams[0]
            tb = float(vs.time_base) if vs.time_base else (1.0 / max(1.0, float(media["fps"] or 30.0)))
            step_frames = max(1, int(round(float(media["fps"] or 30.0) * 1.0)))  # ~1 sample/sec, up to 30s
            for idx, frame in enumerate(container.decode(vs)):
                if idx % step_frames != 0:
                    continue
                pts_ms = int(round((frame.pts * tb) * 1000.0)) if frame.pts is not None else int(
                    round(idx / max(1.0, float(media["fps"] or 30.0)) * 1000.0)
                )
                luma = float(frame.to_ndarray(format="gray").mean())
                samples.append((min(pts_ms, dur_ms), round(luma, 2)))
                if len(samples) >= 30:
                    break

        if not samples:
            return [{"scene_index": 0, "start_ms": 0, "end_ms": dur_ms, "mean_luma": 100.0, "is_dark": False}]

        scenes: list[dict[str, Any]] = []
        cur_start = 0
        cur_lumas = [samples[0][1]]
        for i in range(1, len(samples)):
            t_ms, luma = samples[i]
            if abs(luma - samples[i - 1][1]) > 32.0 and (t_ms - cur_start) >= 1000:
                avg_l = round(sum(cur_lumas) / len(cur_lumas), 2)
                scenes.append(
                    {
                        "scene_index": len(scenes),
                        "start_ms": cur_start,
                        "end_ms": t_ms,
                        "mean_luma": avg_l,
                        "is_dark": avg_l < 8.0,
                    }
                )
                cur_start = t_ms
                cur_lumas = [luma]
            else:
                cur_lumas.append(luma)

        avg_l = round(sum(cur_lumas) / len(cur_lumas), 2)
        scenes.append(
            {
                "scene_index": len(scenes),
                "start_ms": cur_start,
                "end_ms": dur_ms,
                "mean_luma": avg_l,
                "is_dark": avg_l < 8.0,
            }
        )
        return scenes

    def _analyze_audio_windows(self, path: Path, media: dict[str, Any]) -> dict[str, Any]:
        dur_s = min(60.0, max(1.0, int(media["duration_ms"]) / 1000.0))
        res = run_safe_subprocess(
            [
                FFMPEG_BIN, "-hide_banner", "-v", "error",
                "-t", f"{dur_s:.2f}", "-i", str(path),
                "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-",
            ],
            timeout_sec=30.0,
            phase="PHASE_03_MEDIA_ANALYSIS",
        )
        pcm = array.array("h")
        pcm.frombytes(res.stdout[: (len(res.stdout) // 2) * 2])
        if not pcm:
            return {"status": "unavailable", "reason": "empty_pcm", "peak_windows_ms": []}

        # 1-second RMS windows
        peaks: list[dict[str, Any]] = []
        all_db: list[float] = []
        for sec_idx in range(0, len(pcm), 8000):
            chunk = pcm[sec_idx : sec_idx + 8000]
            if not chunk:
                break
            rms = math.sqrt(sum(float(x) * float(x) for x in chunk) / len(chunk)) / 32768.0
            db = 20.0 * math.log10(rms) if rms > 0 else -120.0
            all_db.append(db)
            st_ms = int((sec_idx / 8000) * 1000)
            en_ms = min(int(media["duration_ms"]), st_ms + 1000)
            peaks.append({"start_ms": st_ms, "end_ms": en_ms, "rms_dbfs": round(db, 2)})

        peaks_sorted = sorted(peaks, key=lambda w: w["rms_dbfs"], reverse=True)[:5]
        return {
            "status": "verified",
            "mean_dbfs": round(sum(all_db) / len(all_db), 2),
            "peak_windows_ms": peaks_sorted,
        }

    def _try_whisper_asr(self, aid: str, path: Path, max_ms: int) -> tuple[str, list[dict[str, Any]]]:
        try:
            from faster_whisper import WhisperModel

            model = WhisperModel("tiny", device="cpu", compute_type="int8", local_files_only=True)
            segs, _ = model.transcribe(str(path), vad_filter=True)
            out: list[dict[str, Any]] = []
            for s in segs:
                if s.start * 1000 > max_ms:
                    break
                out.append(
                    {
                        "asset_id": aid,
                        "start_ms": int(round(s.start * 1000)),
                        "end_ms": int(round(s.end * 1000)),
                        "text": s.text.strip(),
                    }
                )
            return ("verified_whisper_local", out)
        except Exception:
            return ("unavailable", [])


# ---------------------------------------------------------------------------
# Agent 3: Creative Director Agent
# ---------------------------------------------------------------------------

class CreativeDirectorAgent:
    name = "CreativeDirectorAgent"

    def create_plan(self, brief: dict[str, Any], media_analysis: dict[str, Any]) -> dict[str, Any]:
        usable_ids = media_analysis["usable_video_assets"]
        if not usable_ids:
            raise PipelineError(
                code=ErrorCode.ASSET_ERROR,
                message="Zero suitable video/image assets available after Media Analysis.",
                phase="PHASE_04_CREATIVE_PLANNING",
            )

        target_ms = int(brief["target_duration_ms"])
        platform = brief["platform"]
        # Determine beat structure based on duration & platform
        if target_ms <= 8000 or len(usable_ids) == 1:
            beats = [
                {"beat_id": "beat_01_hook", "purpose": "hook", "share": 0.45, "emotion": "shock_impact"},
                {"beat_id": "beat_02_climax", "purpose": "climax", "share": 0.55, "emotion": "high_tension"},
            ]
        elif platform in ("youtube_shorts", "tiktok", "instagram_reels"):
            beats = [
                {"beat_id": "beat_01_hook", "purpose": "hook", "share": 0.25, "emotion": "instant_punch"},
                {"beat_id": "beat_02_main", "purpose": "main", "share": 0.35, "emotion": "rising_conflict"},
                {"beat_id": "beat_03_climax", "purpose": "climax", "share": 0.25, "emotion": "peak_payoff"},
                {"beat_id": "beat_04_cta", "purpose": "cta", "share": 0.15, "emotion": "loop_curiosity"},
            ]
        else:
            beats = [
                {"beat_id": "beat_01_hook", "purpose": "hook", "share": 0.18, "emotion": "cold_open_shock"},
                {"beat_id": "beat_02_setup", "purpose": "intro", "share": 0.22, "emotion": "context_tension"},
                {"beat_id": "beat_03_core", "purpose": "main", "share": 0.25, "emotion": "investigation"},
                {"beat_id": "beat_04_climax", "purpose": "climax", "share": 0.20, "emotion": "dramatic_turn"},
                {"beat_id": "beat_05_cta", "purpose": "cta", "share": 0.15, "emotion": "reflective_cta"},
            ]

        return {
            "project_id": brief["project_id"],
            "job_id": brief["job_id"],
            "hook_strategy": f"Open within first 3000ms on strongest visual/audio beat for '{brief['title']}'.",
            "first_3s_opening": "Immediate visual cut + high-contrast caption hook, zero dead-air intro.",
            "pacing_rule": {
                "max_shot_ms": 7000 if platform != "youtube_long" else 15000,
                "transition_style": "cut_with_climax_fade",
            },
            "emotional_arc": [b["emotion"] for b in beats],
            "visual_style": {
                "aspect_ratio": brief["aspect_ratio"],
                "font_name": "Microsoft JhengHei",
                "font_size": 22 if brief["aspect_ratio"] == "16:9" else 20,
            },
            "narrative_beats": beats,
            "audio_direction": {
                "use_bgm": bool(media_analysis["usable_audio_beds"] or brief.get("bgm_path")),
                "bgm_volume": float(brief.get("bgm_volume", 0.18)),
                "clip_dialogue_volume": 0.85,
            },
        }


# ---------------------------------------------------------------------------
# Agent 4: Editing Planner Agent (EDL 1.0 Author & Auto-Reviser)
# ---------------------------------------------------------------------------

class EditingPlannerAgent:
    name = "EditingPlannerAgent"

    def build_edl(
        self,
        brief: dict[str, Any],
        media_analysis: dict[str, Any],
        creative_plan: dict[str, Any],
        output_dir: Path,
    ) -> dict[str, Any]:
        usable_assets = [a for a in media_analysis["assets"] if a["suitable"] and a["media_type"] in ("video", "image")]
        audio_assets = [a for a in media_analysis["assets"] if a["suitable"] and a["media_type"] == "audio"]
        if not usable_assets:
            raise PipelineError(
                code=ErrorCode.ASSET_ERROR,
                message="EditingPlanner found no usable video/image assets.",
                phase="PHASE_05_EDIT_PLANNING",
            )

        edl_assets: list[dict[str, Any]] = []
        for a in usable_assets + audio_assets:
            meta = a["metadata"]
            edl_assets.append(
                {
                    "asset_id": a["asset_id"],
                    "path": a["path"],
                    "media_type": a["media_type"],
                    "duration_ms": int(meta["duration_ms"]),
                    "width": int(meta["width"]),
                    "height": int(meta["height"]),
                    "fps": float(meta["fps"]),
                    "has_audio": bool(meta["has_audio"]),
                }
            )

        target_total_ms = int(brief["target_duration_ms"])
        beats = creative_plan["narrative_beats"]
        max_shot_ms = int(creative_plan["pacing_rule"]["max_shot_ms"])

        clips: list[dict[str, Any]] = []
        transitions: list[dict[str, Any]] = []
        cursor_ms = 0
        asset_usage_offset: dict[str, int] = {}

        for b_idx, beat in enumerate(beats):
            beat_budget_ms = (
                target_total_ms - cursor_ms
                if b_idx == len(beats) - 1
                else max(1000, int(round(target_total_ms * float(beat["share"]))))
            )
            if beat_budget_ms <= 0:
                continue

            # Split beat into sub-shots if beat_budget_ms > max_shot_ms
            num_sub = max(1, math.ceil(beat_budget_ms / max_shot_ms))
            rem_beat = beat_budget_ms

            for s_idx in range(num_sub):
                want_ms = rem_beat if s_idx == num_sub - 1 else max(1000, beat_budget_ms // num_sub)
                chosen = usable_assets[(len(clips)) % len(usable_assets)]
                aid = chosen["asset_id"]
                a_dur = int(chosen["metadata"]["duration_ms"])

                pref_in = chosen.get("preferred_in_ms")
                pref_out = chosen.get("preferred_out_ms")

                if chosen["media_type"] == "image":
                    s_in = 0
                    s_out = want_ms
                else:
                    if pref_in is not None and pref_out is not None and aid not in asset_usage_offset:
                        s_in = max(0, min(int(pref_in), max(0, a_dur - 500)))
                        avail = max(400, min(int(pref_out), a_dur) - s_in)
                    else:
                        prev_off = asset_usage_offset.get(aid, 0)
                        s_in = prev_off if (prev_off + 800 <= a_dur) else 0
                        avail = max(400, a_dur - s_in)

                    actual_len = min(want_ms, avail)
                    s_out = s_in + actual_len
                    asset_usage_offset[aid] = s_out

                clip_dur = s_out - s_in
                rem_beat = max(0, rem_beat - clip_dur)
                cid = f"clip_{len(clips) + 1:02d}_{beat['purpose']}"

                clips.append(
                    {
                        "clip_id": cid,
                        "asset_id": aid,
                        "source_in_ms": int(s_in),
                        "source_out_ms": int(s_out),
                        "timeline_start_ms": int(cursor_ms),
                        "track": "video_main",
                        "purpose": beat["purpose"] if s_idx == 0 else "b_roll",
                        "volume": float(creative_plan["audio_direction"]["clip_dialogue_volume"]),
                        "mute": False,
                        "speed": 1.0,
                        "fade_in_ms": 120 if len(clips) == 0 else 60,
                        "fade_out_ms": 150,
                        "effects": ["zoomin"] if chosen["media_type"] == "image" else ["none"],
                        "note": f"{beat['beat_id']} shot {s_idx + 1}",
                    }
                )
                if len(clips) > 1:
                    prev_cid = clips[-2]["clip_id"]
                    tr_type = "fade" if beat["purpose"] == "climax" and s_idx == 0 else "cut"
                    transitions.append(
                        {
                            "from_clip_id": prev_cid,
                            "to_clip_id": cid,
                            "type": tr_type,
                            "duration_ms": 200 if tr_type != "cut" else 0,
                        }
                    )
                cursor_ms += clip_dur

        total_timeline_ms = cursor_ms

        # Captions planning (from script_lines or beat titles, strictly paced <= 16 CPS)
        script_lines: list[str] = list(brief.get("script_lines") or [])
        if not script_lines:
            script_lines = [
                f"{brief['title']} — 關鍵現場直擊",
                "完整數據與核心轉折一次拆解",
                "記得按讚訂閱掌握最新深度解析",
            ]
        caption_entries: list[dict[str, Any]] = []
        slot_ms = max(1200, total_timeline_ms // max(1, len(script_lines)))
        cap_cursor = 150
        for idx, text in enumerate(script_lines, start=1):
            if cap_cursor + 500 > total_timeline_ms:
                break
            en_ms = min(total_timeline_ms - 100, cap_cursor + slot_ms - 150)
            dur_s = max(0.5, (en_ms - cap_cursor) / 1000.0)
            max_chars = max(6, int(dur_s * 16))
            clean_txt = str(text).strip()[:max_chars]
            caption_entries.append(
                {
                    "index": idx,
                    "start_ms": int(cap_cursor),
                    "end_ms": int(en_ms),
                    "text": clean_txt,
                }
            )
            cap_cursor = en_ms + 150

        # Audio beds planning
        audio_beds: list[dict[str, Any]] = []
        if audio_assets:
            ba = audio_assets[0]
            b_dur = int(ba["metadata"]["duration_ms"])
            need_loop = total_timeline_ms > b_dur
            audio_beds.append(
                {
                    "bed_id": "bed_bgm_main",
                    "asset_id": ba["asset_id"],
                    "source_in_ms": 0,
                    "source_out_ms": total_timeline_ms if need_loop else min(total_timeline_ms, b_dur),
                    "timeline_start_ms": 0,
                    "volume": float(brief.get("bgm_volume", 0.18)),
                    "fade_in_ms": min(500, total_timeline_ms // 4),
                    "fade_out_ms": min(700, total_timeline_ms // 4),
                    "loop": need_loop,
                }
            )

        rel_out_dir = str(output_dir.resolve().relative_to(ROOT_DIR.resolve())).replace("\\", "/")
        return {
            "schema_version": "video-production-edl/1.0",
            "project": {
                "project_id": brief["project_id"],
                "job_id": brief["job_id"],
                "title": brief["title"],
                "platform": brief["platform"],
                "aspect_ratio": brief["aspect_ratio"],
                "language": brief["language"],
                "target_duration_ms": total_timeline_ms,
                "style": brief["style"],
                "audience": brief["audience"],
                "created_at": brief["created_at"],
            },
            "assets": edl_assets,
            "timeline": {
                "duration_ms": total_timeline_ms,
                "fps": float(brief["fps"]),
                "width": int(brief["width"]),
                "height": int(brief["height"]),
                "tracks": ["video_main", "audio_main", "audio_bgm", "subtitle_main"],
            },
            "clips": clips,
            "captions": {
                "enabled": bool(caption_entries),
                "format": "srt",
                "burn_in": bool(caption_entries),
                "font_name": creative_plan["visual_style"]["font_name"],
                "font_size": creative_plan["visual_style"]["font_size"],
                "entries": caption_entries,
            },
            "audio_beds": audio_beds,
            "transitions": transitions,
            "output": {
                "output_path": f"{rel_out_dir}/final.mp4",
                "export_srt_path": f"{rel_out_dir}/final.srt",
                "container": "mp4",
                "video_codec": "libx264",
                "audio_codec": "aac",
                "width": int(brief["width"]),
                "height": int(brief["height"]),
                "fps": float(brief["fps"]),
                "crf": 20,
                "preset": "veryfast",
                "audio_bitrate": "192k",
                "sample_rate": 48000,
                "channels": 2,
            },
            "validation": {
                "validated": False,
                "validator_version": "1.0.0",
                "errors": [],
                "warnings": [],
            },
        }

    def apply_revisions(self, edl: dict[str, Any], directives: list[dict[str, Any]]) -> dict[str, Any]:
        """Deterministic Phase 10 auto-repair of EDL from QC `revision_directives`."""
        revised = json.loads(json.dumps(edl))
        for d in directives:
            action = d.get("action")
            if action == "shorten_or_extend_caption":
                idx = d.get("caption_index")
                for sub in revised.get("captions", {}).get("entries", []):
                    if sub["index"] == idx:
                        dur_s = max(0.5, (sub["end_ms"] - sub["start_ms"]) / 1000.0)
                        max_len = max(4, int(dur_s * 15))
                        sub["text"] = sub["text"][:max_len]
            elif action == "trim_opening_hook":
                max_ms = int(d.get("max_ms", 5000))
                if revised["clips"]:
                    c0 = revised["clips"][0]
                    cur_len = c0["source_out_ms"] - c0["source_in_ms"]
                    if cur_len > max_ms:
                        c0["source_out_ms"] = c0["source_in_ms"] + max_ms
                        c0["purpose"] = "hook"
                        self._recompute_timeline(revised)
            elif action == "split_long_clips":
                max_clip_ms = int(d.get("max_clip_ms", 8000))
                new_clips: list[dict[str, Any]] = []
                for c in revised["clips"]:
                    c_len = c["source_out_ms"] - c["source_in_ms"]
                    if c_len > max_clip_ms:
                        mid = c["source_in_ms"] + c_len // 2
                        c1 = {**c, "clip_id": f"{c['clip_id']}_a", "source_out_ms": mid}
                        c2 = {**c, "clip_id": f"{c['clip_id']}_b", "source_in_ms": mid, "purpose": "b_roll"}
                        new_clips.extend([c1, c2])
                    else:
                        new_clips.append(c)
                revised["clips"] = new_clips
                revised["transitions"] = []
                self._recompute_timeline(revised)
            elif action == "deduplicate_consecutive_clip":
                cid = d.get("clip_id")
                if len(revised["clips"]) > 1:
                    revised["clips"] = [c for c in revised["clips"] if c["clip_id"] != cid]
                    revised["transitions"] = []
                    self._recompute_timeline(revised)
            elif action == "boost_audio_levels":
                for bed in revised.get("audio_beds", []):
                    bed["volume"] = min(1.0, max(0.25, float(bed.get("volume", 0.1)) * 3.0))
                for c in revised.get("clips", []):
                    if not c.get("mute", False):
                        c["volume"] = min(1.5, max(0.8, float(c.get("volume", 0.5)) * 2.0))
        return revised

    @staticmethod
    def _recompute_timeline(edl: dict[str, Any]) -> None:
        cursor = 0
        for c in edl["clips"]:
            c["timeline_start_ms"] = cursor
            speed = float(c.get("speed", 1.0))
            cursor += int(round((c["source_out_ms"] - c["source_in_ms"]) / speed))
        edl["timeline"]["duration_ms"] = cursor
        edl["project"]["target_duration_ms"] = cursor
        for bed in edl.get("audio_beds", []):
            if bed.get("loop", False):
                bed["source_out_ms"] = cursor
        if edl.get("captions", {}).get("enabled"):
            valid_caps = []
            for sub in edl["captions"]["entries"]:
                if sub["start_ms"] < cursor - 200:
                    sub["end_ms"] = min(sub["end_ms"], cursor - 50)
                    if sub["end_ms"] > sub["start_ms"]:
                        valid_caps.append(sub)
            for i, sub in enumerate(valid_caps, 1):
                sub["index"] = i
            edl["captions"]["entries"] = valid_caps


# ---------------------------------------------------------------------------
# Agent 5: Tool Operator Agent
# ---------------------------------------------------------------------------

class ToolOperatorAgent:
    name = "ToolOperatorAgent"

    def __init__(self, workspace_root: Path = ROOT_DIR, state_store: StateStore | None = None) -> None:
        self.workspace_root = workspace_root
        self.state_store = state_store

    def dry_run(self, edl: dict[str, Any]) -> dict[str, Any]:
        env = invoke_tool(
            "video_adapter_render",
            {"edl": edl, "dry_run": True},
            workspace_root=self.workspace_root,
            state_store=self.state_store,
        )
        if not env["ok"]:
            err = env["error"]
            raise PipelineError(
                code=ErrorCode(err["error_code"]),
                message=err["message"],
                phase="PHASE_06_DRY_RUN",
                recoverable=bool(err.get("recoverable", False)),
                details=err.get("details", {}),
            )
        return env["data"]

    def execute_render(
        self,
        edl: dict[str, Any],
        *,
        timeout_sec: float = 600.0,
        force_rerender: bool = False,
        interrupt_after_ms: int | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "edl": edl,
            "dry_run": False,
            "timeout_sec": timeout_sec,
            "force_rerender": force_rerender,
        }
        if interrupt_after_ms is not None:
            params["interrupt_after_ms"] = interrupt_after_ms

        env = invoke_tool(
            "video_adapter_render",
            params,
            workspace_root=self.workspace_root,
            state_store=self.state_store,
        )
        if not env["ok"]:
            err = env["error"]
            raise PipelineError(
                code=ErrorCode(err["error_code"]),
                message=err["message"],
                phase="PHASE_07_EDIT_EXECUTION",
                recoverable=bool(err.get("recoverable", False)),
                recovery_action=RecoveryAction(err.get("recovery_action", "ABORT_FATAL")),
                details=err.get("details", {}),
            )

        render_res = env["data"]["render_result"]
        out_p = Path(render_res["output_path"])
        if not out_p.exists() or out_p.stat().st_size == 0:
            raise PipelineError(
                code=ErrorCode.RENDER_ERROR,
                message="ToolOperator verification failed: rendered MP4 missing or empty on disk.",
                phase="PHASE_07_EDIT_EXECUTION",
            )
        return env["data"]


# ---------------------------------------------------------------------------
# Agent 6: Quality Controller Agent
# ---------------------------------------------------------------------------

class QualityControllerAgent:
    name = "QualityControllerAgent"

    def __init__(self, workspace_root: Path = ROOT_DIR, state_store: StateStore | None = None) -> None:
        self.workspace_root = workspace_root
        self.state_store = state_store

    def run_technical(self, output_path: str, edl: dict[str, Any]) -> dict[str, Any]:
        env = invoke_tool(
            "video_adapter_qc",
            {"output_path": output_path, "edl": edl, "mode": "technical"},
            workspace_root=self.workspace_root,
            state_store=self.state_store,
        )
        if not env["ok"]:
            err = env["error"]
            raise PipelineError(
                code=ErrorCode.TECHNICAL_QC_ERROR,
                message=err["message"],
                phase="PHASE_08_TECHNICAL_QC",
                details=err,
            )
        tech = env["data"]["technical_qc"]
        if not tech["passed"]:
            raise PipelineError(
                code=ErrorCode.TECHNICAL_QC_ERROR,
                message="Technical QC failed: " + "; ".join(tech["errors"]),
                phase="PHASE_08_TECHNICAL_QC",
                recoverable=True,
                recovery_action=RecoveryAction.REVISE_EDL,
                details={"technical_qc": tech},
            )
        return tech

    def run_editorial(
        self, output_path: str, edl: dict[str, Any], technical_qc: dict[str, Any]
    ) -> dict[str, Any]:
        env = invoke_tool(
            "video_adapter_qc",
            {"output_path": output_path, "edl": edl, "mode": "editorial"},
            workspace_root=self.workspace_root,
            state_store=self.state_store,
        )
        if not env["ok"]:
            err = env["error"]
            raise PipelineError(
                code=ErrorCode.EDITORIAL_QC_ERROR,
                message=err["message"],
                phase="PHASE_09_EDITORIAL_QC",
                details=err,
            )
        edit = env["data"]["editorial_qc"]
        if not edit["passed"]:
            raise PipelineError(
                code=ErrorCode.EDITORIAL_QC_ERROR,
                message=f"Editorial QC score {edit['score_10']}/10 failed: " + "; ".join(edit["errors"]),
                phase="PHASE_09_EDITORIAL_QC",
                recoverable=True,
                recovery_action=RecoveryAction.REVISE_EDL,
                details={"editorial_qc": edit, "revision_directives": edit["revision_directives"]},
            )
        return edit


# ---------------------------------------------------------------------------
# Agent 7: Delivery Agent
# ---------------------------------------------------------------------------

class DeliveryAgent:
    name = "DeliveryAgent"

    def __init__(self, workspace_root: Path = ROOT_DIR) -> None:
        self.workspace_root = workspace_root

    def package_delivery(
        self,
        *,
        brief: dict[str, Any],
        edl: dict[str, Any],
        render_result: dict[str, Any],
        technical_qc: dict[str, Any],
        editorial_qc: dict[str, Any],
        revision_count: int,
        delivery_dir: Path,
    ) -> dict[str, Any]:
        if not technical_qc.get("passed") or not editorial_qc.get("passed"):
            raise PipelineError(
                code=ErrorCode.DELIVERY_ERROR,
                message="Delivery gate blocked: both Technical QC and Editorial QC must pass before delivery.",
                phase="PHASE_11_DELIVERY",
            )

        mp4_path = Path(render_result["output_path"])
        if not mp4_path.exists() or mp4_path.stat().st_size == 0:
            raise PipelineError(
                code=ErrorCode.DELIVERY_ERROR,
                message=f"Final MP4 missing at delivery gate: {mp4_path}",
                phase="PHASE_11_DELIVERY",
            )

        version_tag = f"v{revision_count + 1}"
        ver_dir = delivery_dir / version_tag
        ver_dir.mkdir(parents=True, exist_ok=True)

        # Save frozen project EDL, QC report, thumbnail, and production report
        edl_out = ver_dir / "project.edl.json"
        edl_out.write_text(json.dumps(edl, ensure_ascii=False, indent=2), encoding="utf-8")

        qc_out = ver_dir / "qc_report.json"
        qc_out.write_text(
            json.dumps({"technical_qc": technical_qc, "editorial_qc": editorial_qc}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        delivered_mp4 = ver_dir / "final.mp4"
        if mp4_path.resolve() != delivered_mp4.resolve():
            shutil.copy2(str(mp4_path), str(delivered_mp4))

        delivered_srt: Path | None = None
        if render_result.get("srt_path") and Path(render_result["srt_path"]).exists():
            delivered_srt = ver_dir / "final.srt"
            if Path(render_result["srt_path"]).resolve() != delivered_srt.resolve():
                shutil.copy2(render_result["srt_path"], str(delivered_srt))

        # Generate thumbnail frame at 15% into timeline
        thumb_path = ver_dir / "thumbnail.jpg"
        seek_s = max(0.1, (int(edl["timeline"]["duration_ms"]) / 1000.0) * 0.15)
        run_safe_subprocess(
            [
                FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{seek_s:.2f}", "-i", str(delivered_mp4),
                "-frames:v", "1", "-q:v", "3", str(thumb_path),
            ],
            timeout_sec=30.0,
            phase="PHASE_11_DELIVERY",
        )

        contact_sheet_src = editorial_qc.get("contact_sheet_path")
        delivered_sheet: Path | None = None
        if contact_sheet_src and Path(contact_sheet_src).exists():
            delivered_sheet = ver_dir / "qc_contact_sheet.jpg"
            if Path(contact_sheet_src).resolve() != delivered_sheet.resolve():
                shutil.copy2(contact_sheet_src, str(delivered_sheet))

        report_md = ver_dir / "PRODUCTION_REPORT.md"
        report_md.write_text(
            f"# Production Delivery Report — {brief['title']}\n\n"
            f"- **Project ID**: `{brief['project_id']}`\n"
            f"- **Job ID**: `{brief['job_id']}`\n"
            f"- **Version**: `{version_tag}` (Revisions: {revision_count})\n"
            f"- **Platform / Aspect**: `{brief['platform']}` / `{brief['aspect_ratio']}`\n"
            f"- **Duration**: `{technical_qc['probed']['duration_ms']} ms` (`{technical_qc['probed']['width']}x{technical_qc['probed']['height']} @ {technical_qc['probed']['fps']} fps`)\n"
            f"- **Technical QC**: `PASS` (Engine: `{technical_qc['probe_engine']}`)\n"
            f"- **Editorial QC**: `PASS` (`{editorial_qc['score_10']}/10`)\n",
            encoding="utf-8",
        )

        files_inventory: list[dict[str, Any]] = []
        for fpath in [delivered_mp4, delivered_srt, edl_out, qc_out, thumb_path, delivered_sheet, report_md]:
            if fpath and fpath.exists():
                files_inventory.append(
                    {
                        "name": fpath.name,
                        "path": str(fpath.resolve()),
                        "size_bytes": fpath.stat().st_size,
                        "sha256": sha256_file(fpath),
                    }
                )

        manifest = {
            "manifest_version": "1.0",
            "project_id": brief["project_id"],
            "job_id": brief["job_id"],
            "title": brief["title"],
            "version": version_tag,
            "revision_count": revision_count,
            "delivered_at": datetime.now(timezone.utc).isoformat(),
            "output_mp4": str(delivered_mp4.resolve()),
            "output_srt": str(delivered_srt.resolve()) if delivered_srt and delivered_srt.exists() else None,
            "thumbnail_jpg": str(thumb_path.resolve()) if thumb_path.exists() else None,
            "edl_path": str(edl_out.resolve()),
            "qc_summary": {
                "technical_passed": True,
                "editorial_passed": True,
                "editorial_score_10": editorial_qc["score_10"],
            },
            "files": files_inventory,
        }
        # Clean user-facing export: copy final MP4 (+ optional SRT & preview.jpg) directly into
        # output/<YYYY-MM-DD>/<category>/<slug>/ without polluting output/ with internal JSON/version logs.
        import re as _re
        from datetime import date as _date

        today_str = _date.today().isoformat()
        cat = str(brief.get("category") or "gaming")
        safe_title = _re.sub(r"[^\w\u4e00-\u9fff]+", "_", str(brief["title"])).strip("_")[:36] or brief["job_id"]
        is_long = brief.get("aspect_ratio") == "16:9"
        out_filename = "long.mp4" if is_long else "short.mp4"
        user_out_dir = self.workspace_root / "output" / today_str / cat / safe_title
        if not brief["job_id"].startswith("job_t"):  # Keep automated tests isolated inside data/
            user_out_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(delivered_mp4), str(user_out_dir / out_filename))
            if thumb_path.exists():
                shutil.copy2(str(thumb_path), str(user_out_dir / "preview.jpg"))
            if delivered_srt and delivered_srt.exists():
                shutil.copy2(str(delivered_srt), str(user_out_dir / "subtitles.srt"))
            manifest["user_output_mp4"] = str((user_out_dir / out_filename).resolve())

        manifest_path = ver_dir / "delivery_manifest.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        manifest["manifest_path"] = str(manifest_path.resolve())
        return manifest
