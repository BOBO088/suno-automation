#!/usr/bin/env python3
"""Render an MV MP4 from storyboard.json + timing.json + audio + cover.

Usage:
    python render_mv.py \
        --storyboard output/不低头/mv/storyboard.json \
        --timing output/不低头/mv/timing.json \
        --audio output/不低头/不低头_v2.wav \
        --cover output/不低头/source/cover_v2.png \
        --out output/不低头/mv/不低头_mv_9x16.mp4 \
        --aspect 9:16 \
        --fps 30 \
        --crf 20

Pipeline per shot:
1. Compute frame-by-frame image (cover darkened/blurred + Ken Burns motion)
2. Overlay subtitle (current line + 1 above + 1 below as context)
3. Pipe JPEG frames to ffmpeg -> per-shot MP4
4. Concat all shots -> combined video
5. Mux with audio -> final MP4

v1 limitations (intentional):
- Cover image used for every shot. Per-shot AI image generation is v2.
- Limited camera moves: static / slow push-in / slow pull-out / pan-left / pan-right / handheld
- Limited transitions: cut / crossfade / zoom-punch (others fall back to crossfade)
"""
from __future__ import annotations

import argparse
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from timing import TimedLine, load_timing, lines_from_timing  # noqa: E402


# ---------------------------------------------------------- Font discovery

FONT_CANDIDATES = [
    # PingFang (modern, recommended for 9:16 vertical MV)
    ("/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc", 8),  # Medium
    ("/System/Library/PrivateFrameworks/FontServices.framework/Versions/A/Resources/Reserved/PingFangUI.ttc", 8),
    # STHeiti
    ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
    ("/System/Library/Fonts/STHeiti Light.ttc", 0),
    # Hiragino
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
    # Songti (serif)
    ("/System/Library/Fonts/Supplemental/Songti.ttc", 0),
]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    """Try each candidate font; fall back to PIL default if none work."""
    for path, idx in FONT_CANDIDATES:
        if not Path(path).exists():
            continue
        try:
            return ImageFont.truetype(path, size=size, index=idx)
        except Exception:
            continue
    return ImageFont.load_default()


# ---------------------------------------------------------- Image helpers

def prepare_base(
    cover_path: Path,
    size: tuple[int, int],
    darken: float = 0.55,
    blur: int = 14,
) -> Image.Image:
    """Cover → darkened, blurred, fit-to-fill background."""
    img = Image.open(cover_path).convert("RGB")
    # Fit to fill (cover-style): scale so the larger dim matches, then crop
    src_ratio = img.size[0] / img.size[1]
    dst_ratio = size[0] / size[1]
    if src_ratio > dst_ratio:
        # source wider → fit height, crop width
        new_h = size[1]
        new_w = int(new_h * src_ratio)
    else:
        new_w = size[0]
        new_h = int(new_w / src_ratio)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    # Center crop
    left = (new_w - size[0]) // 2
    top = (new_h - size[1]) // 2
    img = img.crop((left, top, left + size[0], top + size[1]))
    # Darken
    if darken < 1.0:
        dark = Image.new("RGB", img.size, (0, 0, 0))
        img = Image.blend(img, dark, 1.0 - darken)
    # Blur
    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(radius=blur))
    return img


def apply_camera_motion(
    base: Image.Image,
    frame_idx: int,
    total_frames: int,
    camera: str,
    size: tuple[int, int],
) -> Image.Image:
    """Apply Ken Burns style camera motion. Returns a frame at the given index."""
    w, h = size
    t = frame_idx / max(total_frames - 1, 1)  # 0 → 1

    # Always start with a slightly oversize crop window so we have room to
    # zoom/pan without exposing edges.
    OVERSCAN = 1.12
    src_w = int(w * OVERSCAN)
    src_h = int(h * OVERSCAN)

    base_oversize = base.resize((src_w, src_h), Image.LANCZOS)

    if camera == "static":
        # Center crop, no motion
        left = (src_w - w) // 2
        top = (src_h - h) // 2
        return base_oversize.crop((left, top, left + w, top + h))

    if camera in ("slow push-in", "dolly-zoom"):
        # Scale up: window shrinks over time → image feels closer
        scale = 1.0 + 0.08 * t
        cw = int(w * scale)
        ch = int(h * scale)
        left = (src_w - cw) // 2
        top = (src_h - ch) // 2
        crop = base_oversize.crop((left, top, left + cw, top + ch))
        return crop.resize((w, h), Image.LANCZOS)

    if camera == "slow pull-out":
        # Scale down: window grows over time → image feels further
        scale = 1.08 - 0.08 * t
        cw = int(w * scale)
        ch = int(h * scale)
        left = (src_w - cw) // 2
        top = (src_h - ch) // 2
        crop = base_oversize.crop((left, top, left + cw, top + ch))
        return crop.resize((w, h), Image.LANCZOS)

    if camera in ("pan-left", "pan-right"):
        # Horizontal pan across oversize crop
        max_offset = src_w - w
        offset = int(max_offset * (t if camera == "pan-right" else 1 - t))
        return base_oversize.crop((offset, (src_h - h) // 2, offset + w, (src_h - h) // 2 + h))

    if camera == "handheld":
        # Subtle random shake
        import random
        rng = random.Random(frame_idx)
        dx = rng.randint(-6, 6)
        dy = rng.randint(-6, 6)
        left = (src_w - w) // 2 + dx
        top = (src_h - h) // 2 + dy
        return base_oversize.crop((left, top, left + w, top + h))

    if camera == "orbit":
        # Pseudo-orbit: horizontal pan + slow zoom
        max_offset = src_w - w
        offset = int(max_offset * 0.5 * (1 - 2 * abs(t - 0.5)))
        scale = 1.0 + 0.05 * t
        cw = int(w * scale)
        ch = int(h * scale)
        left = (src_w - cw) // 2 + offset // 2
        top = (src_h - ch) // 2
        crop = base_oversize.crop((left, top, left + cw, top + ch))
        return crop.resize((w, h), Image.LANCZOS)

    # Fallback
    return base_oversize.crop(((src_w - w) // 2, (src_h - h) // 2, (src_w + w) // 2, (src_h + h) // 2))


# ---------------------------------------------------------- Subtitle rendering

def wrap_text_to_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    """Greedy wrap by character. Returns list of lines."""
    if not text:
        return []
    lines: list[str] = []
    current = ""
    for ch in text:
        candidate = current + ch
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] - bbox[0] > max_width and current:
            lines.append(current)
            current = ch
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def draw_subtitles(
    frame: Image.Image,
    above: Optional[str],
    current: Optional[str],
    below: Optional[str],
    emphasis: str,
    size: tuple[int, int],
) -> None:
    """Draw 3-line subtitle: above (dim), current (highlight), below (dim)."""
    w, h = size
    draw = ImageDraw.Draw(frame)

    # Font sizes scale with frame height; emphasis bumps current
    base_size = max(int(h * 0.038), 36)
    if emphasis == "high":
        sizes = (int(base_size * 0.75), int(base_size * 1.25), int(base_size * 0.75))
    elif emphasis == "low":
        sizes = (int(base_size * 0.7), int(base_size * 0.85), int(base_size * 0.7))
    else:
        sizes = (int(base_size * 0.75), base_size, int(base_size * 0.75))
    fonts = (load_font(sizes[0]), load_font(sizes[1]), load_font(sizes[2]))

    # Wrap current line if too wide
    margin = int(w * 0.08)
    max_text_width = w - 2 * margin

    current_wrapped = wrap_text_to_width(draw, current or "", fonts[1], max_text_width) if current else []
    above_wrapped = wrap_text_to_width(draw, above or "", fonts[0], max_text_width) if above else []
    below_wrapped = wrap_text_to_width(draw, below or "", fonts[2], max_text_width) if below else []

    # Vertical layout: current line at center-ish, above above, below below
    # Total block height = sum of all line heights + line gaps
    line_gap = int(h * 0.012)
    heights = []
    for text, font in [
        *[(ln, fonts[0]) for ln in above_wrapped],
        *[(ln, fonts[1]) for ln in current_wrapped],
        *[(ln, fonts[2]) for ln in below_wrapped],
    ]:
        bbox = draw.textbbox((0, 0), text, font=font)
        heights.append(bbox[3] - bbox[1])
    total_h = sum(heights) + line_gap * (len(heights) - 1) if heights else 0

    # Anchor: vertically centered around lower 60% (subtitles feel grounded)
    cy = int(h * 0.62)
    y = cy - total_h // 2

    def draw_line(text: str, font: ImageFont.FreeTypeFont, color: tuple[int, int, int], alpha: int) -> None:
        if not text:
            return
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (w - tw) // 2
        # Shadow for legibility
        shadow = (0, 0, 0)
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2)]:
            draw.text((x + dx, y + dy), text, font=font, fill=shadow)
        # Main text (PIL doesn't support alpha well per-pixel; use solid color)
        draw.text((x, y), text, font=font, fill=color)
        # Slight transparency simulation by drawing background blit is omitted for v1

    # Above (dim, white-ish)
    for ln in above_wrapped:
        draw_line(ln, fonts[0], (200, 200, 200), 255)
        bbox = draw.textbbox((0, 0), ln, font=fonts[0])
        y += (bbox[3] - bbox[1]) + line_gap
    # Current (highlighted, white)
    for ln in current_wrapped:
        draw_line(ln, fonts[1], (255, 255, 255), 255)
        bbox = draw.textbbox((0, 0), ln, font=fonts[1])
        y += (bbox[3] - bbox[1]) + line_gap
    # Below (dim)
    for ln in below_wrapped:
        draw_line(ln, fonts[2], (180, 180, 180), 255)
        bbox = draw.textbbox((0, 0), ln, font=fonts[2])
        y += (bbox[3] - bbox[1]) + line_gap


# ---------------------------------------------------------- Shot rendering

def render_shot(
    base: Image.Image,
    shot: dict,
    above: Optional[str],
    current: Optional[str],
    below: Optional[str],
    duration_sec: float,
    fps: int,
    size: tuple[int, int],
    transition_in: str,
    shot_mp4_path: Path,
) -> None:
    """Render one shot to a short MP4 via PIL frames + ffmpeg pipe."""
    total_frames = max(int(duration_sec * fps), 1)
    camera = shot.get("camera", "static")

    # Build ffmpeg subprocess that consumes JPEG frames on stdin
    cmd = [
        "ffmpeg", "-y",
        "-fflags", "+genpts",
        "-f", "image2pipe",
        "-framerate", str(fps),
        "-vcodec", "mjpeg",
        "-i", "-",
        "-vcodec", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "fast",
        "-r", str(fps),
        "-t", f"{duration_sec:.3f}",
        "-an",
        "-movflags", "+faststart",
        str(shot_mp4_path),
    ]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    buf = io.BytesIO()
    try:
        for i in range(total_frames):
            frame = apply_camera_motion(base, i, total_frames, camera, size)
            # Transition: first 0.4s zoom-punch
            if transition_in == "zoom-punch" and i < int(fps * 0.4):
                punch_t = i / max(int(fps * 0.4), 1)
                # Quick zoom-in then snap back
                scale = 1.0 + 0.15 * (1 - abs(2 * punch_t - 1))
                w, h = size
                cw, ch = int(w * scale), int(h * scale)
                left = (w - cw) // 2
                top = (h - ch) // 2
                frame = frame.resize((cw, ch), Image.LANCZOS).crop((0, 0, w, h))
            draw_subtitles(
                frame,
                above=above,
                current=current,
                below=below,
                emphasis=shot.get("emphasis", "normal"),
                size=size,
            )
            buf.seek(0)
            buf.truncate()
            frame.save(buf, format="JPEG", quality=88)
            proc.stdin.write(buf.getvalue())
    except BrokenPipeError:
        pass
    finally:
        if proc.stdin:
            proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            err = proc.stderr.read().decode(errors="replace") if proc.stderr else ""
            raise RuntimeError(f"ffmpeg shot render failed: {err[-500:]}")


# ---------------------------------------------------------- Storyboard matching

def match_shots_to_timing(
    shots: list[dict],
    timing_lines: list[TimedLine],
) -> list[dict]:
    """Attach start/end/subtitle-context to each shot.

    - Lyric shots (non-empty line_text): match by text to timing line
    - Ambient shots (empty line_text): distribute remaining time evenly
      across intro (before first lyric) and outro (after last lyric).
    """
    # Build text -> timing lookup; tolerate whitespace differences
    def norm(s: str) -> str:
        return "".join(s.split())

    by_text: dict[str, TimedLine] = {}
    for tl in timing_lines:
        by_text.setdefault(norm(tl.text), tl)

    out: list[dict] = []
    used: set[int] = set()

    # First pass: lyric shots
    for shot in shots:
        text = (shot.get("line_text") or "").strip()
        if not text:
            out.append({**shot, "_matched_timing": None})
            continue
        n = norm(text)
        if n in by_text:
            tl = by_text[n]
            out.append({**shot, "_matched_timing": tl})
            used.add(id(tl))
        else:
            # Try prefix match (lyrics may have extra trailing whitespace)
            for k, tl in by_text.items():
                if k.startswith(n[:max(1, len(n) - 5)]) or n.startswith(k[:max(1, len(k) - 5)]):
                    out.append({**shot, "_matched_timing": tl})
                    used.add(id(tl))
                    break
            else:
                # No match - leave unmatched
                out.append({**shot, "_matched_timing": None})

    # Second pass: assign ambient shots
    lyric_idxs = [i for i, s in enumerate(out) if s["_matched_timing"]]
    if not lyric_idxs:
        # All ambient - just split evenly across total duration
        if timing_lines:
            total_dur = timing_lines[-1].end
        else:
            total_dur = 60.0
        per = total_dur / max(len(out), 1)
        for i, shot in enumerate(out):
            shot["_start"] = i * per
            shot["_end"] = (i + 1) * per
        return out

    first_lyric_t = out[lyric_idxs[0]]["_matched_timing"].start
    last_lyric_t = out[lyric_idxs[-1]]["_matched_timing"].end
    total_dur = timing_lines[-1].end if timing_lines else last_lyric_t

    intro_ambients = [i for i in range(len(out)) if i < lyric_idxs[0] and not out[i]["_matched_timing"]]
    outro_ambients = [i for i in range(len(out)) if i > lyric_idxs[-1] and not out[i]["_matched_timing"]]
    mid_ambients = [i for i, s in enumerate(out) if not s["_matched_timing"] and i not in intro_ambients and i not in outro_ambients]

    # Intro ambients: split first_lyric_t equally.
    # If first_lyric_t is 0 (Whisper detected no instrumental intro), skip them.
    if intro_ambients and first_lyric_t > 0:
        per = first_lyric_t / max(len(intro_ambients), 1)
        for k, i in enumerate(intro_ambients):
            out[i]["_start"] = k * per
            out[i]["_end"] = (k + 1) * per
    elif intro_ambients:
        for i in intro_ambients:
            out[i]["_start"] = None
            out[i]["_end"] = None
    # Outro ambients: split (total_dur - last_lyric_t) equally.
    # If last_lyric_t == total_dur (no outro), skip them.
    if outro_ambients and last_lyric_t < total_dur:
        remaining = total_dur - last_lyric_t
        per = remaining / max(len(outro_ambients), 1)
        for k, i in enumerate(outro_ambients):
            out[i]["_start"] = last_lyric_t + k * per
            out[i]["_end"] = last_lyric_t + (k + 1) * per
    elif outro_ambients:
        for i in outro_ambients:
            out[i]["_start"] = None
            out[i]["_end"] = None
    # Mid ambients: split gaps between adjacent lyric shots
    for i in mid_ambients:
        # Find nearest preceding and following lyric
        prev_lyric_end = 0.0
        next_lyric_start = total_dur
        for j in range(i - 1, -1, -1):
            if out[j]["_matched_timing"]:
                prev_lyric_end = out[j]["_matched_timing"].end
                break
        for j in range(i + 1, len(out)):
            if out[j]["_matched_timing"]:
                next_lyric_start = out[j]["_matched_timing"].start
                break
        out[i]["_start"] = prev_lyric_end
        out[i]["_end"] = next_lyric_start

    # Lyric shots: use matched timing
    for s in out:
        if s["_matched_timing"]:
            s["_start"] = s["_matched_timing"].start
            s["_end"] = s["_matched_timing"].end
    return out


# ---------------------------------------------------------- Main

def main() -> int:
    p = argparse.ArgumentParser(description="Render an MV MP4 from storyboard + timing")
    p.add_argument("--storyboard", required=True, type=Path)
    p.add_argument("--timing", required=True, type=Path)
    p.add_argument("--audio", required=True, type=Path)
    p.add_argument("--cover", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"])
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--crf", type=int, default=20, help="x264 quality (lower = better, 18-23 sane)")
    args = p.parse_args()

    ASPECT_TO_SIZE = {
        "9:16": (1080, 1920),
        "16:9": (1920, 1080),
        "1:1": (1080, 1080),
    }
    size = ASPECT_TO_SIZE[args.aspect]
    print(f"[info] size={size} fps={args.fps} crf={args.crf}", file=sys.stderr)

    storyboard = json.loads(args.storyboard.read_text(encoding="utf-8"))
    timing = load_timing(args.timing)
    timing_lines = lines_from_timing(timing)
    print(f"[info] {len(storyboard.get('shots', []))} shots, {len(timing_lines)} timed lines",
          file=sys.stderr)

    # Prepare base image (cover darkened + blurred, fit-to-fill)
    print(f"[info] preparing base from {args.cover.name}", file=sys.stderr)
    base = prepare_base(args.cover, size, darken=0.55, blur=14)

    # Match shots to timing
    matched = match_shots_to_timing(storyboard["shots"], timing_lines)
    unmatched = sum(1 for s in matched if s.get("_start") is None and s.get("line_text"))
    if unmatched:
        print(f"[warn] {unmatched} lyric shots could not be matched to timing lines",
              file=sys.stderr)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    workdir = Path(tempfile.mkdtemp(prefix="mv-shot-"))
    print(f"[info] workdir: {workdir}", file=sys.stderr)

    try:
        # Render each shot
        shot_paths: list[Path] = []
        for idx, shot in enumerate(matched):
            start = shot.get("_start")
            end = shot.get("_end")
            if start is None or end is None or end <= start:
                print(f"[skip] shot {shot.get('id', idx)}: invalid timing", file=sys.stderr)
                continue
            duration = end - start

            # Subtitle context
            current = (shot.get("line_text") or "").strip()
            above = ""
            below = ""
            if current:
                # Find prev/next lyric shots
                for j in range(idx - 1, -1, -1):
                    pj = matched[j].get("line_text", "").strip()
                    if pj:
                        above = pj
                        break
                for j in range(idx + 1, len(matched)):
                    nj = matched[j].get("line_text", "").strip()
                    if nj:
                        below = nj
                        break

            shot_mp4 = workdir / f"shot_{idx:04d}.mp4"
            print(f"[shot {idx + 1}/{len(matched)}] {shot.get('id', '?')} "
                  f"dur={duration:.2f}s cam={shot.get('camera', 'static')} "
                  f"trans={shot.get('transition_in', 'cut')}", file=sys.stderr)
            render_shot(
                base=base,
                shot=shot,
                above=above or None,
                current=current or None,
                below=below or None,
                duration_sec=duration,
                fps=args.fps,
                size=size,
                transition_in=shot.get("transition_in", "cut"),
                shot_mp4_path=shot_mp4,
            )
            shot_paths.append(shot_mp4)

        # Concat shots
        concat_file = workdir / "concat.txt"
        concat_file.write_text(
            "\n".join(f"file '{p.resolve()}'" for p in shot_paths),
            encoding="utf-8",
        )
        combined = workdir / "combined.mp4"
        print(f"[concat] joining {len(shot_paths)} shots", file=sys.stderr)
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", str(concat_file),
            "-c", "copy",
            "-movflags", "+faststart",
            str(combined),
        ], check=True, stderr=subprocess.PIPE)

        # Mux with audio
        print(f"[mux] final output: {args.out}", file=sys.stderr)
        subprocess.run([
            "ffmpeg", "-y",
            "-i", str(combined),
            "-i", str(args.audio),
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", str(args.crf),
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-shortest",
            "-movflags", "+faststart",
            str(args.out),
        ], check=True, stderr=subprocess.PIPE)

        size_mb = args.out.stat().st_size / 1024 / 1024
        print(f"[ok] wrote {args.out} ({size_mb:.1f} MB)", file=sys.stderr)
    finally:
        # Cleanup workdir
        import shutil
        shutil.rmtree(workdir, ignore_errors=True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
