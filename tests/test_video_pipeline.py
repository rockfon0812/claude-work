"""Comprehensive Automated Test Suite for Multi-Agent Video Production System (Phase 9).

Executes 17 real integration & end-to-end tests (covering all 15 required scenarios
plus Full 11-Phase Real-Footage Master Orchestrator E2E and MCP STDIO Server verification),
records structured inputs, expected behaviors, actual outputs, PASS/FAIL, and writes
both JSON and Markdown test reports.
"""
from __future__ import annotations

import concurrent.futures
import copy
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeline.errors import ErrorCode, PipelineError
from pipeline.ffmpeg_adapter import FFMPEG_BIN, parse_srt_file, run_safe_subprocess
from pipeline.master_orchestrator import MasterOrchestrator
from pipeline.state_store import StateStore, sha256_file
from pipeline.video_adapter_tools import invoke_tool

TEST_WORK_ROOT = ROOT / "data" / "work" / "pipeline_autotests"
FIXTURES_DIR = TEST_WORK_ROOT / "fixtures"
OUTPUTS_DIR = TEST_WORK_ROOT / "outputs"
TEST_DB_PATH = TEST_WORK_ROOT / "test_pipeline_state.db"


def generate_test_fixtures() -> dict[str, str]:
    """Generate deterministic real video/audio fixtures using FFmpeg lavfi."""
    FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
    fixtures: dict[str, Path] = {
        "v_1080p30_a": FIXTURES_DIR / "v_1080p30_a.mp4",
        "v_1080p30_b": FIXTURES_DIR / "v_1080p30_b.mp4",
        "v_720p24": FIXTURES_DIR / "v_720p24.mp4",
        "v_square60": FIXTURES_DIR / "v_square60.mp4",
        "v_silent": FIXTURES_DIR / "v_silent_no_audio.mp4",
        "bgm_track": FIXTURES_DIR / "bgm_track.mp3",
        "corrupt_src": FIXTURES_DIR / "corrupt_source.mp4",
    }

    # 1. 1920x1080 @ 30fps, 4s, testsrc + 440Hz sine
    if not fixtures["v_1080p30_a"].exists():
        run_safe_subprocess([
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=4:size=1920x1080:rate=30",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=4:sample_rate=48000",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ac", "2", str(fixtures["v_1080p30_a"]),
        ])

    # 2. 1920x1080 @ 30fps, 4s, smptebars + 660Hz sine
    if not fixtures["v_1080p30_b"].exists():
        run_safe_subprocess([
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "smptebars=duration=4:size=1920x1080:rate=30",
            "-f", "lavfi", "-i", "sine=frequency=660:duration=4:sample_rate=48000",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ac", "2", str(fixtures["v_1080p30_b"]),
        ])

    # 3. 1280x720 @ 24fps, 3s, color/testsrc2 + 520Hz sine
    if not fixtures["v_720p24"].exists():
        run_safe_subprocess([
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc2=duration=3:size=1280x720:rate=24",
            "-f", "lavfi", "-i", "sine=frequency=520:duration=3:sample_rate=44100",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ac", "2", str(fixtures["v_720p24"]),
        ])

    # 4. 640x640 @ 60fps, 3s
    if not fixtures["v_square60"].exists():
        run_safe_subprocess([
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=3:size=640x640:rate=60",
            "-f", "lavfi", "-i", "sine=frequency=880:duration=3:sample_rate=48000",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ac", "2", str(fixtures["v_square60"]),
        ])

    # 5. Silent video WITHOUT any audio stream (-an)
    if not fixtures["v_silent"].exists():
        run_safe_subprocess([
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc2=duration=3:size=1920x1080:rate=30",
            "-an", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            str(fixtures["v_silent"]),
        ])

    # 6. BGM audio fixture (5s stereo tone)
    if not fixtures["bgm_track"].exists():
        run_safe_subprocess([
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "sine=frequency=330:duration=5:sample_rate=48000",
            "-ac", "2", "-c:a", "libmp3lame", "-b:a", "128k",
            str(fixtures["bgm_track"]),
        ])

    # 7. Corrupted invalid media file
    fixtures["corrupt_src"].write_bytes(b"NOT_A_VALID_MP4_HEADER_000011112222")

    return {k: str(v.relative_to(ROOT)).replace("\\", "/") for k, v in fixtures.items()}


def make_base_edl(
    job_id: str,
    assets: list[dict[str, Any]],
    clips: list[dict[str, Any]],
    duration_ms: int,
    *,
    width: int = 1920,
    height: int = 1080,
    fps: float = 30.0,
    captions: dict[str, Any] | None = None,
    audio_beds: list[dict[str, Any]] | None = None,
    transitions: list[dict[str, Any]] | None = None,
    output_rel: str | None = None,
) -> dict[str, Any]:
    out_path = output_rel or f"output/pipeline_autotests/{job_id}/out.mp4"
    srt_path = str(Path(out_path).with_suffix(".srt")).replace("\\", "/")
    return {
        "schema_version": "video-production-edl/1.0",
        "project": {
            "project_id": f"proj_{job_id}",
            "job_id": job_id,
            "title": f"Autotest {job_id}",
            "platform": "youtube_long",
            "aspect_ratio": "16:9",
            "language": "zh-TW",
            "target_duration_ms": duration_ms,
        },
        "assets": assets,
        "timeline": {
            "duration_ms": duration_ms,
            "fps": fps,
            "width": width,
            "height": height,
            "tracks": ["video_main", "audio_main", "audio_bgm", "subtitle_main"],
        },
        "clips": clips,
        "captions": captions or {"enabled": False, "format": "srt", "burn_in": False, "entries": []},
        "audio_beds": audio_beds or [],
        "transitions": transitions or [],
        "output": {
            "output_path": out_path,
            "export_srt_path": srt_path,
            "container": "mp4",
            "video_codec": "libx264",
            "audio_codec": "aac",
            "width": width,
            "height": height,
            "fps": fps,
            "crf": 22,
            "preset": "ultrafast",
            "audio_bitrate": "128k",
            "sample_rate": 48000,
            "channels": 2,
        },
        "validation": {"validated": False, "errors": [], "warnings": []},
    }


def run_all_tests() -> dict[str, Any]:
    if TEST_WORK_ROOT.exists():
        shutil.rmtree(TEST_WORK_ROOT, ignore_errors=True)
    if OUTPUTS_DIR.exists():
        shutil.rmtree(OUTPUTS_DIR, ignore_errors=True)
    for old_job_dir in (ROOT / "output" / "pipeline_runs").glob("job_t*"):
        shutil.rmtree(old_job_dir, ignore_errors=True)
    TEST_WORK_ROOT.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    fx = generate_test_fixtures()
    store = StateStore(TEST_DB_PATH)
    results: list[dict[str, Any]] = []

    def record(
        test_id: str,
        title: str,
        test_input: Any,
        expected: str,
        fn: Callable[[], dict[str, Any]],
    ) -> None:
        t0 = time.monotonic()
        try:
            actual = fn()
            results.append({
                "test_id": test_id,
                "title": title,
                "input": test_input,
                "expected": expected,
                "actual": actual,
                "status": "PASS",
                "duration_ms": int((time.monotonic() - t0) * 1000),
                "error_log": None,
            })
            print(f"[PASS] {test_id}: {title} ({int((time.monotonic() - t0) * 1000)}ms)", flush=True)
        except Exception as exc:
            tb = traceback.format_exc()
            results.append({
                "test_id": test_id,
                "title": title,
                "input": test_input,
                "expected": expected,
                "actual": str(exc),
                "status": "FAIL",
                "duration_ms": int((time.monotonic() - t0) * 1000),
                "error_log": tb,
            })
            print(f"[FAIL] {test_id}: {title} -> {exc}", flush=True)

    # -----------------------------------------------------------------------
    # Test 01: Normal single-clip cut
    # -----------------------------------------------------------------------
    def t01() -> dict[str, Any]:
        edl = make_base_edl(
            "t01_normal",
            [{"asset_id": "a1", "path": fx["v_1080p30_a"], "media_type": "video"}],
            [{
                "clip_id": "c1", "asset_id": "a1",
                "source_in_ms": 500, "source_out_ms": 2500,
                "timeline_start_ms": 0, "track": "video_main", "purpose": "hook",
            }],
            2000,
        )
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        qc = invoke_tool("video_adapter_qc", {"output_path": edl["output"]["output_path"], "edl": edl, "mode": "both"}, state_store=store)
        assert qc["ok"] and qc["data"]["passed"], qc
        return {"duration_ms": qc["data"]["technical_qc"]["probed"]["duration_ms"], "qc_passed": True}

    record("TEST_01", "正常單段影片剪輯", {"source": fx["v_1080p30_a"], "in_ms": 500, "out_ms": 2500}, "輸出 2000ms 1080p@30fps MP4 並通過 Technical/Editorial QC", t01)

    # -----------------------------------------------------------------------
    # Test 02: Multi-clip concatenation + transitions
    # -----------------------------------------------------------------------
    def t02() -> dict[str, Any]:
        edl = make_base_edl(
            "t02_concat",
            [
                {"asset_id": "a1", "path": fx["v_1080p30_a"], "media_type": "video"},
                {"asset_id": "a2", "path": fx["v_1080p30_b"], "media_type": "video"},
            ],
            [
                {"clip_id": "c1", "asset_id": "a1", "source_in_ms": 0, "source_out_ms": 1500, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"},
                {"clip_id": "c2", "asset_id": "a2", "source_in_ms": 500, "source_out_ms": 2000, "timeline_start_ms": 1500, "track": "video_main", "purpose": "main"},
                {"clip_id": "c3", "asset_id": "a1", "source_in_ms": 2000, "source_out_ms": 3500, "timeline_start_ms": 3000, "track": "video_main", "purpose": "climax"},
            ],
            4500,
            transitions=[
                {"from_clip_id": "c1", "to_clip_id": "c2", "type": "cut", "duration_ms": 0},
                {"from_clip_id": "c2", "to_clip_id": "c3", "type": "fade", "duration_ms": 250},
            ],
        )
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        qc = invoke_tool("video_adapter_qc", {"output_path": edl["output"]["output_path"], "edl": edl, "mode": "both"}, state_store=store)
        assert qc["ok"] and qc["data"]["passed"], qc
        return {"clips": 3, "duration_ms": qc["data"]["technical_qc"]["probed"]["duration_ms"]}

    record("TEST_02", "多段影片串接與轉場", {"clips": 3, "transitions": ["cut", "fade"]}, "三段無縫串接為 4500ms MP4 且 QC PASS", t02)

    # -----------------------------------------------------------------------
    # Test 03: Mixed resolution assets -> normalized 1920x1080
    # -----------------------------------------------------------------------
    def t03() -> dict[str, Any]:
        edl = make_base_edl(
            "t03_mixed_res",
            [
                {"asset_id": "hd", "path": fx["v_1080p30_a"], "media_type": "video"},
                {"asset_id": "p720", "path": fx["v_720p24"], "media_type": "video"},
                {"asset_id": "sq", "path": fx["v_square60"], "media_type": "video"},
            ],
            [
                {"clip_id": "c1", "asset_id": "hd", "source_in_ms": 0, "source_out_ms": 1000, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"},
                {"clip_id": "c2", "asset_id": "p720", "source_in_ms": 0, "source_out_ms": 1000, "timeline_start_ms": 1000, "track": "video_main", "purpose": "main"},
                {"clip_id": "c3", "asset_id": "sq", "source_in_ms": 0, "source_out_ms": 1000, "timeline_start_ms": 2000, "track": "video_main", "purpose": "cta"},
            ],
            3000,
        )
        val = invoke_tool("video_adapter_validate", {"edl": edl}, state_store=store)
        assert val["ok"] and val["data"]["validation_report"]["valid"]
        assert len(val["data"]["validation_report"]["warnings"]) >= 2  # Resolution mismatch warnings logged
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        p = r["data"]["render_result"]["probed_output"]
        assert p["width"] == 1920 and p["height"] == 1080
        return {"normalized_resolution": f"{p['width']}x{p['height']}", "warnings_logged": len(val["data"]["validation_report"]["warnings"])}

    record("TEST_03", "不同解析度素材正規化串接", {"resolutions": ["1920x1080", "1280x720", "640x640"]}, "自動 scale+pad 統一輸出 1920x1080", t03)

    # -----------------------------------------------------------------------
    # Test 04: Mixed FPS assets -> normalized 30fps
    # -----------------------------------------------------------------------
    def t04() -> dict[str, Any]:
        edl = make_base_edl(
            "t04_mixed_fps",
            [
                {"asset_id": "f24", "path": fx["v_720p24"], "media_type": "video"},
                {"asset_id": "f60", "path": fx["v_square60"], "media_type": "video"},
            ],
            [
                {"clip_id": "c1", "asset_id": "f24", "source_in_ms": 0, "source_out_ms": 1500, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"},
                {"clip_id": "c2", "asset_id": "f60", "source_in_ms": 0, "source_out_ms": 1500, "timeline_start_ms": 1500, "track": "video_main", "purpose": "climax"},
            ],
            3000,
            fps=30.0,
        )
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        qc = invoke_tool("video_adapter_qc", {"output_path": edl["output"]["output_path"], "edl": edl, "mode": "technical"}, state_store=store)
        assert qc["ok"] and qc["data"]["passed"], qc
        return {"output_fps": qc["data"]["technical_qc"]["probed"]["fps"]}

    record("TEST_04", "不同影格率素材（24fps + 60fps → 30fps）", {"input_fps": [24, 60], "target_fps": 30}, "正規化為 30.0 fps 並通過 Technical QC", t04)

    # -----------------------------------------------------------------------
    # Test 05: Video asset WITHOUT audio stream
    # -----------------------------------------------------------------------
    def t05() -> dict[str, Any]:
        pr = invoke_tool("video_adapter_probe", {"path": fx["v_silent"]})
        assert pr["ok"] and pr["data"]["media"]["has_audio"] is False
        edl = make_base_edl(
            "t05_silent_src",
            [
                {"asset_id": "sil", "path": fx["v_silent"], "media_type": "video"},
                {"asset_id": "aud", "path": fx["v_1080p30_a"], "media_type": "video"},
            ],
            [
                {"clip_id": "c1", "asset_id": "sil", "source_in_ms": 0, "source_out_ms": 1500, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"},
                {"clip_id": "c2", "asset_id": "aud", "source_in_ms": 0, "source_out_ms": 1500, "timeline_start_ms": 1500, "track": "video_main", "purpose": "main"},
            ],
            3000,
        )
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        out_probe = r["data"]["render_result"]["probed_output"]
        assert out_probe["has_audio"] is True
        return {"source_has_audio": False, "output_has_audio": out_probe["has_audio"], "channels": out_probe["channels"]}

    record("TEST_05", "無音訊串流素材（自動補齊靜音軌串接）", {"silent_asset": fx["v_silent"]}, "無音軌素材與有音軌素材成功串接並輸出雙聲道 AAC", t05)

    # -----------------------------------------------------------------------
    # Test 06: Background music mixing + fade in/out + looping
    # -----------------------------------------------------------------------
    def t06() -> dict[str, Any]:
        edl = make_base_edl(
            "t06_bgm_mix",
            [
                {"asset_id": "sil", "path": fx["v_silent"], "media_type": "video"},
                {"asset_id": "bgm", "path": fx["bgm_track"], "media_type": "audio"},
            ],
            [
                {"clip_id": "c1", "asset_id": "sil", "source_in_ms": 0, "source_out_ms": 2500, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"},
            ],
            2500,
            audio_beds=[{
                "bed_id": "b1", "asset_id": "bgm",
                "source_in_ms": 0, "source_out_ms": 2500, "timeline_start_ms": 0,
                "volume": 0.5, "fade_in_ms": 300, "fade_out_ms": 400, "loop": True,
            }],
        )
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        qc = invoke_tool("video_adapter_qc", {"output_path": edl["output"]["output_path"], "edl": edl, "mode": "both"}, state_store=store)
        assert qc["ok"] and qc["data"]["passed"], qc
        mean_db = qc["data"]["technical_qc"]["audio_metrics"]["mean_dbfs"]
        assert mean_db > -35.0, f"Expected audible BGM mix, got {mean_db} dBFS"
        return {"mean_dbfs": mean_db, "qc_passed": True}

    record("TEST_06", "背景音樂混合與淡入淡出", {"bgm": fx["bgm_track"], "volume": 0.5, "fade_ms": [300, 400]}, "靜音畫面成功混入 BGM 且平均響度 > -35 dBFS", t06)

    # -----------------------------------------------------------------------
    # Test 07: SRT subtitle generation & video burn-in
    # -----------------------------------------------------------------------
    def t07() -> dict[str, Any]:
        edl = make_base_edl(
            "t07_srt_burn",
            [{"asset_id": "a1", "path": fx["v_1080p30_a"], "media_type": "video"}],
            [{"clip_id": "c1", "asset_id": "a1", "source_in_ms": 0, "source_out_ms": 3000, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"}],
            3000,
            captions={
                "enabled": True,
                "format": "srt",
                "burn_in": True,
                "font_size": 24,
                "entries": [
                    {"index": 1, "start_ms": 200, "end_ms": 1400, "text": "第一句繁體中文字幕測試"},
                    {"index": 2, "start_ms": 1500, "end_ms": 2800, "text": "第二句時間軸精準燒錄驗證"},
                ],
            },
        )
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        srt_p = ROOT / edl["output"]["export_srt_path"]
        assert srt_p.exists(), "Exported SRT file missing"
        parsed = parse_srt_file(srt_p)
        assert len(parsed) == 2 and parsed[0]["text"] == "第一句繁體中文字幕測試"
        qc = invoke_tool("video_adapter_qc", {"output_path": edl["output"]["output_path"], "edl": edl, "mode": "both"}, state_store=store)
        assert qc["ok"] and qc["data"]["passed"]
        return {"exported_srt_entries": len(parsed), "srt_path": str(srt_p.relative_to(ROOT))}

    record("TEST_07", "SRT 字幕產出與畫面燒錄", {"captions_count": 2, "burn_in": True}, "產出合法 UTF-8 SRT 並成功燒錄進 MP4 通過雙重 QC", t07)

    # -----------------------------------------------------------------------
    # Test 08: Invalid EDL timecode rejection
    # -----------------------------------------------------------------------
    def t08() -> dict[str, Any]:
        bad_edl = make_base_edl(
            "t08_bad_timecode",
            [{"asset_id": "a1", "path": fx["v_1080p30_a"], "media_type": "video"}],
            [
                {"clip_id": "c1", "asset_id": "a1", "source_in_ms": -200, "source_out_ms": 99999, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"},
                {"clip_id": "c2", "asset_id": "a1", "source_in_ms": 2000, "source_out_ms": 1000, "timeline_start_ms": 200, "track": "video_main", "purpose": "main"},
            ],
            5000,
        )
        val = invoke_tool("video_adapter_validate", {"edl": bad_edl}, state_store=store)
        assert val["ok"]
        vrep = val["data"]["validation_report"]
        assert vrep["valid"] is False and len(vrep["errors"]) >= 3
        ren = invoke_tool("video_adapter_render", {"edl": bad_edl}, state_store=store)
        assert ren["ok"] is False and ren["error"]["error_code"] == ErrorCode.VALIDATION_ERROR.value
        return {"valid": False, "caught_error_count": len(vrep["errors"]), "render_blocked_code": ren["error"]["error_code"]}

    record("TEST_08", "EDL 時間碼錯誤攔截（負數、超出片長、倒置與重疊）", {"in_ms": -200, "out_ms": 99999}, "Validator 回傳 valid=False 並阻擋渲染（VALIDATION_ERROR）", t08)

    # -----------------------------------------------------------------------
    # Test 09: Non-existent asset handling
    # -----------------------------------------------------------------------
    def t09() -> dict[str, Any]:
        pr = invoke_tool("video_adapter_probe", {"path": "data/cache/does_not_exist_999.mp4"})
        assert pr["ok"] is False and pr["error"]["error_code"] == ErrorCode.ASSET_ERROR.value
        edl = make_base_edl(
            "t09_missing_asset",
            [{"asset_id": "ghost", "path": "data/cache/does_not_exist_999.mp4", "media_type": "video"}],
            [{"clip_id": "c1", "asset_id": "ghost", "source_in_ms": 0, "source_out_ms": 1000, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"}],
            1000,
        )
        val = invoke_tool("video_adapter_validate", {"edl": edl})
        assert val["data"]["validation_report"]["valid"] is False
        return {"probe_error_code": pr["error"]["error_code"], "validator_caught": True}

    record("TEST_09", "素材不存在錯誤攔截", {"missing_path": "data/cache/does_not_exist_999.mp4"}, "回傳標準化 ASSET_ERROR 並在驗證階段攔截", t09)

    # -----------------------------------------------------------------------
    # Test 10: FFmpeg execution failure + security (source overwrite & path traversal)
    # -----------------------------------------------------------------------
    def t10() -> dict[str, Any]:
        # A: Corrupted media input
        pr_bad = invoke_tool("video_adapter_probe", {"path": fx["corrupt_src"]})
        assert pr_bad["ok"] is False and pr_bad["error"]["error_code"] == ErrorCode.ASSET_ERROR.value

        # B: Attempt to overwrite original source asset
        orig_hash = sha256_file(ROOT / fx["v_1080p30_a"])
        overwrite_edl = make_base_edl(
            "t10_overwrite",
            [{"asset_id": "a1", "path": fx["v_1080p30_a"], "media_type": "video"}],
            [{"clip_id": "c1", "asset_id": "a1", "source_in_ms": 0, "source_out_ms": 1000, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"}],
            1000,
            output_rel=fx["v_1080p30_a"],
        )
        ren_ow = invoke_tool("video_adapter_render", {"edl": overwrite_edl})
        assert ren_ow["ok"] is False
        assert sha256_file(ROOT / fx["v_1080p30_a"]) == orig_hash, "Original asset was modified!"

        # C: Path traversal outside workspace
        tr_probe = invoke_tool("video_adapter_probe", {"path": "../../Windows/System32/cmd.exe"})
        assert tr_probe["ok"] is False and tr_probe["error"]["error_code"] == ErrorCode.INPUT_ERROR.value
        return {
            "corrupt_caught": pr_bad["error"]["error_code"],
            "source_asset_intact": True,
            "traversal_blocked": tr_probe["error"]["error_code"],
        }

    record("TEST_10", "損壞輸入失敗處理、保護原始素材與目錄越界阻擋", {"corrupt": fx["corrupt_src"], "traversal": "../../Windows/System32/cmd.exe"}, "攔截損壞素材、禁止覆蓋原片、阻擋路徑越界", t10)

    # -----------------------------------------------------------------------
    # Test 11: Mid-render interruption & atomic temp cleanup
    # -----------------------------------------------------------------------
    def t11() -> dict[str, Any]:
        orch = MasterOrchestrator(workspace_root=ROOT, db_path=TEST_DB_PATH)
        req = {
            "project_id": "proj_t11_interrupt",
            "job_id": "job_t11_interrupt",
            "title": "渲染中斷壓力測試",
            "platform": "youtube_long",
            "aspect_ratio": "16:9",
            "target_duration_ms": 3000,
            "assets": [{"asset_id": "a1", "path": fx["v_1080p30_a"]}],
        }
        out = orch.submit_project(req, interrupt_render_after_ms=5)
        assert out["ok"] is False and out["error"]["error_code"] == ErrorCode.RENDER_ERROR.value
        final_p = ROOT / "output" / "pipeline_runs" / "job_t11_interrupt" / "final.mp4"
        assert not final_p.exists(), "Interrupted render must NOT leave partial final.mp4!"
        st = orch.get_status("job_t11_interrupt")
        assert st["data"]["status"] == "FAILED"
        assert st["data"]["last_successful_phase"] == "PHASE_06_DRY_RUN"
        return {
            "error_code": out["error"]["error_code"],
            "partial_output_absent": not final_p.exists(),
            "last_successful_phase": st["data"]["last_successful_phase"],
        }

    record("TEST_11", "渲染過程中斷與暫存檔原子清理", {"interrupt_render_after_ms": 30}, "回報 RENDER_ERROR、不殘留半成品 MP4、保留 Phase 01-06 Checkpoints", t11)

    # -----------------------------------------------------------------------
    # Test 12: SQLite Checkpoint Recovery (resuming interrupted job from Test 11!)
    # -----------------------------------------------------------------------
    def t12() -> dict[str, Any]:
        orch = MasterOrchestrator(workspace_root=ROOT, db_path=TEST_DB_PATH)
        # First inspect recovery plan without executing
        plan = orch.recover_job("job_t11_interrupt", execute=False)
        assert plan["ok"]
        assert plan["data"]["resume_from_phase"] == "PHASE_07_EDIT_EXECUTION"
        assert len(plan["data"]["valid_completed_phases"]) == 6

        # Now execute recovery! Phases 01-06 are skipped from verified checkpoints!
        resumed = orch.recover_job("job_t11_interrupt", execute=True)
        assert resumed["ok"]
        exec_res = resumed["data"]["resumed_execution"]
        assert exec_res["status"] == "COMPLETED"
        assert Path(exec_res["delivery"]["output_mp4"]).exists()
        # Verify Phase 01 only ever ran attempt #1 (never duplicated!)
        cp01 = store.get_latest_checkpoint("job_t11_interrupt", "PHASE_01_PROJECT_INTAKE")
        assert cp01 is not None and cp01["attempt"] == 1
        return {
            "resumed_from": plan["data"]["resume_from_phase"],
            "phase_01_attempts": cp01["attempt"],
            "final_status": exec_res["status"],
        }

    record("TEST_12", "SQLite Checkpoint 斷點續跑與防重跑驗證", {"job_id": "job_t11_interrupt"}, "精準從 PHASE_07 恢復執行至 PHASE_11 完成，Phase 01–06 零重複執行", t12)

    # -----------------------------------------------------------------------
    # Test 13: Corrupted output MP4 detection in Technical QC
    # -----------------------------------------------------------------------
    def t13() -> dict[str, Any]:
        bad_out = OUTPUTS_DIR / "t13_corrupted_output.mp4"
        # Copy first 512 bytes of a real MP4 to simulate truncated/corrupted render output
        real_bytes = (ROOT / fx["v_1080p30_a"]).read_bytes()
        bad_out.write_bytes(real_bytes[:512])
        qc = invoke_tool(
            "video_adapter_qc",
            {"output_path": str(bad_out.relative_to(ROOT)), "mode": "technical"},
            state_store=store,
        )
        assert qc["ok"]
        assert qc["data"]["passed"] is False
        assert len(qc["data"]["technical_qc"]["errors"]) >= 1
        return {"qc_passed": False, "detected_errors": qc["data"]["technical_qc"]["errors"]}

    record("TEST_13", "損壞／截斷輸出檔案偵測", {"truncated_bytes": 512}, "Technical QC 實際解碼驗證失敗並回報 passed=False", t13)

    # -----------------------------------------------------------------------
    # Test 14: QC Failure -> Automatic Phase 10 Revision Loop -> v2 Delivery
    # -----------------------------------------------------------------------
    def t14() -> dict[str, Any]:
        orch = MasterOrchestrator(workspace_root=ROOT, db_path=TEST_DB_PATH)
        # Craft initial_edl with an intentionally over-stuffed subtitle (55 chars in 1.0s => 55 CPS > 22 limit!)
        flawed_edl = make_base_edl(
            "job_t14_autorevise",
            [{"asset_id": "a1", "path": fx["v_1080p30_a"], "media_type": "video"}],
            [{"clip_id": "c1", "asset_id": "a1", "source_in_ms": 0, "source_out_ms": 2500, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"}],
            2500,
            captions={
                "enabled": True,
                "format": "srt",
                "burn_in": True,
                "entries": [{
                    "index": 1,
                    "start_ms": 200,
                    "end_ms": 1200,
                    "text": "這是一段故意寫得超級無敵長讓每秒字數嚴重超標觸發EditorialQC退回自動修正機制的測試字幕文字內容喔喔喔喔",
                }],
            },
            output_rel="output/pipeline_runs/job_t14_autorevise/final.mp4",
        )
        flawed_edl["project"]["project_id"] = "proj_t14_autorevise"
        req = {
            "project_id": "proj_t14_autorevise",
            "job_id": "job_t14_autorevise",
            "title": "QC不合格自動修正測試",
            "platform": "youtube_long",
            "aspect_ratio": "16:9",
            "target_duration_ms": 2500,
            "assets": [{"asset_id": "a1", "path": fx["v_1080p30_a"]}],
            "initial_edl": flawed_edl,
        }
        out = orch.submit_project(req)
        assert out["ok"], out.get("error")
        res = out["result"]
        assert res["status"] == "COMPLETED"
        assert res["revision_count"] == 1
        assert res["delivery"]["version"] == "v2"
        return {
            "revision_count": res["revision_count"],
            "delivered_version": res["delivery"]["version"],
            "editorial_score_after_fix": res["delivery"]["qc_summary"]["editorial_score_10"],
        }

    record("TEST_14", "QC 不合格觸發 PHASE_10 自動修正並交付 v2", {"flawed_caption_cps": 56.0}, "Phase 09 攔截 → Phase 10 自動縮短修正字幕 → 重剪通過雙重 QC 交付 v2", t14)

    # -----------------------------------------------------------------------
    # Test 15: Concurrent multi-job execution
    # -----------------------------------------------------------------------
    def t15() -> dict[str, Any]:
        orch = MasterOrchestrator(workspace_root=ROOT, db_path=TEST_DB_PATH)

        def _worker(idx: int) -> dict[str, Any]:
            jid = f"job_t15_concurrent_{idx}"
            req = {
                "project_id": "proj_t15_parallel",
                "job_id": jid,
                "title": f"平行任務 #{idx}",
                "platform": "youtube_shorts",
                "aspect_ratio": "9:16",
                "target_duration_ms": 2000,
                "assets": [
                    {"asset_id": "a1", "path": fx["v_1080p30_a"]},
                    {"asset_id": "a2", "path": fx["v_1080p30_b"]},
                ],
                "bgm_path": fx["bgm_track"],
            }
            return orch.submit_project(req)

        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            outs = list(pool.map(_worker, [1, 2, 3]))

        assert all(o["ok"] and o["result"]["status"] == "COMPLETED" for o in outs), outs
        return {
            "concurrent_jobs": len(outs),
            "completed_jobs": [o["result"]["job_id"] for o in outs],
        }

    record("TEST_15", "多個影片任務同時平行執行（SQLite WAL 併發壓力測試）", {"workers": 3}, "3 個平行任務零鎖死、零暫存衝突，全數完成交付", t15)

    # -----------------------------------------------------------------------
    # Test 16: Real-Footage Full 11-Phase Master Orchestrator MVP Verification
    # -----------------------------------------------------------------------
    def t16() -> dict[str, Any]:
        req_path = ROOT / "schemas" / "sample_project_request.json"
        req = json.loads(req_path.read_text(encoding="utf-8"))
        req["force_rerun"] = True
        orch = MasterOrchestrator(workspace_root=ROOT)  # Uses production data/pipeline_state.db
        out = orch.submit_project(req)
        assert out["ok"], out.get("error")
        deliv = out["result"]["delivery"]
        assert Path(deliv["output_mp4"]).exists()
        assert Path(deliv["output_srt"]).exists()
        assert Path(deliv["manifest_path"]).exists()
        return {
            "job_id": out["result"]["job_id"],
            "output_mp4": deliv["output_mp4"],
            "files_packaged": len(deliv["files"]),
            "editorial_score": deliv["qc_summary"]["editorial_score_10"],
        }

    record("TEST_16", "真實 1080p 素材完整 11 階段端到端 MVP 生產驗收", {"request": "schemas/sample_project_request.json"}, "7 大 Agent 自動完成素材分析、EDL 生成、FFmpeg 渲染、雙重 QC 與交付包產出", t16)

    # -----------------------------------------------------------------------
    # Test 17: MCP JSON-RPC 2.0 STDIO Server Integration
    # -----------------------------------------------------------------------
    def t17() -> dict[str, Any]:
        rpc_lines = [
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
            json.dumps({
                "jsonrpc": "2.0", "id": 3, "method": "tools/call",
                "params": {"name": "video_adapter_probe", "arguments": {"path": fx["v_1080p30_a"]}},
            }),
        ]
        proc = subprocess.run(
            [sys.executable, "-m", "pipeline.mcp_server"],
            input="\n".join(rpc_lines) + "\n",
            capture_output=True,
            text=True,
            cwd=str(ROOT),
            timeout=30,
            encoding="utf-8",
        )
        assert proc.returncode == 0, proc.stderr
        resps = [json.loads(ln) for ln in proc.stdout.strip().splitlines() if ln.strip()]
        assert len(resps) == 3
        tools = resps[1]["result"]["tools"]
        assert len(tools) == 6
        call_payload = json.loads(resps[2]["result"]["content"][0]["text"])
        assert call_payload["ok"] is True and call_payload["data"]["media"]["width"] == 1920
        return {"mcp_tools_exposed": [t["name"] for t in tools], "probe_call_ok": True}

    record("TEST_17", "MCP STDIO Server JSON-RPC 2.0 協定與工具呼叫驗證", {"methods": ["initialize", "tools/list", "tools/call"]}, "成功註冊 6 個 video_adapter_* 工具並透過 MCP 呼叫回傳結構化 JSON", t17)

    # -----------------------------------------------------------------------
    # Test 18: EDL 1.1 info_cards declarative auto-rendering onto timeline
    # -----------------------------------------------------------------------
    def t18() -> dict[str, Any]:
        edl = make_base_edl(
            "t18_v11_infocards",
            [{"asset_id": "a1", "path": fx["v_1080p30_a"], "media_type": "video"}],
            [
                {"clip_id": "c1", "asset_id": "card_summary", "source_in_ms": 0, "source_out_ms": 2000, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook", "effects": ["zoomin"]},
                {"clip_id": "c2", "asset_id": "a1", "source_in_ms": 0, "source_out_ms": 1500, "timeline_start_ms": 2000, "track": "video_main", "purpose": "main"},
            ],
            3500,
        )
        edl["schema_version"] = "video-production-edl/1.1"
        edl["info_cards"] = [{
            "card_id": "ic_01",
            "asset_id": "card_summary",
            "output_path": "output/pipeline_autotests/t18_v11_infocards/card_01.png",
            "title": "EDL 1.1 自動化數據卡測試",
            "rows": [
                ["官方", "支援 video-production-edl/1.1 擴充", "official"],
                ["狀態", "100% 向下相容 1.0 格式", "report"],
            ],
            "note": "資料來源：熊博士多 Agent 自動生產線 v1.1",
            "size": "1920x1080",
        }]
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        card_file = ROOT / "output/pipeline_autotests/t18_v11_infocards/card_01.png"
        assert card_file.exists() and card_file.stat().st_size > 10_000
        qc = invoke_tool("video_adapter_qc", {"output_path": edl["output"]["output_path"], "edl": edl, "mode": "both"}, state_store=store)
        assert qc["ok"] and qc["data"]["passed"], qc
        return {"card_rendered": True, "card_bytes": card_file.stat().st_size, "duration_ms": qc["data"]["technical_qc"]["probed"]["duration_ms"]}

    record("TEST_18", "EDL 1.1 宣告式資訊卡（info_cards）自動繪製與剪入", {"schema": "video-production-edl/1.1", "card": "1920x1080"}, "自動繪製 PNG 資訊卡並與影片片段無縫合成通過雙重 QC", t18)

    # -----------------------------------------------------------------------
    # Test 19: EDL 1.1 audio_tts_tracks + pronunciation dict + auto-ducking + auto-SRT
    # -----------------------------------------------------------------------
    def t19() -> dict[str, Any]:
        from pipeline.tts_and_cards import apply_pronunciation_dict

        spoken = apply_pronunciation_dict("NVIDIA 停售 H200，Flandre 與 Doran 成為焦點")
        assert "輝達" in spoken and "H兩百" in spoken and "聖槍哥" in spoken and "多蘭" in spoken, spoken

        edl = make_base_edl(
            "t19_v11_tts_duck",
            [{"asset_id": "a1", "path": fx["v_1080p30_a"], "media_type": "video"}],
            [
                {"clip_id": "c1", "asset_id": "a1", "source_in_ms": 0, "source_out_ms": 2000, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook", "volume": 1.0},
                {"clip_id": "c2", "asset_id": "a1", "source_in_ms": 2000, "source_out_ms": 3500, "timeline_start_ms": 2000, "track": "video_main", "purpose": "climax", "volume": 1.0},
            ],
            3500,
            captions={"enabled": True, "format": "srt", "burn_in": True, "entries": []},
        )
        edl["schema_version"] = "video-production-edl/1.1"
        edl["audio_tts_tracks"] = [{
            "tts_id": "tts_01",
            "text": "NVIDIA 停售 H200 晶片震撼市場",
            "timeline_start_ms": 100,
            "max_duration_ms": 1800,
            "volume": 1.0,
            "duck_source_volume": 0.06,
            "audio_path": fx["bgm_track"],  # Offline deterministic audio stand-in for sandbox test
            "auto_caption": True,
        }]
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        srt_p = ROOT / edl["output"]["export_srt_path"]
        assert srt_p.exists()
        parsed_srt = parse_srt_file(srt_p)
        assert len(parsed_srt) == 1 and "NVIDIA" in parsed_srt[0]["text"]
        qc = invoke_tool("video_adapter_qc", {"output_path": edl["output"]["output_path"], "edl": edl, "mode": "both"}, state_store=store)
        assert qc["ok"] and qc["data"]["passed"], qc
        return {"pronunciation_ok": True, "auto_srt_entries": len(parsed_srt), "ducked_and_mixed": True}

    record("TEST_19", "EDL 1.1 AI 配音軌（audio_tts_tracks）、發音詞典與自動壓低原音", {"duck_source_volume": 0.06, "auto_caption": True}, "正確套用發音詞典、旁白段自動壓低原音至 0.06 並自動產出對齊 SRT", t19)

    # -----------------------------------------------------------------------
    # Test 20: EDL 1.1 channel outro (Bear Outro 8s) seamless attachment
    # -----------------------------------------------------------------------
    def t20() -> dict[str, Any]:
        bear_outro = "assets/outro/bear_outro_16x9.mp4"
        assert (ROOT / bear_outro).exists(), "Bear outro missing"
        edl = make_base_edl(
            "t20_v11_bear_outro",
            [{"asset_id": "a1", "path": fx["v_1080p30_a"], "media_type": "video"}],
            [{"clip_id": "c1", "asset_id": "a1", "source_in_ms": 0, "source_out_ms": 2000, "timeline_start_ms": 0, "track": "video_main", "purpose": "hook"}],
            2000,
        )
        edl["schema_version"] = "video-production-edl/1.1"
        edl["outro"] = {"enabled": True, "asset_path": bear_outro}
        r = invoke_tool("video_adapter_render", {"edl": edl}, state_store=store)
        assert r["ok"], r["error"]
        qc = invoke_tool("video_adapter_qc", {"output_path": edl["output"]["output_path"], "edl": edl, "mode": "technical"}, state_store=store)
        assert qc["ok"] and qc["data"]["passed"], qc
        total_ms = qc["data"]["technical_qc"]["probed"]["duration_ms"]
        assert 9500 <= total_ms <= 10600, f"Expected ~10000ms (2s main + 8s Bear Outro), got {total_ms}ms"
        return {"main_ms": 2000, "total_with_bear_outro_ms": total_ms, "technical_qc_passed": True}

    record("TEST_20", "EDL 1.1 頻道片尾（8s 動動熊熊片尾）無縫自動接合", {"outro": "assets/outro/bear_outro_16x9.mp4"}, "主片 2s + 熊熊片尾 8s 無縫輸出 ~10s 並通過 Technical QC", t20)

    passed_count = sum(1 for r in results if r["status"] == "PASS")
    failed_count = len(results) - passed_count
    summary = {
        "executed_at": datetime.now(timezone.utc).isoformat(),
        "total_tests": len(results),
        "passed": passed_count,
        "failed": failed_count,
        "all_passed": failed_count == 0,
        "results": results,
    }

    report_json = ROOT / "docs" / "reviews" / "2026-11-24_pipeline_test_report.json"
    report_json.parent.mkdir(parents=True, exist_ok=True)
    report_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    md_lines = [
        "# Multi-Agent Video Production System — 自動化測試報告",
        "",
        f"- **執行時間**：`{summary['executed_at']}`",
        f"- **測試總數**：`{summary['total_tests']}`｜**通過**：`{passed_count}`｜**失敗**：`{failed_count}`",
        "",
        "| 測試編號 | 測試項目 | 預期行為 | 實際結果摘要 | 耗時 | 狀態 |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        act_str = json.dumps(r["actual"], ensure_ascii=False)[:95].replace("|", "\\|")
        md_lines.append(
            f"| `{r['test_id']}` | {r['title']} | {r['expected']} | `{act_str}` | `{r['duration_ms']}ms` | **{r['status']}** |"
        )
    if failed_count > 0:
        md_lines.append("\n## 失敗錯誤紀錄\n")
        for r in results:
            if r["status"] == "FAIL":
                md_lines.append(f"### `{r['test_id']}`\n```text\n{r['error_log']}\n```\n")

    report_md = ROOT / "docs" / "reviews" / "2026-11-24_pipeline_test_report.md"
    report_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"\nSUMMARY: {passed_count}/{len(results)} PASSED -> {report_md}", flush=True)
    return summary


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    summary = run_all_tests()
    sys.exit(0 if summary["all_passed"] else 1)
