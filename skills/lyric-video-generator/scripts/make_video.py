#!/usr/bin/env python3
"""
lyric-video-generator
Render a scrolling-lyrics MP4 synced to audio.
Dependencies: ffmpeg, PIL, numpy. No moviepy/ffmpeg-python.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter


# ---------- Find a CJK-capable font on macOS ----------
def find_cjk_font():
    """Pick the first available CJK font on macOS / Linux / Windows."""
    candidates = [
        # macOS
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Songti.ttc",
        "/Library/Fonts/Songti.ttc",
        # Linux
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        # Windows
        "C:\\Windows\\Fonts\\msyh.ttc",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


# ---------- Load lyrics, strip tags ----------
def load_lyrics(path):
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f.read().splitlines()]
    # Strip [Verse] [Chorus] [End] and other bracket-only lines
    cleaned = []
    for l in lines:
        if not l:
            continue
        if l.startswith("[") and l.endswith("]"):
            # Skip pure section labels
            continue
        cleaned.append(l)
    return cleaned


# ---------- Get audio duration via ffprobe ----------
def get_duration(audio_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        audio_path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return float(res.stdout.strip())


# ---------- Prepare cover background: blur + darken ----------
def make_background(cover_path, w, h):
    """Return an RGB PIL image of size (w, h) with cover blurred+darkened."""
    img = Image.open(cover_path).convert("RGB")
    # Scale to cover (no aspect distortion)
    cover_scale = max(w / img.width, h / img.height)
    new_w = int(img.width * cover_scale * 1.1)
    new_h = int(img.height * cover_scale * 1.1)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    # Center crop
    left = (new_w - w) // 2
    top = (new_h - h) // 2
    img = img.crop((left, top, left + w, top + h))
    # Blur
    img = img.filter(ImageFilter.GaussianBlur(radius=30))
    # Darken (multiply by 0.45)
    arr = np.array(img).astype(np.float32) * 0.45
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


# ---------- Render one frame with current highlighted line ----------
def render_frame(bg, lyrics, current_idx, title, font_path, w, h):
    """Render a single frame. Highlight the line at current_idx."""
    frame = bg.copy()
    draw = ImageDraw.Draw(frame)

    # Fonts
    if font_path:
        font_title = ImageFont.truetype(font_path, int(h * 0.045))
        font_line = ImageFont.truetype(font_path, int(h * 0.045))
        font_dim = ImageFont.truetype(font_path, int(h * 0.035))
    else:
        font_title = ImageFont.load_default()
        font_line = ImageFont.load_default()
        font_dim = ImageFont.load_default()

    # Title at top
    if title:
        bbox = draw.textbbox((0, 0), title, font=font_title)
        tw = bbox[2] - bbox[0]
        draw.text(((w - tw) // 2, int(h * 0.08)), title, font=font_title, fill=(220, 200, 150))

    # Lyrics: show 1 above + current + 1 below
    y_center = h // 2
    line_height = int(h * 0.07)

    # Above
    above_idx = current_idx - 1
    if 0 <= above_idx < len(lyrics):
        text = lyrics[above_idx]
        bbox = draw.textbbox((0, 0), text, font=font_dim)
        tw = bbox[2] - bbox[0]
        draw.text(((w - tw) // 2, y_center - line_height * 2), text, font=font_dim, fill=(180, 170, 140))

    # Current (highlighted)
    if 0 <= current_idx < len(lyrics):
        text = lyrics[current_idx]
        bbox = draw.textbbox((0, 0), text, font=font_line)
        tw = bbox[2] - bbox[0]
        # glow effect: draw shadow first
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            draw.text(((w - tw) // 2 + dx, y_center - int(h * 0.025) + dy),
                      text, font=font_line, fill=(40, 30, 20))
        draw.text(((w - tw) // 2, y_center - int(h * 0.025)),
                  text, font=font_line, fill=(255, 245, 220))

    # Below
    below_idx = current_idx + 1
    if 0 <= below_idx < len(lyrics):
        text = lyrics[below_idx]
        bbox = draw.textbbox((0, 0), text, font=font_dim)
        tw = bbox[2] - bbox[0]
        draw.text(((w - tw) // 2, y_center + line_height), text, font=font_dim, fill=(180, 170, 140))

    return frame


# ---------- Main render pipeline ----------
def render(audio, lyrics_path, cover, out_mp4, title, aspect, font_path):
    if font_path is None:
        font_path = find_cjk_font()
        if font_path:
            print(f"[font] using {font_path}", file=sys.stderr)
        else:
            print("[font] WARNING: no CJK font found, fallback to default", file=sys.stderr)

    if aspect == "9:16":
        w, h = 1080, 1920
    else:
        w, h = 1920, 1080

    lyrics = load_lyrics(lyrics_path)
    if not lyrics:
        raise ValueError("lyrics file is empty")

    duration = get_duration(audio)
    n = len(lyrics)
    line_duration = duration / n
    print(f"[info] duration={duration:.1f}s  lines={n}  per_line={line_duration:.2f}s", file=sys.stderr)

    bg = make_background(cover, w, h)

    # Render 2 fps frames (cheap interpolation by ffmpeg)
    fps_render = 2
    total_frames = int(duration * fps_render) + 1
    tmpdir = tempfile.mkdtemp(prefix="lyricvid_")
    print(f"[info] rendering {total_frames} frames into {tmpdir}/", file=sys.stderr)

    try:
        for f in range(total_frames):
            t = f / fps_render
            # Find current line
            idx = min(int(t / line_duration), n - 1)
            frame = render_frame(bg, lyrics, idx, title, font_path, w, h)
            frame.save(f"{tmpdir}/frame_{f:05d}.png", optimize=False)

        # ffmpeg combine: frames at 2fps -> output at 30fps via interpolation
        # Use -r 30 on input (will be duplicated from 2fps) for cheap motion
        # Better: use -vf "fps=30,minterpolate=fps=30:mi_mode=blend" for smoother
        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(fps_render),
            "-i", f"{tmpdir}/frame_%05d.png",
            "-i", audio,
            "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2,fps=30",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            "-shortest",
            out_mp4,
        ]
        print(f"[info] muxing with ffmpeg...", file=sys.stderr)
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print("FFMPEG FAILED:", file=sys.stderr)
            print(res.stderr[-2000:], file=sys.stderr)
            raise RuntimeError("ffmpeg mux failed")
        print(f"[done] {out_mp4}  ({os.path.getsize(out_mp4)/1024/1024:.1f} MB)", file=sys.stderr)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Generate lyric video from audio + lyrics + cover")
    ap.add_argument("--audio", required=True, help="Path to audio file (wav/mp3)")
    ap.add_argument("--lyrics", required=True, help="Path to lyrics.txt (one line per lyric)")
    ap.add_argument("--cover", required=True, help="Path to cover image (png/jpg)")
    ap.add_argument("--out", required=True, help="Output MP4 path")
    ap.add_argument("--title", default="", help="Song title shown at top of video")
    ap.add_argument("--aspect", choices=["9:16", "16:9"], default="9:16", help="9:16 for 抖音, 16:9 for B站")
    ap.add_argument("--font", default=None, help="Path to CJK .ttc/.ttf font (auto-detect if omitted)")
    args = ap.parse_args()

    render(
        audio=os.path.expanduser(args.audio),
        lyrics_path=os.path.expanduser(args.lyrics),
        cover=os.path.expanduser(args.cover),
        out_mp4=os.path.expanduser(args.out),
        title=args.title,
        aspect=args.aspect,
        font_path=args.font,
    )


if __name__ == "__main__":
    main()
