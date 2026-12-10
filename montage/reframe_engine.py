"""9:16 Full-Bleed Action-Zone Reframe + Speed Ramp + Impact FX (zero rgb_split, zero glow_pop)."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import imageio_ffmpeg

W, H, FPS = 1080, 1920, 30


def render_montage_segment(
    *,
    src_video: Path,
    in_sec: float,
    dur_sec: float,
    out_video: Path,
    out_audio: Path | None = None,
    speed: float = 1.0,
    crop_x_ratio: float = 0.5,
    zoom: float = 1.0,
    mode: str = "blur_bg",
    flash_hit: bool = False,
    shake: bool = False,
    hud_png: Path | None = None,
) -> dict[str, Any]:
    """Render one 9:16 1080x1920@30fps edited video clip + speed-matched raw audio WAV.
    mode='fill': full-bleed 9:16 portrait crop (best for player close-ups).
    mode='blur_bg': full uncropped 16:9 battlefield centered over live dark-blurred 9:16 ambient motion (zero black bars, zero cropped fights!).
    """
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    speed = max(0.35, min(2.0, float(speed)))
    eff_dur = dur_sec / speed
    cx = max(0.0, min(1.0, float(crop_x_ratio)))
    z = max(1.0, float(zoom))

    out_video.parent.mkdir(parents=True, exist_ok=True)
    pts_prefix = f"setpts=PTS/{speed:.4f}," if abs(speed - 1.0) > 1e-3 else ""
    flash_suffix = ",fade=t=in:st=0:d=0.14:color=white" if flash_hit else ""

    if mode == "blur_bg":
        # Background: full-bleed 9:16 live dark-blurred ambient motion (zero black bars!)
        bg_chain = (
            f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=bilinear,"
            f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2,gblur=sigma=28,"
            f"eq=brightness=-0.24:saturation=0.80:contrast=1.05"
        )
        # Foreground: preserve 16:9 aspect ratio cleanly (optional subtle zoom <=1.15 for extra punch + optional shake!)
        fg_w = int(round(W * z * (1.05 if shake else 1.0)))
        if shake:
            dx, dy = 18, 12
            fg_crop = (
                f"crop={W}:min(ih\\,{H}):"
                f"'max(0,min(iw-{W},(iw-{W})*{cx:.3f}+if(lt(t,0.38),{dx}*sin(t*62)*exp(-t*8),0)))':"
                f"'max(0,min(ih-min(ih\\,{H}),(ih-min(ih\\,{H}))/2+if(lt(t,0.38),{dy}*cos(t*53)*exp(-t*8),0)))'"
            )
        else:
            fg_crop = f"crop={W}:min(ih\\,{H}):'(iw-{W})*{cx:.3f}':'(ih-min(ih\\,{H}))/2'"
        fg_chain = (
            f"scale={fg_w}:-2:flags=lanczos,{fg_crop},"
            f"eq=contrast=1.06:saturation=1.10:brightness=0.01"
        )
        base_fc = (
            f"[0:v]{pts_prefix}fps={FPS},setsar=1,split=2[vbg_in][vfg_in];"
            f"[vbg_in]{bg_chain}[vbg];"
            f"[vfg_in]{fg_chain}[vfg];"
            f"[vbg][vfg]overlay=(W-w)/2:(H-h)/2{flash_suffix}[vcomp]"
        )
        if hud_png and hud_png.exists():
            fc = f"{base_fc};[vcomp][1:v]overlay=0:0:format=auto,format=yuv420p[vout]"
            cmd = [
                ff, "-y", "-hide_banner", "-v", "error",
                "-ss", f"{in_sec:.3f}", "-t", f"{dur_sec:.3f}", "-i", str(src_video),
                "-loop", "1", "-i", str(hud_png),
                "-filter_complex", fc, "-map", "[vout]",
                "-t", f"{eff_dur:.3f}",
                "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-an", str(out_video),
            ]
        else:
            fc = f"{base_fc};[vcomp]format=yuv420p[vout]"
            cmd = [
                ff, "-y", "-hide_banner", "-v", "error",
                "-ss", f"{in_sec:.3f}", "-t", f"{dur_sec:.3f}", "-i", str(src_video),
                "-filter_complex", fc, "-map", "[vout]",
                "-t", f"{eff_dur:.3f}",
                "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-an", str(out_video),
            ]
    else:
        # Full-bleed 9:16 portrait crop (best for player face/jersey close-ups)
        base_scale_w = int(round(W * z * (1.08 if shake else 1.0)))
        base_scale_h = int(round(H * z * (1.08 if shake else 1.0)))
        vf: list[str] = []
        if abs(speed - 1.0) > 1e-3:
            vf.append(f"setpts=PTS/{speed:.4f}")
        vf.append(f"scale={base_scale_w}:{base_scale_h}:force_original_aspect_ratio=increase:flags=lanczos")
        if shake:
            dx, dy = 26, 18
            vf.append(
                f"crop={W}:{H}:"
                f"'max(0,min(iw-{W},(iw-{W})*{cx:.3f}+if(lt(t,0.38),{dx}*sin(t*62)*exp(-t*8),0)))':"
                f"'max(0,min(ih-{H},(ih-{H})/2+if(lt(t,0.38),{dy}*cos(t*53)*exp(-t*8),0)))'"
            )
        else:
            vf.append(f"crop={W}:{H}:'(iw-{W})*{cx:.3f}':'(ih-{H})/2'")
        vf.extend(["setsar=1", f"fps={FPS}", "eq=contrast=1.06:saturation=1.10:brightness=0.01"])
        if flash_hit:
            vf.append("fade=t=in:st=0:d=0.14:color=white")
        if hud_png and hud_png.exists():
            fc = f"[0:v]{','.join(vf)}[v0];[v0][1:v]overlay=0:0:format=auto,format=yuv420p[vout]"
            cmd = [
                ff, "-y", "-hide_banner", "-v", "error",
                "-ss", f"{in_sec:.3f}", "-t", f"{dur_sec:.3f}", "-i", str(src_video),
                "-loop", "1", "-i", str(hud_png),
                "-filter_complex", fc, "-map", "[vout]",
                "-t", f"{eff_dur:.3f}",
                "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-an", str(out_video),
            ]
        else:
            vf.append("format=yuv420p")
            cmd = [
                ff, "-y", "-hide_banner", "-v", "error",
                "-ss", f"{in_sec:.3f}", "-t", f"{dur_sec:.3f}", "-i", str(src_video),
                "-vf", ",".join(vf),
                "-t", f"{eff_dur:.3f}",
                "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-an", str(out_video),
            ]
    subprocess.run(cmd, check=True)

    # Extract speed-matched raw game/caster audio if requested
    audio_out_str = None
    if out_audio is not None:
        out_audio.parent.mkdir(parents=True, exist_ok=True)
        # Chain atempo safely for speed < 0.5
        atempo_parts: list[str] = []
        rem = speed
        while rem < 0.5:
            atempo_parts.append("atempo=0.5")
            rem /= 0.5
        atempo_parts.append(f"atempo={rem:.4f}")
        af = ",".join(atempo_parts)
        acmd = [
            ff, "-y", "-hide_banner", "-v", "error",
            "-ss", f"{in_sec:.3f}", "-t", f"{dur_sec:.3f}", "-i", str(src_video),
            "-vn", "-af", af, "-t", f"{eff_dur:.3f}",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_audio),
        ]
        res = subprocess.run(acmd, capture_output=True)
        if res.returncode == 0 and out_audio.exists() and out_audio.stat().st_size > 1000:
            audio_out_str = str(out_audio)

    return {
        "video_path": str(out_video),
        "audio_path": audio_out_str,
        "eff_dur_s": round(eff_dur, 4),
    }
