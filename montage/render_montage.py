"""CLI Orchestrator for T1 No-Voiceover Montage Studio: reads a JSON montage script -> renders 9:16 beat-synced Short + QC sheet."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import imageio_ffmpeg

ROOT = Path(r"d:\Projects\lol-shorts-agent")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from montage.audio_mixer import mix_montage_audio  # noqa: E402
from montage.beat_detector import analyze_bgm_beats  # noqa: E402
from montage.hud_overlay import build_clip_hud_png  # noqa: E402
from montage.reframe_engine import render_montage_segment  # noqa: E402


def render_montage_project(script_path: Path) -> dict[str, Any]:
    spec = json.loads(script_path.read_text(encoding="utf-8"))
    proj_id = spec["project_id"]
    out_dir = ROOT / spec["output_dir"]
    work_dir = ROOT / "data/montage_runs" / proj_id
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    bgm_path = ROOT / spec["bgm"]["path"]
    bgm_info = analyze_bgm_beats(bgm_path)
    accent = tuple(spec.get("accent_rgb", [228, 30, 50]))

    seg_videos: list[Path] = []
    seg_audio_specs: list[dict[str, Any]] = []
    cur_t = 0.0

    for idx, cl in enumerate(spec["clips"]):
        src = ROOT / cl["source"]
        hud_png = None
        series_badge = cl.get("series_badge", spec.get("series_badge", ""))
        mid_sub_cta = cl.get("mid_sub_cta", "")
        if any(cl.get(k) for k in ("top_tag", "headline", "subline", "callout")) or series_badge or mid_sub_cta:
            hud_png = build_clip_hud_png(
                work_dir / f"hud_{idx:02d}.png",
                top_tag=cl.get("top_tag", ""),
                headline=cl.get("headline", ""),
                subline=cl.get("subline", ""),
                callout=cl.get("callout", ""),
                series_badge=series_badge,
                mid_sub_cta=mid_sub_cta,
                accent_rgb=accent,
            )

        seg_v = work_dir / f"seg_{idx:02d}.mp4"
        seg_a = work_dir / f"seg_{idx:02d}.wav" if float(cl.get("raw_audio_gain", 0.0)) > 0 else None
        res = render_montage_segment(
            src_video=src,
            in_sec=float(cl["in_sec"]),
            dur_sec=float(cl["dur_sec"]),
            out_video=seg_v,
            out_audio=seg_a,
            speed=float(cl.get("speed", 1.0)),
            crop_x_ratio=float(cl.get("crop_x_ratio", 0.5)),
            zoom=float(cl.get("zoom", 1.0)),
            mode=str(cl.get("mode", "blur_bg")),
            flash_hit=bool(cl.get("flash_hit", False)),
            shake=bool(cl.get("shake", False)),
            hud_png=hud_png,
        )
        eff_d = float(res["eff_dur_s"])
        seg_videos.append(seg_v)
        seg_audio_specs.append({
            "timeline_start_s": cur_t,
            "timeline_dur_s": eff_d,
            "audio_file": res["audio_path"],
            "raw_audio_gain": float(cl.get("raw_audio_gain", 0.0)),
            "bgm_duck_gain": float(cl.get("bgm_duck_gain", spec["bgm"]["gain"])),
        })
        cur_t += eff_d

    # Concat all 1080x1920@30fps video segments cleanly
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    concat_txt = work_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.name}'" for p in seg_videos), encoding="utf-8")
    vid_concat = work_dir / "video_concat.mp4"
    subprocess.run(
        [ff, "-y", "-hide_banner", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "30", "-pix_fmt", "yuv420p", "-an", str(vid_concat)],
        cwd=work_dir, check=True,
    )

    # Sample-accurate BGM + Caster/Game SFX mix
    raw_wav = mix_montage_audio(
        total_dur_s=cur_t,
        bgm_path=bgm_path,
        bgm_start_s=float(spec["bgm"].get("start_sec", 0.0)),
        bgm_gain=float(spec["bgm"].get("gain", 0.55)),
        segment_audio_specs=seg_audio_specs,
        out_wav=work_dir / "master_raw.wav",
    )

    # Final mux + broadcast -14 LUFS loudness mastering (hard ceiling <= -0.8 dBFS)
    final_mp4 = out_dir / "short.mp4"
    subprocess.run(
        [ff, "-y", "-hide_banner", "-v", "error", "-i", str(vid_concat), "-i", str(raw_wav),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-af", "loudnorm=I=-13.5:TP=-2.0:LRA=7,alimiter=limit=0.85,volume=-0.5dB",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
         "-shortest", "-movflags", "+faststart", str(final_mp4)],
        check=True,
    )

    # Generate 4x2 QC Contact Sheet + Cover Preview + QA MP3
    qc_sheet = work_dir / "qc_contact_sheet.jpg"
    step = max(1.0, cur_t / 8.0)
    subprocess.run(
        [ff, "-y", "-hide_banner", "-v", "error", "-i", str(final_mp4),
         "-vf", f"fps=1/{step:.2f},scale=360:-1,tile=4x2", "-frames:v", "1", "-update", "1", str(qc_sheet)],
        check=True,
    )
    preview_jpg = out_dir / "preview.jpg"
    preview_t = float(spec.get("preview_sec", 1.2))
    subprocess.run(
        [ff, "-y", "-hide_banner", "-v", "error", "-ss", f"{preview_t:.2f}", "-i", str(final_mp4),
         "-frames:v", "1", "-q:v", "2", str(preview_jpg)],
        check=True,
    )
    qa_mp3 = work_dir / "qa_audio.mp3"
    subprocess.run(
        [ff, "-y", "-hide_banner", "-v", "error", "-i", str(final_mp4), "-vn", "-q:a", "3", str(qa_mp3)],
        check=True,
    )

    # Measure loudness
    vol_r = subprocess.run([ff, "-i", str(final_mp4), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    vol_lines = [l.strip() for l in vol_r.stderr.splitlines() if "mean_volume" in l or "max_volume" in l]

    summary = {
        "ok": True,
        "project_id": proj_id,
        "duration_sec": round(cur_t, 2),
        "segments": len(seg_videos),
        "output_mp4": str(final_mp4),
        "preview_jpg": str(preview_jpg),
        "qc_contact_sheet": str(qc_sheet),
        "qa_mp3": str(qa_mp3),
        "bgm_analysis": bgm_info,
        "loudness": vol_lines,
    }
    (work_dir / "render_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("script", type=Path)
    args = ap.parse_args()
    render_montage_project(args.script)
